import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2])
seeds=[f"QYZ-ASTRO-{i:02d}" for i in range(1,13)]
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
send("sub Azimuth",1)
send("difficulty 50",1)
for i,seed in enumerate(seeds):
    if not p.isalive(): break
    send("seed "+seed,0.5)
    send("startgame",38 if i==0 else 30)
    send("endgame",3)
if p.isalive(): send("exit",2)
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
report={
    "schema":"qyz.world.astrobiology.natural_g3.v1",
    "seeds":seeds,
    "rounds_started":sum(bool(re.search(r"\bRound started\.?\s*$",x,re.I)) for x in lines),
    "server_version":[x for x in lines if "Barotrauma Dedicated Server" in x][:10],
    "astrobiology_loaded":any("Loading content package Astrobiology" in x for x in lines),
    "barotraumatic_loaded":any("Loading content package Barotraumatic" in x and "汉化" not in x for x in lines),
    "luacs_loaded":any("LuaCs" in x and ("Loading content package" in x or "LuaCsForBarotrauma" in x) for x in lines),
    "probe_loaded":bool(loaded),
    "target_hits":hits,
    "summary_lines":summaries,
    "natural_species_seen":seen_species,
    "natural_species_count":len(seen_species),
    "severe":severe[-240:],
    "tail":lines[-180:]
}
report["g3_content_pass"]=all([
    report["rounds_started"]>0,
    report["astrobiology_loaded"],
    report["barotraumatic_loaded"],
    report["probe_loaded"],
    report["natural_species_count"]>0,
    not report["severe"],
])
report["sample_matrix_complete"]=report["rounds_started"]==len(seeds)
report["sample_matrix_status"]="COMPLETE" if report["sample_matrix_complete"] else "PARTIAL"
report["pass"]=report["g3_content_pass"]
out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="tail"},ensure_ascii=True,indent=2))
if not report["g3_content_pass"]: sys.exit(1)
