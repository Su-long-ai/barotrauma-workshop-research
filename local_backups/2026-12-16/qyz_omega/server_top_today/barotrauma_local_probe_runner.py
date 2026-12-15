from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys
import threading
import time
import xml.etree.ElementTree as ET

from winpty import PtyProcess

ROOT = pathlib.Path(r"D:\qyz_r25_server_iso")
if len(sys.argv) < 5:
    raise SystemExit("usage: barotrauma_local_probe_runner.py <runtime-package> <probe-package> <sub-name> <wait-seconds> [done-token] [bot-count]")

runtime_package = sys.argv[1]
probe_name = sys.argv[2]
sub_name = sys.argv[3]
wait_after = int(sys.argv[4])
done_token = sys.argv[5] if len(sys.argv) > 5 else "DONE=true"
bot_count = int(sys.argv[6]) if len(sys.argv) > 6 else 0

cfg = ROOT / "config_player.xml"
tree = ET.parse(cfg)
root = tree.getroot()
rp = root.find("contentpackages").find("regularpackages")
for x in list(rp):
    rp.remove(x)
for p in [
    "DLC/Home & Harbor/filelist.xml",
    "LocalMods/LuaCsForBarotrauma/filelist.xml",
    f"LocalMods/{runtime_package}/filelist.xml",
    f"LocalMods/{probe_name}/filelist.xml",
]:
    ET.SubElement(rp, "package", {"path": p, "enabled": "true"})
ET.indent(tree, space="  ")
tree.write(cfg, encoding="utf-8", xml_declaration=True)

settings_path = ROOT / "serversettings.xml"
if settings_path.exists():
    try:
        stree = ET.parse(settings_path)
        sroot = stree.getroot()
        sroot.set("BotCount", str(bot_count))
        sroot.set("MaxBotCount", str(max(bot_count, 1)))
        sroot.set("SelectedSubmarine", sub_name)
        ET.indent(stree, space="  ")
        stree.write(settings_path, encoding="utf-8", xml_declaration=True)
    except Exception:
        pass

probe = ROOT / "LocalMods" / probe_name
for f in ("RESULT.txt", "boot.txt", "roundstart.txt"):
    try:
        (probe / f).unlink()
    except FileNotFoundError:
        pass

log = ROOT / f"{probe_name}_{runtime_package}_sandbox_live.log"
report_path = ROOT / f"{probe_name}_{runtime_package}_sandbox_report.json"

# Only terminate a stale isolated QYZ DedicatedServer, never arbitrary game/client processes.
subprocess.run(
    [
        "powershell", "-NoProfile", "-NonInteractive", "-Command",
        r"$q=Get-Process DedicatedServer -ErrorAction SilentlyContinue | Where-Object {$_.Path -eq 'D:\qyz_r25_server_iso\DedicatedServer.exe'}; if($q){$q|Stop-Process -Force}; Start-Sleep -Milliseconds 500",
    ],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)

p = PtyProcess.spawn(str(ROOT / "DedicatedServer.exe"), cwd=str(ROOT), dimensions=(220, 90))
buf: list[str] = []
lock = threading.Lock()
stop = False

with log.open("w", encoding="utf-8", errors="replace") as fh:
    def rd():
        while not stop and p.isalive():
            try:
                s = p.read(8192)
                if s:
                    with lock:
                        buf.append(s)
                    fh.write(s)
                    fh.flush()
            except Exception as exc:
                fh.write("\n[reader " + repr(exc) + "]\n")
                fh.flush()
                break

    threading.Thread(target=rd, daemon=True).start()

    def snap():
        with lock:
            return "".join(buf)

    def wait(rx: str, tout: float = 120, start: int = 0):
        rr = re.compile(rx, re.I)
        end = time.time() + tout
        while time.time() < end and p.isalive():
            if rr.search(snap()[start:]):
                return True
            time.sleep(0.2)
        return bool(rr.search(snap()[start:]))

    def send(cmd: str, delay: float = 0.7):
        fh.write("\n>>> " + cmd + "\n")
        fh.flush()
        try:
            p.write(cmd + "\r\n")
        except Exception:
            pass
        time.sleep(delay)

    server_started = wait(r"Server started", 180)
    round_started = False
    if server_started:
        send(f'sub "{sub_name}"', 1)
        start = len(snap())
        send("start", 1)
        round_started = wait(r"Round started\.", 150, start)
        if round_started:
            end = time.time() + wait_after
            while time.time() < end and p.isalive():
                try:
                    result_text = (probe / "RESULT.txt").read_text(encoding="utf-8", errors="replace")
                    if done_token in result_text:
                        break
                except FileNotFoundError:
                    pass
                time.sleep(0.25)
        send("exit", 1)

    stop = True
    try:
        if p.isalive():
            p.terminate(force=True)
    except Exception:
        pass

clean = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", snap())
try:
    result_text = (probe / "RESULT.txt").read_text(encoding="utf-8", errors="replace")
except FileNotFoundError:
    result_text = ""

errors = [
    line for line in clean.splitlines()
    if re.search(r"NaN|invalid new velocity|Unhandled Exception|Fatal Error|MoonSharp.*Exception|error CS\d+", line, re.I)
]
report = {
    "runtime_package": runtime_package,
    "probe": probe_name,
    "sub_name": sub_name,
    "server_started": server_started,
    "round_started": round_started,
    "done_token": done_token,
    "done": done_token in result_text,
    "errors": errors[-80:],
    "result": result_text,
}
report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(report, ensure_ascii=False, indent=2))
raise SystemExit(0 if server_started and round_started and done_token in result_text and not errors else 2)
