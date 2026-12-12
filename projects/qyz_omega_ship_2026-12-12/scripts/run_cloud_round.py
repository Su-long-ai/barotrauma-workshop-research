#!/usr/bin/env python3
import json, pathlib, re, sys, threading, time
from winpty import PtyProcess

server = pathlib.Path(sys.argv[1])
base = pathlib.Path(__file__).resolve().parents[1]
probe = server / "LocalMods" / "QYZ_OMEGA_AI_CLOUD_PROBE"
evidence = base / "evidence" / "cloud" / "latest"
evidence.mkdir(parents=True, exist_ok=True)
for n in ("RESULT.txt","boot.txt","roundstart.txt"):
    try:(probe/n).unlink()
    except FileNotFoundError:pass

p = PtyProcess.spawn(str(server/"DedicatedServer.exe"), cwd=str(server), dimensions=(220,90))
buf=[]; lock=threading.Lock(); stop=False
def reader():
    while not stop and p.isalive():
        try:
            s=p.read(8192)
            if s:
                with lock:buf.append(s)
        except Exception as e:
            with lock:buf.append("\n[reader "+repr(e)+"]\n")
            break
threading.Thread(target=reader,daemon=True).start()
def snap():
    with lock:return "".join(buf)
def wait(rx, timeout=120, start=0):
    rr=re.compile(rx,re.I); end=time.time()+timeout
    while time.time()<end and p.isalive():
        if rr.search(snap()[start:]): return True
        time.sleep(.25)
    return bool(rr.search(snap()[start:]))
def send(x, delay=.8):
    try:p.write(x+"\r\n")
    except Exception:pass
    time.sleep(delay)

server_started=wait(r"Server started",180)
round_started=False
if server_started:
    send('sub "乾元·极 [R33 RUNTIME]"',1)
    send("gamemode sandbox",1)
    mark=len(snap()); send("start",1)
    round_started=wait(r"Round started\.",150,mark)
    if round_started:
        end=time.time()+110
        while time.time()<end and p.isalive():
            try:
                txt=(probe/"RESULT.txt").read_text(encoding="utf-8",errors="replace")
                if "PASS=" in txt: break
            except FileNotFoundError:
                pass
            time.sleep(.5)
    send("exit",1)
stop=True
try:
    if p.isalive(): p.terminate(force=True)
except Exception:pass

clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",snap())
(evidence/"SERVER.log").write_text(clean,encoding="utf-8",errors="replace")
try: result=(probe/"RESULT.txt").read_text(encoding="utf-8",errors="replace")
except FileNotFoundError: result=""
hard=[x for x in clean.splitlines() if re.search(
    r"Unhandled Exception|Fatal Error|failed to load content|could not load content|duplicate identifier|Compilation failed|error CS\d+|MoonSharp.*Exception",
    x,re.I)]
passed=("PASS=true" in result.lower()) and server_started and round_started and not hard
report={
    "server_started":server_started,
    "round_started":round_started,
    "probe_boot":(probe/"boot.txt").exists(),
    "probe_roundstart":(probe/"roundstart.txt").exists(),
    "probe_result":result,
    "material_errors":hard[-120:],
    "pass":passed,
    "tail":clean.splitlines()[-240:],
}
(evidence/"ROUND_RESULT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="tail"},ensure_ascii=False,indent=2))
raise SystemExit(0 if passed else 2)
