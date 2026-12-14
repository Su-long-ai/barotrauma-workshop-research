import json
import os
import pathlib
import re
import sys
import threading
import time

from winpty import PtyProcess

root = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[2])
mode = sys.argv[3].strip().lower()
save_name = sys.argv[4] if len(sys.argv) > 4 else "qyz-cache-persistence"
sub_name = sys.argv[5] if len(sys.argv) > 5 else "Barsuk"
if mode not in {"seed", "verify"}:
    raise SystemExit("mode must be seed or verify")

os.environ["QYZ_QBA_AI_CACHE_PROBE_MODE"] = (
    "persist-seed" if mode == "seed" else "persist-verify"
)
result_path = root / "LocalMods" / "QYZ_QBA_AICacheProbe" / "result.json"
try:
    result_path.unlink()
except FileNotFoundError:
    pass

out.parent.mkdir(parents=True, exist_ok=True)
p = PtyProcess.spawn(
    str(root / "DedicatedServer.exe"),
    cwd=str(root),
    dimensions=(220, 80),
)
buf = []
lock = threading.Lock()
stop = False

def reader():
    while not stop and p.isalive():
        try:
            s = p.read(4096)
            if s:
                with lock:
                    buf.append(s)
        except Exception as exc:
            with lock:
                buf.append("\n[PTY reader ended: " + repr(exc) + "]\n")
            break

thread = threading.Thread(target=reader, daemon=True)
thread.start()

def snap():
    with lock:
        return "".join(buf)

def wait_for(pattern, timeout=60, start_at=0):
    end = time.time() + timeout
    rx = re.compile(pattern, re.I)
    while time.time() < end and p.isalive():
        if rx.search(snap()[start_at:]):
            return True
        time.sleep(0.25)
    return bool(rx.search(snap()[start_at:]))

def send(command, delay=1.2):
    with lock:
        buf.append("\n>>> " + command + "\n")
    try:
        p.write(command + "\r\n")
    except Exception as exc:
        with lock:
            buf.append("\n[PTY write failed: " + repr(exc) + "]\n")
    time.sleep(delay)

def wait_result(timeout=90):
    end = time.time() + timeout
    last = None
    while time.time() < end and p.isalive():
        try:
            if result_path.exists():
                last = json.loads(result_path.read_text(encoding="utf-8"))
                if last.get("Status") in {"PASS", "FAIL"}:
                    return last
        except Exception:
            pass
        time.sleep(0.5)
    return last or {}

server_started = wait_for(r"Server started", 60)
campaign_started = False
campaign_loaded = False
round_started = False
saved_prompt = False
probe = {}

if server_started:
    send('sub "' + sub_name.replace('"', '\\"') + '"', 1.5)
    send("gamemode campaign", 1.5)

    if mode == "seed":
        wait_for(r"Do you want to start a new campaign", 15)
        send("y", 0.8)
        wait_for(r"Enter a save name", 15)
        send(save_name, 1.5)
        campaign_started = wait_for(r"Campaign started!", 90)
        round_started = wait_for(r"Round started\.", 120)
        if campaign_started and round_started:
            probe = wait_result(90)
            if probe.get("Status") == "PASS":
                # The probe itself calls GameServer.SaveAndQuitRound(), which is
                # the real multiplayer-campaign save path. The debug-console
                # "endgame" command only ends the round without serializing the
                # current submarine state.
                wait_for(r"Ending the round|Server started|Campaign", 20)
                send("campaigninfo", 1.0)
    else:
        wait_for(r"Do you want to start a new campaign", 15)
        send("n", 0.8)
        saved_prompt = wait_for(r"Saved campaigns:", 15)
        send("0", 0.8)
        campaign_loaded = wait_for(r"Campaign loaded!", 90)
        if campaign_loaded:
            if re.search(r"Starting a new round", snap(), re.I):
                round_started = wait_for(r"Round started\.", 120)
            else:
                round_started = wait_for(r"Round started\.", 30)
            if round_started:
                probe = wait_result(90)
                send("campaigninfo", 1.0)

    send("exit", 2.0)

time.sleep(1.0)
stop = True
try:
    if p.isalive():
        p.terminate(force=True)
except Exception:
    pass
thread.join(timeout=3)

text = snap()
out.write_text(text, encoding="utf-8", errors="replace")
clean = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", text)
lines = clean.splitlines()
hard = [
    line
    for line in lines
    if re.search(
        r"Unhandled Exception|Fatal Error|error in content package|"
        r"failed to load content|could not load content|duplicate identifier|"
        r"Compilation failed|error CS\d{4}|MoonSharp.*Exception",
        line,
        re.I,
    )
]
report = {
    "mode": mode,
    "server_started": server_started,
    "campaign_started": campaign_started,
    "saved_campaigns_prompt": saved_prompt,
    "campaign_loaded": campaign_loaded,
    "round_started": round_started,
    "probe": probe,
    "hard_errors": hard[-200:],
    "commands": [line for line in lines if line.startswith(">>> ")],
    "tail": lines[-600:],
}
if mode == "seed":
    report["pass"] = bool(
        server_started
        and campaign_started
        and round_started
        and probe.get("Status") == "PASS"
        and probe.get("PersistenceSeeded") is True
        and int(probe.get("PersistenceVirtualUnits", 0)) >= 700
        and not hard
    )
else:
    report["pass"] = bool(
        server_started
        and saved_prompt
        and campaign_loaded
        and round_started
        and probe.get("Status") == "PASS"
        and int(probe.get("PersistenceMatchedBoxes", 0)) >= 1
        and int(probe.get("PersistenceVirtualUnits", 0)) >= 700
        and not hard
    )

out.with_suffix(".json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
print(json.dumps({k: v for k, v in report.items() if k != "tail"}, ensure_ascii=True, indent=2))
if not report["pass"]:
    sys.exit(2)
