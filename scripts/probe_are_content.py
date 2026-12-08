import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);meta_path=pathlib.Path(sys.argv[3])
meta=json.loads(meta_path.read_text(encoding="utf-8"))
items=[x["identifier"] for x in meta["item_targets"]]
chars=[x["speciesname"] for x in meta["character_targets"]]
events=[x["identifier"] for x in meta["event_prefabs"][:8]]
seeds=[f"QYZ-ARE{i}" for i in range(1,7)]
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
def send(s,d=1.5):
    with lock:buf.append("\n>>> "+s+"\n")
    p.write(s+"\r\n");time.sleep(d)

time.sleep(12)
send("sub Azimuth",2)
send("enablecheats",2)
# First round: instantiate representative ARE content and trigger current event prefabs.
send("seed QYZ-ARE-CONTENT",1);send("startgame",30)
for ident in items:
    if p.isalive():send("spawnitem "+ident+" random",1.2)
for species in chars:
    if p.isalive():send("spawn "+species,2)
for ident in events:
    if p.isalive():send("triggerevent "+ident,2.5)
time.sleep(8)
if p.isalive():send("endgame",7)

# Additional deterministic rounds look for real ARE ruin-module participation.
for seed in seeds:
    if not p.isalive():break
    send("seed "+seed,1);send("startgame",25);send("endgame",6)
if p.isalive():send("exit",3)
time.sleep(2);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
t.join(timeout=3)
with lock:text="".join(buf)
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()

item_hits={i:any(("[QYZ ARE Probe] item="+i) in x for x in lines) for i in items}
char_hits={i.lower():any(("[QYZ ARE Probe] character="+i.lower()) in x.lower() for x in lines) for i in chars}
mission_lines=[x for x in lines if "[QYZ ARE Probe] mission=" in x]
mission_count_lines=[x for x in lines if "[QYZ ARE Probe] mission_count=" in x]
ruin_lines=[x for x in lines if "[QYZ ARE Probe] ruin_module=" in x]
ruin_summary=[x for x in lines if "[QYZ ARE Probe] ruin_summary" in x]
event_initialized=[];event_blocked=[];event_invalid=[]
for ident in events:
    if any(("Initialized event "+ident) in x for x in lines):event_initialized.append(ident)
    if any(("Could not initialize event "+ident) in x for x in lines):event_blocked.append(ident)
    if any((ident+" is not a valid event identifier") in x for x in lines):event_invalid.append(ident)
not_found=[x for x in lines if re.search(r'Item ".*" not found|Failed to spawn an item|could not find.*character|character.*not found',x,re.I)]
severe=[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)]
report={
 "server_started":any("server started" in x.lower() for x in lines),
 "server_version":[x for x in lines if "Barotrauma Dedicated Server" in x][:10],
 "are_loaded":any("Loading content package Artifacts and Ruins Enhanced" in x for x in lines),
 "rounds_started":sum("Round started." in x for x in lines),
 "probe_loaded":any("[QYZ ARE Probe] loaded" in x for x in lines),
 "item_targets":items,"item_hits":item_hits,"items_created":sum(item_hits.values()),
 "character_targets":chars,"character_hits":char_hits,"characters_created":sum(char_hits.values()),
 "mission_lines":mission_lines,"mission_count_lines":mission_count_lines,
 "event_targets":events,"events_initialized":event_initialized,"events_condition_blocked":event_blocked,"events_invalid":event_invalid,
 "ruin_module_lines":ruin_lines,"ruin_summary_lines":ruin_summary,
 "natural_are_ruin_seen":bool(ruin_lines),
 "not_found":not_found[-120:],"severe":severe[-240:],
 "probe_lines":[x for x in lines if "[QYZ ARE Probe]" in x][-400:],
 "event_lines":[x for x in lines if re.search(r"Initialized event|Could not initialize event|not a valid event identifier",x,re.I)][-200:]
}
report["mission_registry_ok"]=bool(mission_lines) and bool(mission_count_lines)
report["event_registry_ok"]=(len(event_invalid)==0 and len(event_initialized)+len(event_blocked)==len(events))
# Natural ruin observation is recorded as a separate promotion gate; it does not turn a clean
# item/character/mission/event pass into a false technical failure if the sampled seeds contain no ruin.
report["content_pass"]=all([
 report["server_started"],report["are_loaded"],report["rounds_started"]==1+len(seeds),report["probe_loaded"],
 report["items_created"]==len(items),report["characters_created"]==len(chars),
 report["mission_registry_ok"],report["event_registry_ok"],not report["not_found"],not report["severe"]
])
(out.with_suffix(".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["content_pass"]:sys.exit(1)
