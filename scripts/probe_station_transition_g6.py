#!/usr/bin/env python3
import argparse, hashlib, json, os, pathlib, re, subprocess, time
import xml.etree.ElementTree as ET
import pexpect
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
    for line in lines:
        s = line.strip()
        if "Current location:" in s:
            current = s.split("Current location:", 1)[1].strip()
        else:
            m = re.match(r"^(\d+)\.\s+(.*)$", s)
            if m:
                destinations.append({"index": int(m.group(1)), "name": m.group(2).strip()})
    return {"current_location": current, "destinations": destinations[-20:]}

def save_path_for(save_name):
    roots = [
        pathlib.Path.home() / ".local/share/Daedalic Entertainment GmbH/Barotrauma/Multiplayer",
    ]
    for root in roots:
        p = root / f"{save_name}.save"
        if p.exists():
            return p
    return None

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
    return {
        "path": str(path),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "bytes": path.stat().st_size,
        "current_index": current,
        "selected_index": selected,
        "current": locs.get(current),
        "selected": locs.get(selected),
    }

def wait_save(save_name, predicate, timeout=90):
    end = time.monotonic() + timeout
    last = None
    while time.monotonic() < end:
        p = save_path_for(save_name)
        last = inspect_save(p)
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
        self.logf = self.log_path.open("w", encoding="utf-8", errors="replace")
        self.p = pexpect.spawn(
            str(self.root / "DedicatedServer"),
            cwd=str(self.root),
            env={**os.environ, "TERM": "xterm"},
            encoding="utf-8",
            codec_errors="replace",
            timeout=5,
        )
        self.p.logfile_read = self.logf

    def pump(self, seconds, patterns=()):
        end = time.monotonic() + seconds
        pats = [r"\x1b\[6n"] + list(patterns) + [pexpect.EOF, pexpect.TIMEOUT]
        found = set()
        while time.monotonic() < end and self.p.isalive():
            timeout = min(1.0, max(0.05, end - time.monotonic()))
            try:
                i = self.p.expect(pats, timeout=timeout)
            except Exception:
                continue
            if i == 0:
                self.p.send("\x1b[1;1R")
            elif 1 <= i <= len(patterns):
                found.add(patterns[i - 1])
            elif i == len(patterns) + 1:
                break
        self.logf.flush()
        return found

    def wait_for(self, pattern, timeout):
        end = time.monotonic() + timeout
        while time.monotonic() < end and self.p.isalive():
            found = self.pump(min(1.0, end - time.monotonic()), [pattern])
            if pattern in found:
                return True
            if re.search(pattern, self.text(), re.I):
                return True
        return bool(re.search(pattern, self.text(), re.I))

    def send(self, command, settle=1.0):
        self.p.sendline(command)
        self.pump(settle)

    def text(self):
        self.logf.flush()
        return self.log_path.read_text(encoding="utf-8", errors="replace")

    def mark(self):
        return len(self.text())

    def since(self, mark):
        return self.text()[mark:]

    def wait_for_new(self, pattern, timeout, mark):
        end = time.monotonic() + timeout
        while time.monotonic() < end and self.p.isalive():
            self.pump(min(1.0, end - time.monotonic()))
            if re.search(pattern, self.since(mark), re.I):
                return True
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
        if markers:
            parsed["raw_status_tail"] = clean_lines[markers[-1]:markers[-1] + 40]
        else:
            parsed["raw_status_tail"] = clean_lines[-80:]
        return parsed

    def stop(self):
        try:
            if self.p.isalive():
                self.send("exit", 1.0)
        except Exception:
            pass
        try:
            if self.p.isalive():
                self.p.close(force=True)
        except Exception:
            pass
        try:
            self.logf.close()
        except Exception:
            pass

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
    proc = subprocess.Popen(
        ["dotnet", str(fake_dll), "127.0.0.1", "27015", "1", str(seconds), name, "1"],
        cwd=str(server_root),
        env={**os.environ, "BARO_DIR": str(server_root)},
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

def ensure_live_client_character(sv, fake_log, client_prefix, witness_name):
    """Prove that the connected protocol client owns a live server-side character.

    GameServer.WriteClientList serializes CharacterId=client.Character.ID, or zero
    when no server-side character exists. That network value is authoritative.
    Console clientlist is retained only as a diagnostic receipt because its output
    can be drowned by file-transfer/compression chatter in a headless PTY.
    """
    expected_name = f"{client_prefix}01"
    natural = wait_fake(
        fake_log,
        lambda st: st.get("server_client_name") == expected_name
        and st.get("server_client_ingame") == 1
        and st.get("character_id", 0) > 0,
        20,
    )
    first = sv.command_receipt("clientlist", rf"{re.escape(client_prefix)}", 3, 0.5)
    if natural.get("character_id", 0) > 0:
        return {
            "mode": "NATURAL_SERVER_CHARACTER",
            "client_name": expected_name,
            "character_id": natural["character_id"],
            "network_character": natural,
            "initial_clientlist": first,
            "final_clientlist": first,
            "pass": True,
        }

    # Controlled G6 harness fallback only. It is not natural-spawn or ClientGate evidence.
    sv.send("enablecheats", 1)
    spawn_mark = sv.mark()
    sv.send(f'spawn mechanic inside Team1 true "{witness_name}"', 2)
    spawn_output = clean(sv.since(spawn_mark))
    if re.search(r"not found|invalid|error", spawn_output, re.I):
        raise RuntimeError(f"G6 witness spawn rejected: {spawn_output[-4000:]}")

    assign_mark = sv.mark()
    sv.send(f'setclientcharacter "{expected_name}" "{witness_name}"', 2)
    assign_output = clean(sv.since(assign_mark))
    if re.search(r"not found|Invalid parameters|Error", assign_output, re.I):
        raise RuntimeError(f"setclientcharacter rejected: {assign_output[-4000:]}")

    assigned = wait_fake(
        fake_log,
        lambda st: st.get("server_client_name") == expected_name
        and st.get("server_client_ingame") == 1
        and st.get("character_id", 0) > 0,
        20,
    )
    final = sv.command_receipt("clientlist", rf"{re.escape(client_prefix)}", 3, 0.5)
    if assigned.get("character_id", 0) <= 0:
        raise RuntimeError(
            "controlled G6 witness assignment did not produce a server ClientList CharacterId: "
            + json.dumps(
                {
                    "expected_client": expected_name,
                    "network_state": assigned,
                    "spawn_output": spawn_output[-4000:],
                    "assign_output": assign_output[-4000:],
                    "clientlist": final,
                },
                ensure_ascii=False,
            )[-8000:]
        )
    return {
        "mode": "CONTROLLED_SERVER_WITNESS",
        "client_name": expected_name,
        "character_id": assigned["character_id"],
        "witness_requested": witness_name,
        "network_character": assigned,
        "initial_clientlist": first,
        "spawn_output": spawn_output[-4000:],
        "assign_output": assign_output[-4000:],
        "final_clientlist": final,
        "pass": True,
    }

def phase_one(server_root, fake_dll, outdir, save_name, sub):
    slog = outdir / "phase1.server.txt"
    flog = outdir / "phase1.fake.txt"
    sv = Server(server_root, slog)
    fakeproc = ff = None
    result = {}
    try:
        if not sv.wait_for(r"Server started", 90):
            raise RuntimeError("server did not start")
        fakeproc, ff = start_fake(fake_dll, server_root, flog)
        lobby = wait_fake(flog, lambda s: s.get("connected") == 1 and s.get("lobby") == 1, 90)
        if lobby.get("connected") != 1:
            raise RuntimeError(f"fake client did not connect: {lobby}")

        sv.send(f'sub "{sub}"', 1)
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
        in_game = wait_fake(flog, lambda s: s.get("ingame") == 1, 90)
        if in_game.get("ingame") != 1:
            raise RuntimeError(f"fake client not in initial campaign round: {in_game}")

        a_save = wait_save(save_name, lambda x: x.get("current_index", -1) >= 0, 45)
        if not a_save:
            raise RuntimeError("initial campaign save receipt missing")
        info_a = sv.info(3)
        initial_character = ensure_live_client_character(sv, flog, "G6Bot", "G6WitnessA")
        initial_client_receipt = initial_character["final_clientlist"]
        initial_client_has_character = bool(initial_character.get("pass"))
        initial_job_receipt = sv.command_receipt("debugjobassignment", r"G6Bot|assign|job", 10, 2)

        dest_ab = 0
        destination_mark = sv.mark()
        sv.send(f"campaigndestination {dest_ab}", 2)
        destination_output = clean(sv.since(destination_mark))
        if re.search(r"Index out of bounds|No campaign active", destination_output, re.I):
            raise RuntimeError(f"A->B destination selection rejected: {destination_output[-3000:]}")

        outpost_end_mark = sv.mark()
        sv.send("end", 2)
        if not sv.wait_for_new(r"Round ended\.|Campaign saved|Saving the game to", 45, outpost_end_mark):
            raise RuntimeError("initial outpost round did not save/end")
        wait_fake(flog, lambda st: st.get("lobby") == 1, 45)

        selected_ab_save = wait_save(
            save_name,
            lambda x: (
                x.get("current_index", -1) >= 0
                and x.get("selected_index", -1) >= 0
                and x.get("selected_index") != x.get("current_index")
            ),
            45,
        )
        if not selected_ab_save:
            raise RuntimeError("A->B destination was not persisted in campaign save")

        ab_mark = sv.mark()
        sv.send("start", 2)
        if not sv.wait_for_new(r"Round started\.", 180, ab_mark):
            raise RuntimeError("A->B travel round did not start")
        travel_client = wait_fake(flog, lambda s: s.get("ingame") == 1, 90)
        if travel_client.get("ingame") != 1:
            raise RuntimeError(f"fake client not in A->B travel: {travel_client}")

        sv.send("enablecheats", 1)
        dock_receipt = sv.command_receipt("teleportsub endoutpost", r".*", 3, 2)
        if re.search(r"Can't teleport|no outpost at the end|no level loaded", dock_receipt["output"], re.I):
            raise RuntimeError(f"A->B controlled docking failed: {dock_receipt['output'][-3000:]}")
        ab_character = ensure_live_client_character(sv, flog, "G6Bot", "G6WitnessAB")
        client_receipt = ab_character["final_clientlist"]
        client_has_character = bool(ab_character.get("pass"))
        transition_mark = sv.mark()
        sv.send("end", 2)
        transition_seen = sv.wait_for_new(r"Round ended\.|Campaign saved|Saving the game to", 120, transition_mark)
        sv.pump(10)
        b_save = wait_save(
            save_name,
            lambda x: x.get("current_index", -1) >= 0 and x.get("current_index") != a_save.get("current_index"),
            60,
        )
        info_b = sv.info(4)

        result = {
            "server_started": True,
            "client_initial_lobby": lobby,
            "client_initial_ingame": in_game,
            "a": info_a,
            "a_save": a_save,
            "client_initial_character_receipt": initial_client_receipt,
            "client_initial_character_witness": initial_character,
            "client_initial_job_receipt": initial_job_receipt,
            "client_initial_has_character": initial_client_has_character,
            "destination_ab_index": dest_ab,
            "destination_ab_console_output": destination_output,
            "destination_ab_save": selected_ab_save,
            "ab_round_started": True,
            "client_ab_ingame": travel_client,
            "controlled_acceleration": "teleportsub endoutpost",
            "dock_receipt": dock_receipt,
            "client_character_receipt": client_receipt,
            "client_character_witness": ab_character,
            "client_has_character": client_has_character,
            "transition_signal_seen": transition_seen,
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
    result["location_progressed"] = bool(a_idx is not None and b_idx is not None and a_idx >= 0 and b_idx >= 0 and a_idx != b_idx)
    result["phase_pass"] = (
        result.get("server_started") is True
        and result.get("client_initial_has_character") is True
        and result.get("ab_round_started") is True
        and result.get("client_ab_ingame", {}).get("ingame") == 1
        and result.get("client_has_character") is True
        and result.get("transition_signal_seen") is True
        and result.get("location_progressed") is True
        and not result.get("hard_errors")
        and "probe_error" not in result
    )
    (outdir / "phase1.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result

def phase_two(server_root, fake_dll, outdir, save_name, expected_b_index):
    slog = outdir / "phase2.server.txt"
    flog = outdir / "phase2.fake.txt"
    sv = Server(server_root, slog)
    fakeproc = ff = None
    result = {}
    try:
        if not sv.wait_for(r"Server started", 90):
            raise RuntimeError("server did not restart")
        fakeproc, ff = start_fake(fake_dll, server_root, flog, name="G6ReloadBot")
        lobby = wait_fake(flog, lambda s: s.get("connected") == 1 and s.get("lobby") == 1, 90)
        if lobby.get("connected") != 1:
            raise RuntimeError(f"reload fake client did not connect: {lobby}")

        sv.send("gamemode campaign", 1)
        if not sv.wait_for(r"Do you want to start a new campaign", 15):
            raise RuntimeError("reload campaign prompt missing")
        sv.send("n", 1)
        if not sv.wait_for(r"Saved campaigns:", 15):
            raise RuntimeError("saved campaign list missing")
        reload_mark = sv.mark()
        sv.send("0", 1)
        if not sv.wait_for_new(r"Campaign loaded!", 90, reload_mark):
            raise RuntimeError("campaign reload failed")
        if not sv.wait_for_new(r"Round started\.", 180, reload_mark):
            raise RuntimeError("reloaded B outpost round did not start")
        reload_client = wait_fake(flog, lambda st: st.get("ingame") == 1, 90)
        if reload_client.get("ingame") != 1:
            raise RuntimeError(f"fake client not in reloaded B outpost: {reload_client}")
        b_save = wait_save(save_name, lambda x: x.get("current_index", -1) >= 0, 30)
        if not b_save:
            raise RuntimeError("reloaded B save receipt missing")
        info_b = sv.info(4)
        reload_character = ensure_live_client_character(sv, flog, "G6ReloadBot", "G6WitnessB")
        reload_client_receipt = reload_character["final_clientlist"]
        reload_client_has_character = bool(reload_character.get("pass"))
        reload_job_receipt = sv.command_receipt("debugjobassignment", r"G6ReloadBot|assign|job", 10, 2)

        dest_bc = 0
        destination_mark = sv.mark()
        sv.send(f"campaigndestination {dest_bc}", 2)
        destination_output = clean(sv.since(destination_mark))
        if re.search(r"Index out of bounds|No campaign active", destination_output, re.I):
            raise RuntimeError(f"B->C destination selection rejected: {destination_output[-3000:]}")

        b_outpost_end_mark = sv.mark()
        sv.send("end", 2)
        if not sv.wait_for_new(r"Round ended\.|Campaign saved|Saving the game to", 45, b_outpost_end_mark):
            raise RuntimeError("reloaded B outpost round did not save/end")
        wait_fake(flog, lambda st: st.get("lobby") == 1, 45)

        selected_bc_save = wait_save(
            save_name,
            lambda x: (
                x.get("current_index", -1) >= 0
                and x.get("selected_index", -1) >= 0
                and x.get("selected_index") != x.get("current_index")
            ),
            45,
        )
        if not selected_bc_save:
            raise RuntimeError("B->C destination was not persisted in campaign save")

        bc_mark = sv.mark()
        sv.send("start", 2)
        if not sv.wait_for_new(r"Round started\.", 180, bc_mark):
            raise RuntimeError("B->C departure round did not start")
        travel_client = wait_fake(flog, lambda s: s.get("ingame") == 1, 90)
        if travel_client.get("ingame") != 1:
            raise RuntimeError(f"fake client not in B->C travel: {travel_client}")

        sv.send("enablecheats", 1)
        dock_receipt = sv.command_receipt("teleportsub endoutpost", r".*", 3, 2)
        if re.search(r"Can't teleport|no outpost at the end|no level loaded", dock_receipt["output"], re.I):
            raise RuntimeError(f"B->C controlled docking failed: {dock_receipt['output'][-3000:]}")
        bc_character = ensure_live_client_character(sv, flog, "G6ReloadBot", "G6WitnessBC")
        client_receipt = bc_character["final_clientlist"]
        client_has_character = bool(bc_character.get("pass"))
        transition_mark = sv.mark()
        sv.send("end", 2)
        transition_seen = sv.wait_for_new(r"Round ended\.|Campaign saved|Saving the game to", 120, transition_mark)
        sv.pump(10)
        c_save = wait_save(
            save_name,
            lambda x: x.get("current_index", -1) >= 0 and x.get("current_index") != b_save.get("current_index"),
            60,
        )
        info_c = sv.info(4)

        result = {
            "server_started": True,
            "client_reload_lobby": lobby,
            "expected_b_index_from_phase1": expected_b_index,
            "client_reload_ingame": reload_client,
            "b_after_reload": info_b,
            "b_save": b_save,
            "client_reload_character_receipt": reload_client_receipt,
            "client_reload_character_witness": reload_character,
            "client_reload_job_receipt": reload_job_receipt,
            "client_reload_has_character": reload_client_has_character,
            "destination_bc_index": dest_bc,
            "destination_bc_console_output": destination_output,
            "destination_bc_save": selected_bc_save,
            "bc_round_started": True,
            "client_bc_ingame": travel_client,
            "controlled_acceleration": "teleportsub endoutpost",
            "dock_receipt": dock_receipt,
            "client_character_receipt": client_receipt,
            "client_character_witness": bc_character,
            "client_has_character": client_has_character,
            "transition_signal_seen": transition_seen,
            "c_after_arrival": info_c,
            "c_save": c_save,
            "hard_errors": [x for x in clean(sv.text()).splitlines() if HARD_RE.search(x)][-100:],
        }
    except Exception as e:
        result["probe_error"] = repr(e)
    finally:
        stop_fake(fakeproc, ff)
        sv.stop()
    loaded_b = (result.get("b_save") or {}).get("current_index")
    c_idx = (result.get("c_save") or {}).get("current_index")
    result["reload_location_matches"] = bool(expected_b_index is not None and loaded_b == expected_b_index)
    result["location_progressed"] = bool(loaded_b is not None and c_idx is not None and loaded_b >= 0 and c_idx >= 0 and loaded_b != c_idx)
    result["phase_pass"] = (
        result.get("server_started") is True
        and result.get("client_reload_has_character") is True
        and result.get("bc_round_started") is True
        and result.get("client_bc_ingame", {}).get("ingame") == 1
        and result.get("client_has_character") is True
        and result.get("transition_signal_seen") is True
        and result.get("reload_location_matches") is True
        and result.get("location_progressed") is True
        and not result.get("hard_errors")
        and "probe_error" not in result
    )
    (outdir / "phase2.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True)
    ap.add_argument("--fake-client", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--save-name", default="qyz-g6-ci")
    ap.add_argument("--sub", default="Dugong")
    args = ap.parse_args()

    outdir = pathlib.Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    p1 = phase_one(pathlib.Path(args.server), pathlib.Path(args.fake_client), outdir, args.save_name, args.sub)

    save_candidates = []
    for root in [
        pathlib.Path.home() / ".local/share/Daedalic Entertainment GmbH/Barotrauma/Multiplayer",
        pathlib.Path.home() / ".local/share/Daedalic Entertainment GmbH/Barotrauma/Multiplayer/",
    ]:
        if root.exists():
            save_candidates.extend(root.glob(f"{args.save_name}*.save"))
    saves = sorted(set(save_candidates))
    save_receipt = []
    for p in saves:
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        save_receipt.append({"path": str(p), "size": p.stat().st_size, "mtime": p.stat().st_mtime, "sha256": h})
    (outdir / "save_receipt.json").write_text(json.dumps(save_receipt, indent=2), encoding="utf-8")

    expected_b_index = (p1.get("b_save") or {}).get("current_index")
    p2 = phase_two(pathlib.Path(args.server), pathlib.Path(args.fake_client), outdir, args.save_name, expected_b_index) if p1.get("phase_pass") else {"phase_pass": False, "skipped": "phase1 failed"}
    result = {
        "schema": "qyz.g6.station-transition.v1",
        "scope": "controlled campaign transition using one real protocol client; teleportsub endoutpost only accelerates traversal",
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
