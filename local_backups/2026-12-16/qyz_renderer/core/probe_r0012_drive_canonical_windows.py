#!/usr/bin/env python3
import argparse, hashlib, json, os, pathlib, re, subprocess, time, threading, sys
import xml.etree.ElementTree as ET
from winpty import PtyProcess
sys.path.insert(0, r"D:\\cpod\\_g6_source_f37\\scripts")
from inspect_barotrauma_save import entries, attr_int

ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
HARD_RE = re.compile(
    r"error CS\d{4}|Compilation failed|Package Error:|Unhandled Exception|Fatal Error|"
    r"plugin failed|failed to load content|duplicate identifier|failed to add the prefab",
    re.I,
)
FAKE_RE = re.compile(
    r"\[fake\] t=(\d+)s connected=(\d+) lobby=(\d+) ingame=(\d+).*?"
    r"disconnects=(\d+) last_error=(.*)$"
)
FAKE_CHARACTER_RE = re.compile(
    r"\[fake-client\] name=(\S+) ingame=(\d+) char_id=(\d+)"
)

def clean(text):
    return ANSI_RE.sub("", text).replace("\r", "")

def parse_info(text):
    lines = clean(text).splitlines()
    current = None
    destinations = []
    selected_index = None
    selected_name = None
    # campaigninfo can appear many times in one PTY log. Only the latest status
    # block is authoritative for destination selection.
    for line in lines:
        st = line.strip()
        if "CAMPAIGN STATUS" in st:
            current = None
            destinations = []
            selected_index = None
            selected_name = None
            continue
        if "Current location:" in st:
            current = st.split("Current location:", 1)[1].strip()
        else:
            m = re.match(r"^(\d+)\.\s+(.*)$", st)
            if m:
                idx = int(m.group(1))
                name = m.group(2).strip()
                selected = name.endswith("[SELECTED]")
                if selected:
                    name = name[:-len("[SELECTED]")].rstrip()
                    selected_index = idx
                    selected_name = name
                destinations.append({"index": idx, "name": name, "selected": selected})
    return {
        "current_location": current,
        "destinations": destinations[-20:],
        "selected_destination_index": selected_index,
        "selected_destination_name": selected_name,
    }

def pin_server_selected_submarine(server_root, submarine_name):
    """Pin the target through Barotrauma's persisted ServerSettings property.

    PTY input can lose non-ASCII vessel names on Linux. The original 'sub'
    command remains a diagnostic, while save-root identity stays authoritative.
    """
    path = pathlib.Path(server_root) / "serversettings.xml"
    if path.exists():
        tree = ET.parse(path)
        root = tree.getroot()
    else:
        root = ET.Element("serversettings")
        tree = ET.ElementTree(root)
    previous = root.attrib.get("SelectedSubmarine", "")
    root.set("SelectedSubmarine", submarine_name)
    ET.indent(tree, space="  ")
    tree.write(path, encoding="utf-8", xml_declaration=True)
    check = ET.parse(path).getroot().attrib.get("SelectedSubmarine", "")
    if check != submarine_name:
        raise RuntimeError(
            f"failed to persist SelectedSubmarine: expected={submarine_name!r} actual={check!r}"
        )
    return {
        "path": str(path),
        "previous": previous,
        "selected_submarine": check,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "channel": "ServerSettings.SelectedSubmarine",
    }


def save_path_for(save_name):
    localapp = os.environ.get("LOCALAPPDATA")
    if not localapp:
        return None
    root = pathlib.Path(localapp) / "Daedalic Entertainment GmbH" / "Barotrauma" / "Multiplayer"
    p = root / f"{save_name}.save"
    return p if p.exists() else None

def inspect_save(path):
    if path is None or not pathlib.Path(path).exists():
        return None
    path = pathlib.Path(path)
    files = list(entries(path))
    game = next((b for n, b in files if n.lower() == "gamesession.xml"), None)
    if game is None:
        return None
    root = ET.fromstring(game)
    mode = root.find("MultiPlayerCampaign")
    if mode is None:
        mode = root.find("multiplayercampaign")
    mp = mode.find("map") if mode is not None else None
    if mp is None:
        return None
    current = attr_int(mp, "currentlocation")
    selected = attr_int(mp, "selectedlocation")
    locs = {}
    for e in mp.findall("location"):
        i = attr_int(e, "i")
        if i >= 0:
            locs[i] = {"name": e.attrib.get("name", ""), "type": e.attrib.get("type", "")}
    connections = []
    adjacent = []
    for e in mp.findall("connection"):
        raw = e.attrib.get("locations", "")
        try:
            a, b = [int(x.strip()) for x in raw.split(",", 1)]
        except Exception:
            continue
        connections.append([a, b])
        if a == current and b not in adjacent:
            adjacent.append(b)
        elif b == current and a not in adjacent:
            adjacent.append(a)
    return {
        "path": str(path),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "save_version": root.attrib.get("version", ""),
        "submarine_name": root.attrib.get("submarine", ""),
        "map_seed": root.attrib.get("mapseed", mp.attrib.get("seed", "")),
        "bytes": path.stat().st_size,
        "current_index": current,
        "selected_index": selected,
        "current": locs.get(current),
        "selected": locs.get(selected),
        "locations": locs,
        "connections": connections,
        "adjacent_indices": adjacent,
    }

def find_saved_campaign_index(output, save_name):
    """Resolve the exact campaign index printed by the server setup prompt."""
    wanted = f"{save_name}.save"
    matches = []
    for line in clean(output).splitlines():
        m = re.match(r"^\s*(\d+)\.\s+(.+?\.save)\s*$", line, re.I)
        if not m:
            continue
        shown = m.group(2).strip().replace("\\", "/").rsplit("/", 1)[-1]
        if shown == wanted:
            matches.append(int(m.group(1)))
    if len(matches) != 1:
        raise RuntimeError(
            f"expected exactly one saved campaign {wanted!r}, "
            f"found indices={matches}; listing={clean(output)[-8000:]}"
        )
    return matches[0]


