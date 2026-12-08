import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);prefab_report=pathlib.Path(sys.argv[3])
out.parent.mkdir(parents=True,exist_ok=True)
prefabs=json.loads(prefab_report.read_text(encoding="utf-8"))
targets=[x["speciesname"].lower() for x in prefabs if x.get("speciesname")]
targets=list(dict.fromkeys(targets))
if not targets:
    raise SystemExit("AA prefab report contains no speciesname values")
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(180,60))
buf=[];lock=threading.Lock();stop=False

def reader():
    while not stop and p.isalive():
        try:
            s=p.read(4096)
            if s:
                with lock:buf.append(s)
        except Exception:break

t=threading.Thread(target=reader,daemon=True);t.start()
def snapshot():
    with lock:return "".join(buf)
def wait_for(pattern,timeout=60):
    end=time.time()+timeout;rx=re.compile(pattern,re.I)
    while time.time()<end and p.isalive():
        if rx.search(snapshot()):return True
        time.sleep(0.25)
    return bool(rx.search(snapshot()))
def send(s,delay=1.5):
    with lock:buf.append("\n>>> "+s+"\n")
    p.write(s+"\r\n");time.sleep(delay)

wait_for(r"Server started",35)
send("sub Azimuth",1)
send("seed QYZ-AA-ENTITY",1)
send("startgame",1)
round_started=wait_for(r"Round started\.",60)
send("enablecheats",2)
cheats_enabled=wait_for(r"cheats.*enabled|enabled.*cheats",10)
for species in targets:
    if p.isalive():
        send("spawn "+species,3)
time.sleep(5)
if p.isalive():
    send("endgame",5)
    send("exit",2)
time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
t.join(timeout=3)
with lock:text="".join(buf)
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
hits={s:any(("[qyz aa probe] character="+s) in x.lower() for x in lines) for s in targets}
errors=[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|could not find.*character|character.*not found|\[Lua.*ERROR",x,re.I)][-200:]
report={
 "server_started":any("server started" in x.lower() for x in lines),
 "round_started":round_started,
 "cheats_enabled":cheats_enabled,
 "aa_loaded":any("Loading content package Anomalous Artefacts" in x for x in lines),
 "probe_loaded":any("[QYZ AA Probe] loaded" in x for x in lines),
 "prefab_targets":targets,
 "target_hits":hits,
 "probe_lines":[x for x in lines if "[QYZ AA Probe]" in x],
 "spawn_lines":[x for x in lines if re.search(r">>> spawn|spawned|spawn character",x,re.I)][-120:],
 "errors":errors
}
report["spawned_count"]=sum(hits.values())
report["pass"]=all([
    report["server_started"],report["round_started"],report["aa_loaded"],report["probe_loaded"],
    report["spawned_count"]>=4,all(hits.values()),not errors
])
(out.with_suffix(".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(1)
