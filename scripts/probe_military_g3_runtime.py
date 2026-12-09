#!/usr/bin/env python3
import json,pathlib,re,sys,threading,time
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);samples_path=pathlib.Path(sys.argv[2]);out=pathlib.Path(sys.argv[3])
samples=json.loads(samples_path.read_text(encoding="utf-8"))
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(220,90))
buf=[];lock=threading.Lock();stop=False
def reader():
    while not stop and p.isalive():
        try:
            s=p.read(8192)
            if s:
                with lock:buf.append(s)
        except Exception:break
threading.Thread(target=reader,daemon=True).start()
def snap():
    with lock:return "".join(buf)
def clean_pty(s):
    # Full product stacks use cursor-addressing/SGR while loading. Match semantic
    # receipts on a cleaned view so ANSI sequences cannot split "Server started"
    # or "Round started." and create a false runtime failure.
    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", s).replace("\r", "")
def wait_for(rx,timeout=60,start=0):
    end=time.time()+timeout;r=re.compile(rx,re.I)
    while time.time()<end and p.isalive():
        if r.search(clean_pty(snap()[start:])):return True
        time.sleep(.2)
    return bool(r.search(clean_pty(snap()[start:])))
def send(s,delay=1.0):
    with lock:buf.append("\n>>> "+s+"\n")
    p.write(s+"\r\n");time.sleep(delay)

server_started=wait_for(r"Server started",180)
round_started=False;selection_confirmed=False;probes=[]
if server_started:
    send('sub "[LRSS] D-15歼星舰"',1.5)
    send("gamemode campaign",1.0)
    wait_for(r"Do you want to start a new campaign",10);send("y",.6)
    wait_for(r"Enter a save name",10);send("qyz-fm-g3",1.5)
    round_started=wait_for(r"Round started\.",100)
    selection_confirmed=bool(re.search(r"Selected sub:\s*\[LRSS\]\s+D-15",snap(),re.I))
    for pkg in samples["packages"]:
        for sample in pkg["samples"]:
            ident=sample["identifier"]
            start=len(snap())
            send(f'spawnitem "{ident}" cargo 1',1.0)
            delta=snap()[start:]
            err=bool(re.search(r'Item ".*" not found|Failed to spawn an item|Unhandled Exception|Fatal Error',delta,re.I))
            probes.append({
              "workshop_id":pkg["workshop_id"],"package":pkg["name"],"identifier":ident,
              "source":sample["source"],"score":sample["score"],"spawn_error":err,
              "error_lines":[x for x in re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",delta).splitlines()
                             if re.search(r"not found|failed|error|exception",x,re.I)][-30:]
            })
    send("endgame",5.0);send("exit",1.0)
time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
text=snap();out.with_suffix(".txt").write_text(text,encoding="utf-8",errors="replace")
clean=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",text);lines=clean.splitlines()
hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception",x,re.I)]
per_pkg={}
for pkg in samples["packages"]:
    wid=pkg["workshop_id"];ps=[x for x in probes if x["workshop_id"]==wid]
    per_pkg[wid]={"name":pkg["name"],"attempted":len(ps),"successful":sum(not x["spawn_error"] for x in ps),"pass":bool(ps and all(not x["spawn_error"] for x in ps))}
report={
 "server_started":server_started,"round_started":round_started,"selection_confirmed":selection_confirmed,
 "per_package":per_pkg,"probes":probes,"hard_errors":hard[-200:]
}
report["pass"]=bool(server_started and round_started and selection_confirmed and all(x["pass"] for x in per_pkg.values()) and not hard)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