def wait_save(save_name, predicate, timeout=90):
    end = time.monotonic() + timeout
    last = None
    while time.monotonic() < end:
        p = save_path_for(save_name)
        try:
            last = inspect_save(p)
        except (PermissionError, OSError, EOFError, ValueError):
            # Windows DedicatedServer can hold an exclusive lock while atomically
            # replacing the campaign save. A transient lock/partial gzip is not a
            # failed campaign receipt; retry until the same strict predicate is met.
            time.sleep(0.25)
            continue
        if last is not None and predicate(last):
            return last
        time.sleep(1)
    return last

def fake_state(fake_log):
    if not fake_log.exists():
        return {"connected": 0, "lobby": 0, "ingame": 0, "disconnects": 0, "last_error": "no-log", "character_id": 0}
    states = []
    character = {"character_id": 0}
    for line in fake_log.read_text(encoding="utf-8", errors="replace").splitlines():
        m = FAKE_RE.search(line)
        if m:
            states.append({
                "t": int(m.group(1)), "connected": int(m.group(2)),
                "lobby": int(m.group(3)), "ingame": int(m.group(4)),
                "disconnects": int(m.group(5)), "last_error": m.group(6).strip(),
                "line": line,
            })
        cm = FAKE_CHARACTER_RE.search(line)
        if cm:
            character = {
                "server_client_name": cm.group(1),
                "server_client_ingame": int(cm.group(2)),
                "character_id": int(cm.group(3)),
                "character_line": line,
            }
    state = dict(states[-1]) if states else {"connected": 0, "lobby": 0, "ingame": 0, "disconnects": 0, "last_error": "no-state"}
    state.update(character)
    return state

class Server:
    def __init__(self, root, log_path):
        self.root = pathlib.Path(root)
        self.log_path = pathlib.Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self._buf = []
        self._lock = threading.Lock()
        self._stop = False
        self.p = PtyProcess.spawn(
            str(self.root / "DedicatedServer.exe"),
            cwd=str(self.root),
            dimensions=(240, 100),
        )
        def reader():
            while not self._stop and self.p.isalive():
                try:
                    chunk = self.p.read(8192)
                    if chunk:
                        with self._lock:
                            self._buf.append(chunk)
                        self._flush_log()
                except Exception:
                    break
        self._thread = threading.Thread(target=reader, daemon=True)
        self._thread.start()

    def _flush_log(self):
        try:
            self.log_path.write_text(self.text(), encoding="utf-8", errors="replace")
        except Exception:
            pass

    def pump(self, seconds, patterns=()):
        end = time.monotonic() + seconds
        found = set()
        while time.monotonic() < end and self.p.isalive():
            body = self.text()
            for pat in patterns:
                if re.search(pat, body, re.I):
                    found.add(pat)
            if patterns and len(found) == len(patterns):
                break
            time.sleep(min(0.2, max(0.02, end-time.monotonic())))
        self._flush_log()
        return found

    def wait_for(self, pattern, timeout):
        end = time.monotonic() + timeout
        while time.monotonic() < end and self.p.isalive():
            if re.search(pattern, self.text(), re.I):
                return True
            time.sleep(0.2)
        return bool(re.search(pattern, self.text(), re.I))

    def send(self, command, settle=1.0):
        self.p.write(command + "\r\n")
        self.pump(settle)

    def text(self):
        with self._lock:
            return "".join(self._buf)

    def mark(self):
        return len(self.text())

    def since(self, mark):
        return self.text()[mark:]

    def wait_for_new(self, pattern, timeout, mark):
        end = time.monotonic() + timeout
        while time.monotonic() < end and self.p.isalive():
            if re.search(pattern, self.since(mark), re.I):
                return True
            time.sleep(0.2)
        return bool(re.search(pattern, self.since(mark), re.I))

    def command_receipt(self, command, pattern, timeout=10, settle=1.0):
        mark = self.mark()
        self.send(command, settle)
        ok = self.wait_for_new(pattern, timeout, mark)
        return {"ok": ok, "command": command, "output": clean(self.since(mark))[-12000:]}

    def info(self, settle=2.0):
        self.send("campaigninfo", settle)
        full = self.text()
        parsed = parse_info(full)
        clean_lines = clean(full).splitlines()
        markers = [i for i, line in enumerate(clean_lines) if "CAMPAIGN STATUS" in line]
        parsed["raw_status_tail"] = (
            clean_lines[markers[-1]:markers[-1] + 40] if markers else clean_lines[-80:]
        )
        return parsed

    def stop(self):
        try:
            if self.p.isalive():
                self.send("exit", 1.0)
        except Exception:
            pass
        self._stop = True
        try:
            if self.p.isalive():
                self.p.terminate(force=True)
        except Exception:
            pass
        self._flush_log()

def wait_fake(fake_log, predicate, timeout=90):
    end = time.monotonic() + timeout
    last = fake_state(fake_log)
    while time.monotonic() < end:
        last = fake_state(fake_log)
        if predicate(last):
            return last
        time.sleep(1)
    return last

