import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]); meta_path=pathlib.Path(sys.argv[3])
meta=json.loads(meta_path.read_text(encoding="utf-8"))
events=[x["identifier"] for x in meta.get("event_prefabs",[]) if x.get("identifier")][:10]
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
send("seed QYZ-AA-EVENTS",1)
send("startgame",28)
for ident in events:
    if not p.isalive():break
    send("triggerevent "+ident,3)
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
initialized=[]
conditional=[]
invalid=[]
for ident in events:
    if any(("Initialized event "+ident) in x for x in lines): initialized.append(ident)
    if any(("Could not initialize event "+ident) in x for x in lines): conditional.append(ident)
    if any((ident+" is not a valid event identifier") in x for x in lines): invalid.append(ident)
mission_probe=[x for x in lines if "[QYZ AA Mission Probe]" in x]
severe=[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)]
report={
 "server_started":any("server started" in x.lower() for x in lines),
 "round_started":any("Round started." in x for x in lines),
 "aa_loaded":any("Loading content package Anomalous Artefacts" in x for x in lines),
 "event_targets":events,
 "events_initialized":initialized,
 "events_condition_blocked":conditional,
 "events_invalid":invalid,
 "mission_probe_lines":mission_probe,
 "mission_probe_loaded":any("[QYZ AA Mission Probe] loaded" in x for x in lines),
 "mission_registry_ok":any("[QYZ AA Mission Probe] registered=" in x for x in lines),
 "severe":severe,
 "event_lines":[x for x in lines if re.search(r"Initialized event|Could not initialize event|not a valid event identifier|triggerevent",x,re.I)][-240:],
 "tail":lines[-320:]
}
report["event_registration_ok"]=(len(invalid)==0 and len(initialized)+len(conditional)==len(events))
report["pass"]=all([
 report["server_started"],report["round_started"],report["aa_loaded"],
 report["event_registration_ok"],report["mission_probe_loaded"],report["mission_registry_ok"],
 not report["severe"]
])
(out.with_suffix(".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(1)
