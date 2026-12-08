import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2])
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(200,70))
buf=[];lock=threading.Lock();stop=False

def reader():
    while not stop and p.isalive():
        try:
            s=p.read(4096)
            if s:
                with lock: buf.append(s)
        except Exception:
            break

t=threading.Thread(target=reader,daemon=True);t.start()

def send(s,d):
    with lock: buf.append("\n>>> "+s+"\n")
    try:
        p.write(s+"\r\n")
    except Exception as e:
        with lock: buf.append("\n[PTY write failed: "+repr(e)+"]\n")
        return False
    time.sleep(d)
    return p.isalive()

time.sleep(10)
# Natural-generation acceptance is campaign-only because the current
# Astrobiology master EventSet declares campaign=true. We create a real fresh
# campaign, leave the generated source-outpost round, select a real adjacent
# route with the stock console map command, then start a travel round.
for cmd,delay in [
    ("gameversion",2),
    ("sub Azimuth",2),
    ("gamemode campaign",2),
    ("y",2),
    ("qyz-astro-natural",35),
    ("campaigninfo",3),
    ("endgame",7),
    ("campaigndestination 0",3),
    ("campaigninfo",3),
    ("startgame",20),
]:
    if p.isalive(): send(cmd,delay)

# Do not trigger an event or spawn a creature. Move only to 20% of the real
# route so the authored mindistancetraveled=0.15 condition can become true
# without reaching the end exit and auto-ending the round. Keep the travel
# round alive for >120 real seconds, then inspect EventManager read-only.
if p.isalive():
    send("qyz_astro_progress20",2)
    send("eventmanager",3)
    time.sleep(65)
    send("eventmanager",3)
    time.sleep(65)
    send("eventmanager",3)
    send("campaigninfo",3)
    send("endgame",6)
    send("exit",2)

time.sleep(1);stop=True
try:
    if p.isalive(): p.terminate(force=True)
except Exception:
    pass
t.join(timeout=3)

with lock: text="".join(buf)
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
hits=[x for x in lines if "[QYZ Astro Probe] target=" in x]
summaries=[x for x in lines if "[QYZ Astro Probe] summary" in x]
loaded=[x for x in lines if "[QYZ Astro Probe] loaded" in x]
severe=[x for x in lines if re.search(
    r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|"
    r"failed to add the prefab|\[Lua.*ERROR|MoonSharp.*Exception|ScriptStackOverflowException",
    x,re.I)]
seen_species=[]
for x in hits:
    m=re.search(r"species=([^ ]+)",x)
    if m and m.group(1) not in seen_species: seen_species.append(m.group(1))
commands=[x for x in lines if x.startswith(">>> ")]
report={
    "schema":"qyz.world.astrobiology.natural_g3.v2",
    "campaign_started":any("Campaign started!" in x for x in lines),
    "rounds_started":sum(bool(re.search(r"\bRound started\.?\s*$",x,re.I)) for x in lines),
    "route_selected":any(" selected." in x for x in lines),
    "travel_acceleration_only":any(x.strip()==">>> qyz_astro_progress20" for x in lines)
        and any("[QYZ Astro Probe] progress20 ok" in x for x in lines),
    "event_or_spawn_command_used":any(re.search(r"^>>>\s+(event|spawn|spawncharacter|monster)\b",x,re.I) for x in lines),
    "eventmanager_receipts":[x for x in lines if "eventmanager" in x.lower() or "EventManager" in x],
    "server_version":[x for x in lines if "Barotrauma Dedicated Server" in x][:10],
    "astrobiology_loaded":any("Loading content package Astrobiology" in x for x in lines),
    "barotraumatic_loaded":any("Loading content package Barotraumatic" in x and "汉化" not in x for x in lines),
    "luacs_loaded":any("LuaCs" in x and ("Loading content package" in x or "LuaCsForBarotrauma" in x) for x in lines),
    "probe_loaded":bool(loaded),
    "target_hits":hits,
    "summary_lines":summaries,
    "natural_species_seen":seen_species,
    "natural_species_count":len(seen_species),
    "commands":commands,
    "severe":severe[-240:],
    "tail":lines[-260:]
}
report["g3_content_pass"]=all([
    report["campaign_started"],
    report["rounds_started"]>=2,
    report["route_selected"],
    report["travel_acceleration_only"],
    not report["event_or_spawn_command_used"],
    report["astrobiology_loaded"],
    report["barotraumatic_loaded"],
    report["probe_loaded"],
    report["natural_species_count"]>0,
    not report["severe"],
])
report["pass"]=report["g3_content_pass"]
out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="tail"},ensure_ascii=True,indent=2))
if not report["g3_content_pass"]: sys.exit(1)