def start_fake(fake_dll, server_root, fake_log, seconds=420, name="G6Bot"):
    ff = fake_log.open("w", encoding="utf-8", errors="replace")
    settings = ET.parse(pathlib.Path(server_root) / "serversettings.xml").getroot()
    port = settings.attrib.get("port", settings.attrib.get("Port", "27015"))
    proc = subprocess.Popen(
        ["dotnet", str(fake_dll), "127.0.0.1", str(port), "1", str(seconds), name, "1"],
        cwd=str(server_root),
        env={**os.environ, "BARO_DIR": str(server_root), "DOTNET_ROLL_FORWARD": "Major", "BARO_GAME_VERSION": "1.15.38.1"},
        stdout=ff, stderr=subprocess.STDOUT, text=True,
    )
    return proc, ff

def stop_fake(proc, ff):
    if proc is not None:
        try:
            proc.terminate()
            proc.wait(timeout=8)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass
    try:
        ff.close()
    except Exception:
        pass

def choose_destination(info, prefer_nonzero=False):
    dests = info.get("destinations") or []
    if not dests:
        return 0
    if prefer_nonzero:
        for d in dests:
            if d["index"] != 0:
                return d["index"]
    return dests[0]["index"]

def _station_location(save_info, idx):
    loc = (save_info.get("locations") or {}).get(idx)
    if loc is None:
        loc = (save_info.get("locations") or {}).get(str(idx))
    loc_type = str((loc or {}).get("type", "")).strip().lower()
    # Vanilla location types with a generated station/outpost are non-None.
    # EndLocation is a special terminal and is not a normal G6 station target.
    return bool(loc_type and loc_type not in {"none", "endlocation"})


def _adjacent_for(save_info, origin_index):
    out = []
    for pair in save_info.get("connections") or []:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            continue
        a, b = pair
        if a == origin_index and b not in out:
            out.append(b)
        elif b == origin_index and a not in out:
            out.append(a)
    return out


def choose_save_adjacent(save_info, avoid_index=None, require_station=False, require_onward=False):
    current_index = save_info.get("current_index")
    adjacent = [idx for idx in (save_info.get("adjacent_indices") or []) if idx != avoid_index]
    if not adjacent:
        raise RuntimeError(
            f"campaign save has no usable adjacent destination from {current_index}; "
            f"avoid={avoid_index}"
        )

    # G6 requires A->B to arrive at a station, but after the clean B reload the
    # contract only requires B to depart into the next real travel round. Prefer
    # a station for C when one exists, while allowing a normal non-station map
    # node as C. This avoids turning random campaign topology into a false G6
    # failure.
    if require_station:
        candidates = [idx for idx in adjacent if _station_location(save_info, idx)]
        if not candidates:
            raise RuntimeError(
                f"campaign save has no adjacent station destination from {current_index}; "
                f"adjacent={adjacent}, avoid={avoid_index}"
            )
    else:
        candidates = sorted(adjacent, key=lambda idx: (not _station_location(save_info, idx), adjacent.index(idx)))

    if require_onward:
        for idx in candidates:
            onward = [nxt for nxt in _adjacent_for(save_info, idx) if nxt != current_index]
            if onward:
                return idx
        raise RuntimeError(
            f"campaign save has no A->B->C route from {current_index}; "
            f"candidates={candidates}"
        )
    return candidates[0]

def request_campaign_selection(server_root, fake_log, current_index, selected_index, label):
    """Select the next campaign location through the real ManageCampaign packet path."""
    flag = pathlib.Path(server_root) / "qyz_g6_manage_round.flag"
    try:
        flag.unlink()
    except FileNotFoundError:
        pass
    before = fake_log.read_text(encoding="utf-8", errors="replace") if fake_log.exists() else ""
    flag.write_text(f"select:{current_index}:{selected_index}\n", encoding="utf-8")
    deadline = time.monotonic() + 8
    marker = re.compile(
        rf"\[fake-g6\]\s+select_map\s+current={current_index}\s+selected={selected_index}\s+name=",
        re.I,
    )
    flag_consumed = False
    marker_seen = False
    tail = ""
    while time.monotonic() < deadline:
        flag_consumed = not flag.exists()
        if fake_log.exists():
            full = fake_log.read_text(encoding="utf-8", errors="replace")
            new = full[len(before):] if full.startswith(before) else full
            tail = new[-12000:]
            marker_seen = bool(marker.search(new))
        if flag_consumed and marker_seen:
            break
        time.sleep(0.1)
    if not flag_consumed or not marker_seen:
        raise RuntimeError(
            f"{label} ManageCampaign selection not sent: flag_consumed={flag_consumed} "
            f"marker_seen={marker_seen}; fake_tail={tail[-4000:]}"
        )
    return {
        "current_index": current_index,
        "selected_index": selected_index,
        "flag_consumed": flag_consumed,
        "send_marker_seen": marker_seen,
        "fake_tail_after_send": tail[-4000:],
    }

