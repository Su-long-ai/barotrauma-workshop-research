import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);targets_path=pathlib.Path(sys.argv[3])
targets=json.loads(targets_path.read_text(encoding="utf-8"))
ids=[x["identifier"] for x in targets]
out.parent.mkdir(parents=True,exist_ok=True)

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
def send(s,delay):
    with lock:buf.append("\n>>> "+s+"\n")
    p.write(s+"\r\n");time.sleep(delay)

time.sleep(12)
send("sub Azimuth",2)
send("enablecheats",2)
send("seed QYZ-AA-ITEMS",1)
send("startgame",28)
for ident in ids:
    if not p.isalive():break
    send("spawnitem "+ident+" random",1.5)
time.sleep(8)
if p.isalive():send("endgame",5)
if p.isalive():send("exit",2)
time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
t.join(timeout=3)
with lock:text="".join(buf)
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
created={}
for ident in ids:
    created[ident]=any(("[QYZ AA Item Probe] created="+ident) in x for x in lines)
not_found=[x for x in lines if re.search(r'Item ".*" not found|Failed to spawn an item',x,re.I)]
severe=[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)]
report={
 "server_started":any("server started" in x.lower() for x in lines),
 "round_started":any("Round started." in x for x in lines),
 "aa_loaded":any("Loading content package Anomalous Artefacts" in x for x in lines),
 "probe_loaded":any("[QYZ AA Item Probe] loaded" in x for x in lines),
 "targets":targets,
 "created":created,
 "created_count":sum(created.values()),
 "not_found":not_found,
 "severe":severe,
 "probe_lines":[x for x in lines if "[QYZ AA Item Probe]" in x][-200:],
 "spawn_lines":[x for x in lines if x.startswith(">>> spawnitem ")],
 "tail":lines[-260:]
}
report["pass"]=all([
 report["server_started"],report["round_started"],report["aa_loaded"],report["probe_loaded"],
 report["created_count"]==len(ids),not report["not_found"],not report["severe"]
])
(out.with_suffix(".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(1)
