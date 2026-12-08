#!/usr/bin/env python3
import argparse, hashlib, json, os, pathlib, re, subprocess, time
import pexpect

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

def fake_state(fake_log):
    if not fake_log.exists():
        return {"connected": 0, "lobby": 0, "ingame": 0, "disconnects": 0, "last_error": "no-log"}
    states = []
    for line in fake_log.read_text(encoding="utf-8", errors="replace").splitlines():
        m = FAKE_RE.search(line)
        if m:
            states.append({
                "t": int(m.group(1)), "connected": int(m.group(2)),
                "lobby": int(m.group(3)), "ingame": int(m.group(4)),
                "disconnects": int(m.group(5)), "last_error": m.group(6).strip(),
                "line": line,
            })
    return states[-1] if states else {"connected": 0, "lobby": 0, "ingame": 0, "disconnects": 0, "last_error": "no-state"}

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

    def info(self, settle=2.0):
        before = len(self.text())
        self.send("campaigninfo", settle)
        return parse_info(self.text()[before:])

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
        sv.send(save_name, 1)
        if not sv.wait_for(r"Campaign started!", 90):
            raise RuntimeError("campaign did not start")
        if not sv.wait_for(r"Round started\.", 180):
            raise RuntimeError("initial outpost round did not start")
        in_game = wait_fake(flog, lambda s: s.get("ingame") == 1, 90)
        if in_game.get("ingame") != 1:
            raise RuntimeError(f"fake client not in initial campaign round: {in_game}")

        info_a = sv.info(3)
        dest_ab = choose_destination(info_a, False)
        sv.send(f"campaigndestination {dest_ab}", 2)

        sv.send("end", 8)
        sv.wait_for(r"Round ended\.", 30)
        wait_fake(flog, lambda s: s.get("lobby") == 1, 45)

        sv.send("start", 2)
        if not sv.wait_for(r"Round started\.", 180):
            raise RuntimeError("A->B travel round did not start")
        travel_client = wait_fake(flog, lambda s: s.get("ingame") == 1, 90)
        if travel_client.get("ingame") != 1:
            raise RuntimeError(f"fake client not in A->B travel: {travel_client}")

        sv.send("enablecheats", 1)
        sv.send("teleportsub endoutpost", 2)
        transition_seen = sv.wait_for(r"Round ended\.|Campaign saved|Saving the game to", 120)
        sv.pump(15)
        info_b = sv.info(4)

        result = {
            "server_started": True,
            "client_initial_lobby": lobby,
            "client_initial_ingame": in_game,
            "a": info_a,
            "destination_ab_index": dest_ab,
            "ab_round_started": True,
            "client_ab_ingame": travel_client,
            "controlled_acceleration": "teleportsub endoutpost",
            "transition_signal_seen": transition_seen,
            "b_after_arrival": info_b,
            "hard_errors": [x for x in clean(sv.text()).splitlines() if HARD_RE.search(x)][-100:],
        }
    except Exception as e:
        result["probe_error"] = repr(e)
    finally:
        stop_fake(fakeproc, ff)
        sv.stop()
    a_loc = (result.get("a") or {}).get("current_location")
    b_loc = (result.get("b_after_arrival") or {}).get("current_location")
    result["location_progressed"] = bool(a_loc and b_loc and a_loc != b_loc)
    result["phase_pass"] = (
        result.get("server_started") is True
        and result.get("ab_round_started") is True
        and result.get("client_ab_ingame", {}).get("ingame") == 1
        and result.get("transition_signal_seen") is True
        and result.get("location_progressed") is True
        and not result.get("hard_errors")
        and "probe_error" not in result
    )
    (outdir / "phase1.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result

def phase_two(server_root, fake_dll, outdir, expected_b):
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
        sv.send("0", 1)
        if not sv.wait_for(r"Campaign loaded!", 90):
            raise RuntimeError("campaign reload failed")
        info_b = sv.info(4)

        dest_bc = choose_destination(info_b, True)
        sv.send(f"campaigndestination {dest_bc}", 2)
        sv.send("start", 2)
        if not sv.wait_for(r"Round started\.", 180):
            raise RuntimeError("B->C departure round did not start")
        travel_client = wait_fake(flog, lambda s: s.get("ingame") == 1, 90)
        if travel_client.get("ingame") != 1:
            raise RuntimeError(f"fake client not in B->C travel: {travel_client}")

        sv.send("enablecheats", 1)
        sv.send("teleportsub endoutpost", 2)
        transition_seen = sv.wait_for(r"Round ended\.|Campaign saved|Saving the game to", 120)
        sv.pump(15)
        info_c = sv.info(4)

        result = {
            "server_started": True,
            "client_reload_lobby": lobby,
            "expected_b_from_phase1": expected_b,
            "b_after_reload": info_b,
            "destination_bc_index": dest_bc,
            "bc_round_started": True,
            "client_bc_ingame": travel_client,
            "controlled_acceleration": "teleportsub endoutpost",
            "transition_signal_seen": transition_seen,
            "c_after_arrival": info_c,
            "hard_errors": [x for x in clean(sv.text()).splitlines() if HARD_RE.search(x)][-100:],
        }
    except Exception as e:
        result["probe_error"] = repr(e)
    finally:
        stop_fake(fakeproc, ff)
        sv.stop()
    loaded_b = (result.get("b_after_reload") or {}).get("current_location")
    c_loc = (result.get("c_after_arrival") or {}).get("current_location")
    result["reload_location_matches"] = bool(expected_b and loaded_b and expected_b == loaded_b)
    result["location_progressed"] = bool(loaded_b and c_loc and loaded_b != c_loc)
    result["phase_pass"] = (
        result.get("server_started") is True
        and result.get("bc_round_started") is True
        and result.get("client_bc_ingame", {}).get("ingame") == 1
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

    expected_b = (p1.get("b_after_arrival") or {}).get("current_location")
    p2 = phase_two(pathlib.Path(args.server), pathlib.Path(args.fake_client), outdir, expected_b) if p1.get("phase_pass") else {"phase_pass": False, "skipped": "phase1 failed"}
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