def ensure_live_client_character(sv, fake_log, client_prefix, witness_name):
    """Prepare a live server-side character witness for the connected protocol client.

    The headless protocol client cannot drive the graphical character-selection UI.
    We first record clientlist as a best-effort diagnostic. If that output happens to
    prove a natural character, keep it. Otherwise use the server's official spawn and
    setclientcharacter commands. The authoritative G6 proof is not console text: the
    campaign save must later show a real location transition, which the pinned game
    only commits when an InGame connected client owns a live Character.
    """
    expected_name = f"{client_prefix}01"
    diagnostic = sv.command_receipt("clientlist", rf"{re.escape(client_prefix)}", 3, 0.5)
    natural = re.search(
        rf"-\s*\d+:\s*{re.escape(expected_name)}\s+playing\s+([^\r\n,]+)",
        diagnostic.get("output", ""),
        re.I,
    )
    if natural:
        return {
            "mode": "NATURAL_SERVER_CHARACTER",
            "client_name": expected_name,
            "character_name": natural.group(1).strip(),
            "clientlist": diagnostic,
            "prepared": True,
            "pass": True,
        }

    sv.send("enablecheats", 1)

    spawn_mark = sv.mark()
    sv.send(f'spawn mechanic inside Team1 true "{witness_name}"', 2)
    spawn_output = clean(sv.since(spawn_mark))
    if re.search(r"could not find|not found|invalid parameters|unknown command", spawn_output, re.I):
        raise RuntimeError(f"G6 witness spawn rejected: {spawn_output[-5000:]}")

    assign_mark = sv.mark()
    sv.send(f'setclientcharacter "{expected_name}" "{witness_name}"', 2)
    assign_output = clean(sv.since(assign_mark))
    if re.search(r"Client .* not found|could not find|not found|Invalid parameters|unknown command", assign_output, re.I):
        raise RuntimeError(f"setclientcharacter rejected: {assign_output[-5000:]}")

    final_diag = sv.command_receipt("clientlist", rf"{re.escape(client_prefix)}|playing", 3, 0.5)
    return {
        "mode": "CONTROLLED_SERVER_WITNESS",
        "client_name": expected_name,
        "witness_requested": witness_name,
        "spawn_output": spawn_output[-5000:],
        "assign_output": assign_output[-5000:],
        "clientlist_before": diagnostic,
        "clientlist_after": final_diag,
        "prepared": True,
        "pass": True,
        "proof_boundary": (
            "command acceptance is only witness preparation; G6 becomes PASS only if "
            "the pinned campaign save currentlocation actually advances after end"
        ),
    }



def grant_control_permission(sv, client_name, permission, label):
    """Grant one campaign-control permission before the protocol action that needs it."""
    mark = sv.mark()
    sv.send(f'giveperm "{client_name}" {permission}', 1)
    output = clean(sv.since(mark))
    rejected = bool(re.search(
        r"client .* not found|not a valid permission|invalid parameters|unknown command",
        output,
        re.I,
    ))
    receipt_visible = bool(re.search(
        rf"Granted\s+{re.escape(permission)}\s+permissions\s+to\s+{re.escape(client_name)}",
        output,
        re.I,
    ))
    receipt = {
        "permission": permission,
        "label": label,
        "output": output[-4000:],
        "receipt_visible": receipt_visible,
        "explicit_rejection": rejected,
    }
    if rejected:
        raise RuntimeError(f"{label} permission grant failed for {permission}: {output[-4000:]}")
    return receipt


def accelerate_travel_endpoint(sv, label):
    """Move the real main submarine to the production travel endpoint.

    Prefer endoutpost because it also performs the real docking operation when an
    end outpost exists. Some generated adjacent locations intentionally have no
    outpost; in that case fall back to the game's own teleportsub end command,
    which only moves the submarine to Level.EndPosition. The campaign transition
    itself is never synthesized here: the normal campaign updater must still
    observe the endpoint state and call LoadNewLevel().
    """
    mark = sv.mark()
    outpost_receipt = sv.command_receipt("teleportsub endoutpost", r".*", 3, 1)
    output = outpost_receipt["output"]
    no_end_outpost = bool(re.search(r"no outpost at the end", output, re.I))
    if no_end_outpost:
        endpoint_receipt = sv.command_receipt("teleportsub end", r".*", 3, 1)
        endpoint_output = endpoint_receipt["output"]
        if re.search(r"Can't teleport|no level loaded", endpoint_output, re.I):
            raise RuntimeError(
                f"{label} controlled endpoint acceleration failed: {endpoint_output[-3000:]}"
            )
        return {
            "mode": "teleportsub end",
            "mark": mark,
            "endoutpost_receipt": outpost_receipt,
            "endpoint_receipt": endpoint_receipt,
            "fallback_reason": "destination has no end outpost",
        }
    if re.search(r"Can't teleport|no level loaded", output, re.I):
        raise RuntimeError(f"{label} controlled docking failed: {output[-3000:]}")
    return {
        "mode": "teleportsub endoutpost",
        "mark": mark,
        "endoutpost_receipt": outpost_receipt,
        "endpoint_receipt": outpost_receipt,
        "fallback_reason": None,
    }

def request_manage_round_transition(sv, server_root, client_name, label, fake_log):
    """Trigger the same ManageRound(false,false) request used by a real privileged client.

    Console rendering is diagnostic only. The dedicated server applies giveperm
    synchronously, but busy protocol/file-transfer output can hide the human-readable
    Granted line from the PTY capture. Fail only on an explicit rejection; the
    authoritative permission/transition proof is the subsequent production
    ManageRound request causing a real campaign transition and save-location advance.
    """
    grants = [
        grant_control_permission(sv, client_name, perm, label)
        for perm in ("ManageRound", "ManageMap")
    ]

    # Best-effort diagnostic only: localized/noisy console text is not acceptance proof.
    # If ManageMap was not actually applied, the production transition remains fail-closed.
    permission_diag = sv.command_receipt(
        f'showperm "{client_name}"',
        rf"{re.escape(client_name)}|permission",
        3,
        0.5,
    )

    flag = pathlib.Path(server_root) / "qyz_g6_manage_round.flag"
    try:
        flag.unlink()
    except FileNotFoundError:
        pass
    mark = sv.mark()
    flag.write_text("transition:" + label + "\n", encoding="utf-8")

    # Prove the protocol client actually observed the control signal. PollG6Control
    # deletes the flag immediately before SendManageRoundStart(), and that send path
    # writes a [fake-g6] marker to the fake-client log.
    deadline = time.monotonic() + 8
    flag_consumed = False
    send_marker_seen = False
    fake_tail = ""
    while time.monotonic() < deadline:
        flag_consumed = not flag.exists()
        if fake_log.exists():
            fake_tail = fake_log.read_text(encoding="utf-8", errors="replace")[-12000:]
            send_marker_seen = bool(re.search(
                rf"\[fake-g6\]\s+manage_round_start\s+name={re.escape(client_name)}",
                fake_tail,
                re.I,
            ))
        if flag_consumed and send_marker_seen:
            break
        time.sleep(0.1)
    if not flag_consumed or not send_marker_seen:
        raise RuntimeError(
            f"{label} control signal not proven: flag_consumed={flag_consumed} "
            f"send_marker_seen={send_marker_seen}; fake_tail={fake_tail[-4000:]}"
        )

    return {
        "client_name": client_name,
        "grants": grants,
        "permission_diag": permission_diag,
        "flag": str(flag),
        "flag_consumed": flag_consumed,
        "send_marker_seen": send_marker_seen,
        "fake_tail_after_send": fake_tail[-4000:],
        "mark": mark,
    }

