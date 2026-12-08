import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2])
out.parent.mkdir(parents=True,exist_ok=True)
log=out.with_suffix(".txt")

p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(220,80))
buf=[];lock=threading.Lock();stop=False

def reader():
    while not stop and p.isalive():
        try:
            s=p.read(8192)
            if s:
                with lock: buf.append(s)
        except Exception:
            break
t=threading.Thread(target=reader,daemon=True);t.start()

def text_now():
    with lock:return "".join(buf)
def send(cmd,delay=1):
    with lock:buf.append("\n>>> "+cmd+"\n")
    p.write(cmd+"\r\n");time.sleep(delay)
def wait(rx,sec,mark=0):
    pat=re.compile(rx,re.I|re.M);end=time.monotonic()+sec
    while time.monotonic()<end and p.isalive():
        if pat.search(text_now()[mark:]):return True
        time.sleep(.25)
    return bool(pat.search(text_now()[mark:]))

err=None;travel_started_at=None
try:
    if not wait(r"Server started",100):raise RuntimeError("server did not start")
    for cmd in ["sub Azimuth","seed QYZ-ASTRO-EMSTATE","gamemode campaign"]:
        send(cmd,1)
    if not wait(r"Do you want to start a new campaign",20):raise RuntimeError("campaign prompt missing")
    send("y",1)
    if not wait(r"Enter a save name",20):raise RuntimeError("save prompt missing")
    mark=len(text_now());send("qyz-astro-emstate",1)
    if not wait(r"Campaign started!",80,mark) or not wait(r"Round started\.?\s*$",80,mark):
        raise RuntimeError("initial campaign round missing")
    send("endgame",6);send("campaigndestination 0",2)
    mark=len(text_now());send("startgame",1)
    if not wait(r"Round started\.?\s*$",100,mark):raise RuntimeError("travel round missing")
    travel_started_at=time.monotonic()
    send("qyz_astro_emstate travel_t0",1)
    send("qyz_astro_progress 20",2)
    send("qyz_astro_emstate after_progress20",1)
    send("qyz_astro_scan after_progress20",1)

    checkpoints=[10,30,60,90,115,122,130]
    for target in checkpoints:
        while time.monotonic()-travel_started_at<target and p.isalive():
            time.sleep(.5)
        send(f"qyz_astro_emstate t{target}",1)
        send(f"qyz_astro_scan t{target}",1)
finally:
    try:
        if p.isalive():
            send("endgame",3);send("exit",1)
    except Exception as e:
        if err is None:err=repr(e)
    time.sleep(.5);stop=True
    try:
        if p.isalive():p.terminate(force=True)
    except Exception:pass
    t.join(timeout=3)

text=text_now();log.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
states=[x for x in lines if "[QYZ Astro EM]" in x]
hits=[x for x in lines if "[QYZ Astro Probe] target=" in x]
summaries=[x for x in lines if "[QYZ Astro Probe] summary" in x]
severe=[x for x in lines if re.search(
    r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|"
    r"failed to add the prefab|\[Lua.*ERROR|MoonSharp.*Exception|ScriptStackOverflowException",x,re.I)]
species=[]
for x in hits:
    m=re.search(r"species=([^ ]+)",x)
    if m and m.group(1) not in species:species.append(m.group(1))
rec={
    "schema":"qyz.world.astrobiology.eventmanager-runtime.v1",
    "probe_error":err,
    "event_or_spawn_command_used":any(re.search(r"^>>>\s+(event|spawn|spawncharacter|monster)\b",x,re.I) for x in lines),
    "states":states,
    "target_hits":hits,
    "summary_lines":summaries,
    "natural_species_seen":species,
    "natural_species_count":len(species),
    "severe":severe[-200:],
}
rec["clean"]=err is None and not rec["event_or_spawn_command_used"] and not rec["severe"] and bool(states)
rec["g3_observed"]=rec["clean"] and rec["natural_species_count"]>0
out.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({k:v for k,v in rec.items() if k not in {"states","target_hits","summary_lines","severe"}},ensure_ascii=True,indent=2))
if not rec["clean"]:raise SystemExit(2)
