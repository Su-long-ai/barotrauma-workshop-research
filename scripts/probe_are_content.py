import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);meta_path=pathlib.Path(sys.argv[3])
meta=json.loads(meta_path.read_text(encoding="utf-8"))
items=[x["identifier"] for x in meta["item_targets"]]
chars=[x["speciesname"] for x in meta["character_targets"]]
events=[x["identifier"] for x in meta["event_prefabs"][:8]]
seeds=[f"QYZ-ARE{i}" for i in range(1,11)]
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

def send(s,d=1.0):
    with lock:buf.append("\n>>> "+s+"\n")
    try:p.write(s+"\r\n")
    except Exception as e:
        with lock:buf.append("\n[PTY write failed: "+repr(e)+"]\n")
        return False
    time.sleep(d)
    return p.isalive()

time.sleep(10)
send("sub Azimuth",1)
send("enablecheats",1)

# First round: instantiate representative ARE items/characters and initialize its events.
send("seed QYZ-ARE-CONTENT",0.5)
send("startgame",25)
for ident in items:
    if not p.isalive():break
    send("spawnitem "+ident+" random",0.45)
for species in chars:
    if p.isalive():send("spawn "+species,1)
for ident in events:
    if p.isalive():send("triggerevent "+ident,1.5)
time.sleep(2)
if p.isalive():send("endgame",4)

# Ten shorter deterministic rounds inspect the actual Level.Loaded.Ruins collection.
for seed in seeds:
    if not p.isalive():break
    send("seed "+seed,0.5)
    send("startgame",14)
    send("endgame",3)

if p.isalive():send("exit",3)
time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
t.join(timeout=3)
with lock:text="".join(buf)
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
ansi=re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
plain=[ansi.sub("",x).lower() for x in lines]

item_hits={i:any("[qyz are probe] item="+i.lower() in x for x in plain) for i in items}
char_hits={i.lower():any("[qyz are probe] character="+i.lower() in x for x in plain) for i in chars}
mission_lines=[x for x in lines if "[QYZ ARE Probe] mission=" in x]
mission_count_lines=[x for x in lines if "[QYZ ARE Probe] mission_count=" in x]
ruin_lines=[x for x in lines if "[QYZ ARE Probe] ruin_module=" in x]
ruin_summary=[x for x in lines if "[QYZ ARE Probe] ruin_summary" in x]
ruin_param_lines=[x for x in lines if "[QYZ ARE Probe] ruin_param=" in x]
event_initialized=[];event_blocked=[];event_invalid=[]
for ident in events:
    if any(("Initialized event "+ident) in x for x in lines):event_initialized.append(ident)
    if any(("Could not initialize event "+ident) in x for x in lines):event_blocked.append(ident)
    if any((ident+" is not a valid event identifier") in x for x in lines):event_invalid.append(ident)

# Ignore unrelated ecosystem warnings (e.g. Barotraumatic's Watcherwanderer); only target-specific
# spawn failures are allowed to fail the ARE content probe.
missing_candidates=[x for x in lines if re.search(r'Item ".*" not found|Failed to spawn an item|Failed to create character|could not find.*character|character.*not found',x,re.I)]
target_terms=[x.lower() for x in items+chars+events]
not_found=[x for x in missing_candidates if any(t in x.lower() for t in target_terms)]
unrelated_spawn_warnings=[x for x in missing_candidates if x not in not_found]
severe=[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)]

report={
 "server_started":any("server started" in x.lower() for x in lines),
 "server_version":[x for x in lines if "Barotrauma Dedicated Server" in x][:10],
 "are_loaded":any("Loading content package Artifacts and Ruins Enhanced" in x for x in lines),
 "rounds_started":sum("Round started." in x for x in lines),
 "expected_rounds":1+len(seeds),
 "probe_loaded":any("[QYZ ARE Probe] loaded" in x for x in lines),
 "item_targets":items,"item_hits":item_hits,"items_created":sum(item_hits.values()),
 "character_targets":chars,"character_hits":char_hits,"characters_created":sum(char_hits.values()),
 "mission_lines":mission_lines,"mission_count_lines":mission_count_lines,
 "event_targets":events,"events_initialized":event_initialized,"events_condition_blocked":event_blocked,"events_invalid":event_invalid,
 "ruin_module_lines":ruin_lines,"ruin_summary_lines":ruin_summary,"ruin_param_lines":ruin_param_lines,
 "natural_are_ruin_seen":any(re.search(r"ruin_summary count=[1-9]",x) for x in ruin_summary),
 "not_found":not_found[-120:],"unrelated_spawn_warnings":unrelated_spawn_warnings[-60:],"severe":severe[-240:],
 "probe_lines":[x for x in lines if "[QYZ ARE Probe]" in x][-500:],
 "event_lines":[x for x in lines if re.search(r"Initialized event|Could not initialize event|not a valid event identifier",x,re.I)][-200:]
}
report["mission_registry_ok"]=bool(mission_lines) and bool(mission_count_lines)
report["event_registry_ok"]=(len(event_invalid)==0 and len(event_initialized)+len(event_blocked)==len(events))
report["content_pass"]=all([
 report["server_started"],report["are_loaded"],report["rounds_started"]==report["expected_rounds"],report["probe_loaded"],
 report["items_created"]==len(items),report["characters_created"]==len(chars),
 report["mission_registry_ok"],report["event_registry_ok"],not report["not_found"],not report["severe"]
])
report["ruin_generation_pass"]=report["natural_are_ruin_seen"] and not report["severe"]
(out.with_suffix(".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["content_pass"]:sys.exit(1)