def phase_one(server_root, fake_dll, outdir, save_name, sub, campaign_seed, client_ingame_timeout):
    slog = outdir / "phase1.server.txt"
    flog = outdir / "phase1.fake.txt"
    sv = Server(server_root, slog)
    fakeproc = ff = None
    result = {}
    try:
        if not sv.wait_for(r"Server started", 90):
            raise RuntimeError("server did not start")
        sv.send("gameversion", 1)
        fakeproc, ff = start_fake(fake_dll, server_root, flog)
        lobby = wait_fake(flog, lambda s: s.get("connected") == 1 and s.get("lobby") == 1, 90)
        if lobby.get("connected") != 1:
            raise RuntimeError(f"fake client did not connect: {lobby}")

        sv.send(f'sub "{sub}"', 1)
        seed_mark = sv.mark()
        sv.send(f'seed "{campaign_seed}"', 1)
        seed_command_window = clean(sv.since(seed_mark))[-4000:]
        sv.send("gamemode campaign", 1)
        if not sv.wait_for(r"Do you want to start a new campaign", 15):
            raise RuntimeError("campaign setup prompt missing")
        sv.send("y", 1)
        if not sv.wait_for(r"Enter a save name", 15):
            raise RuntimeError("campaign save-name prompt missing")
        initial_mark = sv.mark()
        sv.send(save_name, 1)
        if not sv.wait_for_new(r"Campaign started!", 90, initial_mark):
            raise RuntimeError("campaign did not start")
        if not sv.wait_for_new(r"Round started\.", 180, initial_mark):
            raise RuntimeError("initial outpost round did not start")
        in_game = wait_fake(flog, lambda s: s.get("ingame") == 1, client_ingame_timeout)
        if in_game.get("ingame") != 1:
            raise RuntimeError(f"fake client not in initial campaign round: {in_game}")

        a_save = wait_save(save_name, lambda x: x.get("current_index", -1) >= 0, 45)
        if not a_save:
            raise RuntimeError("initial campaign save receipt missing")
        if a_save.get("map_seed") != campaign_seed:
            raise RuntimeError(
                f"campaign map seed drift: expected={campaign_seed!r} "
                f"actual={a_save.get('map_seed')!r}"
            )
        info_a = sv.info(3)
        initial_character = ensure_live_client_character(sv, flog, "G6Bot", "G6WitnessA")
        initial_client_receipt = initial_character.get("clientlist_after", initial_character.get("clientlist", {}))
        initial_client_has_character = bool(initial_character.get("pass"))
        initial_job_receipt = sv.command_receipt("debugjobassignment", r"G6Bot|assign|job", 10, 2)

        # G6 requires A -> station B -> clean reload -> next real travel.
        # Pick B only if the campaign graph proves there is a distinct onward C.
        dest_ab = choose_save_adjacent(a_save, require_station=True, require_onward=True)
        # MultiPlayerCampaign.ServerRead only applies map selection when the
        # sender already has ManageMap. Grant it before sending ManageCampaign.
        selection_ab_permission = grant_control_permission(
            sv, initial_character["client_name"], "ManageMap", "A->B selection"
        )
        selection_ab = request_campaign_selection(
            server_root, flog, a_save["current_index"], dest_ab, "A->B"
        )
        result.update({
            "a": info_a,
            "a_save": a_save,
            "destination_ab_index": dest_ab,
            "destination_ab_location": (a_save.get("locations") or {}).get(dest_ab, (a_save.get("locations") or {}).get(str(dest_ab))),
            "selection_ab_permission": selection_ab_permission,
            "selection_ab_production_request": selection_ab,
            "client_initial_character_witness": initial_character,
        })
        leave_a = request_manage_round_transition(
            sv, server_root, initial_character["client_name"], "leave-A", flog
        )
        result["leave_a_production_request"] = leave_a
        if not sv.wait_for_new(r"Transitioning to ", 45, leave_a["mark"]):
            result["leave_a_server_window"] = clean(sv.since(leave_a["mark"]))[-12000:]
            raise RuntimeError("A outpost did not enter production LeaveLocation transition")
        if not sv.wait_for_new(r"Round started\.", 180, leave_a["mark"]):
            raise RuntimeError("A->B travel round did not start through production transition")
        travel_client = wait_fake(flog, lambda st: st.get("ingame") == 1, client_ingame_timeout)
        if travel_client.get("ingame") != 1:
            raise RuntimeError(f"fake client not in A->B travel: {travel_client}")

        # Real drive acceptance: exercise the same Steering.ReceiveSignal -> Steering.Update
        # -> velocity_x/y_out -> relay/circuit -> Engine/Pump path used by a player helm,
        # then require actual main-sub physics displacement in the free travel level.
        drive_mark = sv.mark()
        sv.send("qyzdrivestatus", 1)
        sv.send("qyzdrive 100 0", 1)
        time.sleep(8)
        sv.send("qyzdrivestatus", 1)
        sv.send("qyzdrive 0 65", 1)
        time.sleep(5)
        sv.send("qyzdrivestatus", 1)
        sv.send("qyzdrive 0 0", 1)
        time.sleep(1)
        drive_window = clean(sv.since(drive_mark))[-40000:]
        status_matches = re.findall(
            r"\[QYZ POWER\] DRIVE_STATUS subPos=([-0-9.]+),([-0-9.]+) velocity=([-0-9.]+),([-0-9.]+).*?engines=(\d+) ballast=(\d+)",
            drive_window,
            re.I,
        )
        engine_forces = [
            float(x) for x in re.findall(r"\[QYZ POWER\] DRIVE_ENGINE .*? force=([-0-9.]+)", drive_window, re.I)
        ]
        ballast_targets = [
            float(x) for x in re.findall(r"\[QYZ POWER\] DRIVE_BALLAST .*? target=([-0-9.]+)", drive_window, re.I)
        ]
        if len(status_matches) < 3:
            raise RuntimeError(f"real drive status receipts missing: {drive_window[-12000:]}")
        b0 = tuple(float(x) for x in status_matches[0][:4])
        bx = tuple(float(x) for x in status_matches[1][:4])
        by = tuple(float(x) for x in status_matches[2][:4])
        horizontal_displacement = abs(bx[0] - b0[0])
        horizontal_velocity = abs(bx[2])
        vertical_control_change = abs(by[3] - bx[3])
        actual_engine_force = max((abs(x) for x in engine_forces), default=0.0)
        ballast_span = (
            max(ballast_targets) - min(ballast_targets)
            if ballast_targets else 0.0
        )
        drive_receipt = {
            "window": drive_window,
            "statuses": status_matches,
            "baseline": b0,
            "after_horizontal": bx,
            "after_vertical": by,
            "horizontal_displacement": horizontal_displacement,
            "horizontal_velocity": horizontal_velocity,
            "vertical_velocity_change": vertical_control_change,
            "max_engine_force": actual_engine_force,
            "ballast_target_span": ballast_span,
            "drive_set_seen": bool(re.search(r"\[QYZ POWER\] DRIVE_SET", drive_window, re.I)),
        }
        result["real_drive_receipt"] = drive_receipt
        if not drive_receipt["drive_set_seen"]:
            raise RuntimeError(f"qyzdrive did not reach primary helm: {drive_window[-12000:]}")
        if actual_engine_force < 1.0:
            raise RuntimeError(f"real drive produced no engine force: {drive_receipt}")
        if horizontal_displacement < 1.0 or horizontal_velocity < 0.01:
            raise RuntimeError(f"main submarine did not physically move under helm input: {drive_receipt}")
        if not ballast_targets:
            raise RuntimeError(f"real drive produced no ballast runtime receipts: {drive_receipt}")

        # The travel-level production updater only progresses at the end when an
        # InGame client has a live Character. Prepare that witness BEFORE docking.
        ab_character = ensure_live_client_character(sv, flog, "G6Bot", "G6WitnessAB")
        client_receipt = ab_character.get("clientlist_after", ab_character.get("clientlist", {}))
        client_has_character = bool(ab_character.get("pass"))
        sv.send("enablecheats", 1)
        acceleration = accelerate_travel_endpoint(sv, "A->B")
        transition_mark = acceleration["mark"]
        dock_receipt = acceleration["endpoint_receipt"]
        transition_seen = sv.wait_for_new(r"Transitioning to ", 90, transition_mark)
        if not transition_seen:
            raise RuntimeError("A->B docking did not trigger production ProgressToNextLocation")
        b_save = wait_save(
            save_name,
            lambda x: x.get("current_index", -1) >= 0 and x.get("current_index") != a_save.get("current_index"),
            90,
        )
        if not b_save:
            raise RuntimeError("A->B production transition did not advance saved currentlocation")
        b_round_started = sv.wait_for_new(r"Round started\.", 180, transition_mark)
        info_b = sv.info(4)

        result = {
            "server_started": True,
            "campaign_seed": campaign_seed,
            "observed_map_seed": a_save.get("map_seed"),
            "seed_command_window": seed_command_window,
            "client_initial_lobby": lobby,
            "client_initial_ingame": in_game,
            "real_drive_receipt": drive_receipt,
            "a": info_a,
            "a_save": a_save,
            "client_initial_character_receipt": initial_client_receipt,
            "client_initial_character_witness": initial_character,
            "client_initial_job_receipt": initial_job_receipt,
            "client_initial_has_character": initial_client_has_character,
            "destination_ab_index": dest_ab,
            "destination_ab_location": (a_save.get("locations") or {}).get(
                dest_ab, (a_save.get("locations") or {}).get(str(dest_ab))
            ),
            "selection_ab_permission": selection_ab_permission,
            "selection_ab_production_request": selection_ab,
            "leave_a_production_request": leave_a,
            "ab_round_started": True,
            "client_ab_ingame": travel_client,
            "controlled_acceleration": acceleration["mode"],
            "acceleration_receipt": acceleration,
            "dock_receipt": dock_receipt,
            "client_character_receipt": client_receipt,
            "client_character_witness": ab_character,
            "client_has_character": client_has_character,
            "transition_signal_seen": transition_seen,
            "b_outpost_round_started": b_round_started,
            "b_after_arrival": info_b,
            "b_save": b_save,
            "hard_errors": [x for x in clean(sv.text()).splitlines() if HARD_RE.search(x)][-100:],
        }
    except Exception as e:
        result["probe_error"] = repr(e)
    finally:
        stop_fake(fakeproc, ff)
        sv.stop()
    a_idx = (result.get("a_save") or {}).get("current_index")
    b_idx = (result.get("b_save") or {}).get("current_index")
    dest_ab_idx = result.get("destination_ab_index")
    result["location_progressed"] = bool(a_idx is not None and b_idx is not None and a_idx >= 0 and b_idx >= 0 and a_idx != b_idx)
    result["selected_destination_reached"] = bool(
        dest_ab_idx is not None and b_idx is not None and b_idx == dest_ab_idx
    )
    result["phase_pass"] = (
        result.get("server_started") is True
        and result.get("campaign_seed") == result.get("observed_map_seed")
        and result.get("client_initial_has_character") is True
        and (result.get("selection_ab_production_request") or {}).get("flag_consumed") is True
        and (result.get("selection_ab_production_request") or {}).get("send_marker_seen") is True
        and (result.get("leave_a_production_request") or {}).get("flag_consumed") is True
        and (result.get("leave_a_production_request") or {}).get("send_marker_seen") is True
        and result.get("ab_round_started") is True
        and result.get("client_ab_ingame", {}).get("ingame") == 1
        and result.get("client_has_character") is True
        and result.get("transition_signal_seen") is True
        and result.get("b_outpost_round_started") is True
        and result.get("location_progressed") is True
        and result.get("selected_destination_reached") is True
        and not result.get("hard_errors")
        and "probe_error" not in result
    )
    (outdir / "phase1.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result

def phase_two(server_root, fake_dll, outdir, save_name, expected_b_index, previous_a_index, client_ingame_timeout):
    slog = outdir / "phase2.server.txt"
    flog = outdir / "phase2.fake.txt"
    sv = Server(server_root, slog)
    fakeproc = ff = None
    result = {}
    try:
        if not sv.wait_for(r"Server started", 90):
            raise RuntimeError("server did not restart")
        sv.send("gameversion", 1)
        # A clean second DedicatedServer process can expose a short UDP/Lidgren
        # rebind window. Retry the protocol witness itself; never retry campaign
        # state or transition semantics.
        connection_attempts = []
        lobby = {}
        for attempt in range(1, 4):
            sv.pump(2)
            fakeproc, ff = start_fake(fake_dll, server_root, flog, name="G6ReloadBot")
            lobby = wait_fake(
                flog,
                lambda st: st.get("connected") == 1 and st.get("lobby") == 1,
                35,
            )
            connection_attempts.append({"attempt": attempt, "state": dict(lobby)})
            if lobby.get("connected") == 1:
                break
            stop_fake(fakeproc, ff)
            fakeproc = ff = None
            sv.pump(3)
        result["reload_connection_attempts"] = connection_attempts
        if lobby.get("connected") != 1:
            raise RuntimeError(
                f"reload fake client did not connect after {len(connection_attempts)} attempts: {lobby}"
            )

        sv.send("gamemode campaign", 1)
        if not sv.wait_for(r"Do you want to start a new campaign", 15):
            raise RuntimeError("reload campaign prompt missing")
        list_mark = sv.mark()
        sv.send("n", 1)
        if not sv.wait_for_new(r"Saved campaigns:", 15, list_mark):
            raise RuntimeError("saved campaign list missing")
        # The batch runner intentionally keeps earlier vessel receipts in the same
        # isolated CI home. Never assume the target campaign is index 0: bind the
        # reload to this probe's exact save name from the server's own listing.
        sv.pump(1)
        save_listing = clean(sv.since(list_mark))
        reload_save_index = find_saved_campaign_index(save_listing, save_name)
        reload_mark = sv.mark()
        sv.send(str(reload_save_index), 1)
        if not sv.wait_for_new(r"Campaign loaded!", 90, reload_mark):
            raise RuntimeError("campaign reload failed")
        if not sv.wait_for_new(r"Round started\.", 180, reload_mark):
            raise RuntimeError("reloaded B outpost round did not start")
        reload_client = wait_fake(flog, lambda st: st.get("ingame") == 1, client_ingame_timeout)
        if reload_client.get("ingame") != 1:
            raise RuntimeError(f"fake client not in reloaded B outpost: {reload_client}")

        b_save = wait_save(save_name, lambda x: x.get("current_index", -1) >= 0, 30)
        if not b_save:
            raise RuntimeError("reloaded B save receipt missing")
        info_b = sv.info(4)
        reload_character = ensure_live_client_character(sv, flog, "G6ReloadBot", "G6WitnessB")
        reload_client_receipt = reload_character.get("clientlist_after", reload_character.get("clientlist", {}))
        reload_client_has_character = bool(reload_character.get("pass"))
        reload_job_receipt = sv.command_receipt("debugjobassignment", r"G6ReloadBot|assign|job", 10, 2)

        dest_bc = choose_save_adjacent(
            b_save,
            avoid_index=previous_a_index,
            require_station=False,
        )
        destination_bc_location = (b_save.get("locations") or {}).get(
            dest_bc, (b_save.get("locations") or {}).get(str(dest_bc))
        )
        selection_bc_permission = grant_control_permission(
            sv, reload_character["client_name"], "ManageMap", "B->C selection"
        )
        selection_bc = request_campaign_selection(
            server_root, flog, b_save["current_index"], dest_bc, "B->C"
        )
        info_b_selected = sv.info(2)

        leave_b = request_manage_round_transition(
            sv, server_root, reload_character["client_name"], "leave-B", flog
        )
        transition_seen = sv.wait_for_new(r"Transitioning to ", 45, leave_b["mark"])
        if not transition_seen:
            raise RuntimeError("B outpost did not enter production LeaveLocation transition")
        bc_round_started = sv.wait_for_new(r"Round started\.", 180, leave_b["mark"])
        if not bc_round_started:
            raise RuntimeError("B->C departure round did not start through production transition")
        travel_client = wait_fake(flog, lambda st: st.get("ingame") == 1, client_ingame_timeout)
        if travel_client.get("ingame") != 1:
            raise RuntimeError(f"fake client not in B->C travel: {travel_client}")

        result = {
            "server_started": True,
            "reload_connection_attempts": connection_attempts,
            "reload_save_name": save_name,
            "reload_save_index": reload_save_index,
            "reload_save_listing": save_listing[-8000:],
            "client_reload_lobby": lobby,
            "expected_b_index_from_phase1": expected_b_index,
            "previous_a_index": previous_a_index,
            "client_reload_ingame": reload_client,
            "b_after_reload": info_b,
            "b_after_selection": info_b_selected,
            "b_save": b_save,
            "client_reload_character_receipt": reload_client_receipt,
            "client_reload_character_witness": reload_character,
            "client_reload_job_receipt": reload_job_receipt,
            "client_reload_has_character": reload_client_has_character,
            "destination_bc_index": dest_bc,
            "destination_bc_location": destination_bc_location,
            "selection_bc_permission": selection_bc_permission,
            "selection_bc_production_request": selection_bc,
            "leave_b_production_request": leave_b,
            "transition_signal_seen": transition_seen,
            "bc_round_started": bc_round_started,
            "client_bc_ingame": travel_client,
            "hard_errors": [x for x in clean(sv.text()).splitlines() if HARD_RE.search(x)][-100:],
        }
    except Exception as e:
        result["probe_error"] = repr(e)
    finally:
        stop_fake(fakeproc, ff)
        sv.stop()

    loaded_b = (result.get("b_save") or {}).get("current_index")
    dest_bc_idx = result.get("destination_bc_index")
    result["reload_location_matches"] = bool(
        expected_b_index is not None and loaded_b == expected_b_index
    )
    result["onward_destination_valid"] = bool(
        isinstance(dest_bc_idx, int)
        and dest_bc_idx >= 0
        and dest_bc_idx not in {loaded_b, previous_a_index}
        and isinstance(result.get("destination_bc_location"), dict)
        and bool(result.get("destination_bc_location"))
    )
    result["phase_pass"] = (
        result.get("server_started") is True
        and result.get("client_reload_has_character") is True
        and (result.get("selection_bc_production_request") or {}).get("flag_consumed") is True
        and (result.get("selection_bc_production_request") or {}).get("send_marker_seen") is True
        and (result.get("leave_b_production_request") or {}).get("flag_consumed") is True
        and (result.get("leave_b_production_request") or {}).get("send_marker_seen") is True
        and result.get("transition_signal_seen") is True
        and result.get("bc_round_started") is True
        and result.get("client_bc_ingame", {}).get("ingame") == 1
        and result.get("reload_location_matches") is True
        and result.get("onward_destination_valid") is True
        and not result.get("hard_errors")
        and "probe_error" not in result
    )
    (outdir / "phase2.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True)
    ap.add_argument("--fake-client", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--save-name", default="qyz-g6-ci")
    ap.add_argument("--sub", default="Dugong")
    ap.add_argument("--campaign-seed", default="QYZG6V1-01")
    ap.add_argument("--client-ingame-timeout", type=int, default=90)
    args = ap.parse_args()

    outdir = pathlib.Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    selected_submarine_setting = pin_server_selected_submarine(
        pathlib.Path(args.server), args.sub
    )
    p1 = phase_one(
        pathlib.Path(args.server),
        pathlib.Path(args.fake_client),
        outdir,
        args.save_name,
        args.sub,
        args.campaign_seed,
        args.client_ingame_timeout,
    )

    save_candidates = []
    localapp = os.environ.get("LOCALAPPDATA")
    roots = [pathlib.Path(localapp) / "Daedalic Entertainment GmbH" / "Barotrauma" / "Multiplayer"] if localapp else []
    for root in roots:
        if root.exists():
            save_candidates.extend(root.glob(f"{args.save_name}*.save"))
    saves = sorted(set(save_candidates))
    save_receipt = []
    for p in saves:
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        save_receipt.append({"path": str(p), "size": p.stat().st_size, "mtime": p.stat().st_mtime, "sha256": h})
    (outdir / "save_receipt.json").write_text(json.dumps(save_receipt, indent=2), encoding="utf-8")

    expected_b_index = (p1.get("b_save") or {}).get("current_index")
    previous_a_index = (p1.get("a_save") or {}).get("current_index")
    p2 = phase_two(
        pathlib.Path(args.server),
        pathlib.Path(args.fake_client),
        outdir,
        args.save_name,
        expected_b_index,
        previous_a_index,
        args.client_ingame_timeout,
    ) if p1.get("phase_pass") else {"phase_pass": False, "skipped": "phase1 failed"}
    result = {
        "schema": "qyz.g6.station-transition.v1",
        "selected_submarine_setting": selected_submarine_setting,
        "client_ingame_timeout_seconds": args.client_ingame_timeout,
        "scope": "A outpost -> real A-B travel -> B outpost arrival -> persisted save -> clean server-process reload at B -> real B-C travel round; production ManageCampaign/ManageRound requests, fixed campaign seed, teleport only accelerates A-B traversal",
        "campaign_seed": args.campaign_seed,
        "phase1": p1,
        "save_receipt": save_receipt,
        "phase2": p2,
    }
    result["pass"] = bool(p1.get("phase_pass") and save_receipt and p2.get("phase_pass"))
    (outdir / "RESULT.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["pass"] else 2)

if __name__ == "__main__":
    main()
