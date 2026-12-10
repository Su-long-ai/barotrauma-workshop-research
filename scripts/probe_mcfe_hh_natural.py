import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
seeds=[f"QYZ-MC-HH{i}" for i in range(1,13)]
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(200,70))
buf=[];lock=threading.Lock();stop=False

def reader():
    while not stop and p.isalive():
        try:
            s=p.read(8192)
            if s:
                with lock: buf.append(s)
        except Exception: break
threading.Thread(target=reader,daemon=True).start()

def send(s,d):
    with lock: buf.append("\n>>> "+s+"\n")
    try: p.write(s+"\r\n")
    except Exception as e:
        with lock: buf.append("\n[PTY write failed: "+repr(e)+"]\n")
        return False
    time.sleep(d)
    return p.isalive()

time.sleep(10)
send("sub Azimuth",1)
for i,seed in enumerate(seeds):
    if not p.isalive(): break
    send("seed "+seed,0.5)
    send("startgame",28 if i==0 else 16)
    send("endgame",3)
if p.isalive(): send("exit",2)
time.sleep(1);stop=True
try:
    if p.isalive(): p.terminate(force=True)
except Exception: pass
text="".join(buf)
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
hits=[x for x in lines if "[QYZ MC Probe] target=" in x]
summaries=[x for x in lines if "[QYZ MC Probe] summary" in x]
cats={}
for x in hits:
    m=re.search(r"category=([^ ]+)",x)
    if m: cats[m.group(1)]=cats.get(m.group(1),0)+1
severe=[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)]
loaded=lambda s:any(s.lower() in x.lower() for x in lines)
report={
 "schema":"qyz.mcfe.hh-natural.v1",
 "seeds":seeds,
 "rounds_started":sum("Round started." in x for x in lines),
 "server_version":[x for x in lines if "Barotrauma Dedicated Server" in x][:10],
 "mcfe_loaded":loaded("Loading content package More Content for Europa"),
 "new_wrecks_loaded":loaded("Loading content package New Wrecks"),
 "tsm_loaded":loaded("Loading content package T.S.M"),
 "adv_beacon_loaded":loaded("Loading content package ADV Beacon"),
 "beacons_extended_loaded":loaded("Loading content package Beacons Extended"),
 "probe_loaded":loaded("[QYZ MC Probe] loaded"),
 "target_hits":hits,
 "summary_lines":summaries,
 "category_hit_counts":cats,
 "severe":severe[-240:],
 "tail":lines[-160:]
}
report["natural_mcfe_seen"]=len(hits)>0
report["replacement_roots_absent"]=not any([report["new_wrecks_loaded"],report["tsm_loaded"],report["adv_beacon_loaded"],report["beacons_extended_loaded"]])
report["pass"]=all([
 report["rounds_started"]==len(seeds),
 report["mcfe_loaded"],
 report["probe_loaded"],
 report["natural_mcfe_seen"],
 report["replacement_roots_absent"],
 not report["severe"]
])
out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k not in {"tail","target_hits","summary_lines"}},ensure_ascii=True,indent=2))
if not report["pass"]: sys.exit(1)
