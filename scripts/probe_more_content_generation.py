import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
seeds=[f"QYZ-MC{i}" for i in range(1,13)]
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
def send(s,d):
    with lock:buf.append("\n>>> "+s+"\n")
    try:p.write(s+"\r\n")
    except Exception as e:
        with lock:buf.append("\n[PTY write failed: "+repr(e)+"]\n")
        return False
    time.sleep(d)
    return p.isalive()

time.sleep(10)
send("sub Azimuth",1)
for i,seed in enumerate(seeds):
    if not p.isalive():break
    send("seed "+seed,0.5)
    # Give the cold first generation a little longer; subsequent seeds are already warmed.
    send("startgame",24 if i==0 else 14)
    send("endgame",3)
if p.isalive():send("exit",2)
time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
t.join(timeout=3)
with lock:text="".join(buf)
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
hits=[x for x in lines if "[QYZ MC Probe] target=" in x]
summaries=[x for x in lines if "[QYZ MC Probe] summary" in x]
cats={"Wreck":0,"BeaconStation":0,"OutpostModule":0,"EnemySubmarine":0,"Submarine":0,"Other":0}
for x in hits:
    m=re.search(r"category=([^ ]+)",x)
    if m:
        k=m.group(1);cats[k]=cats.get(k,0)+1
severe=[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)]
report={
 "seeds":seeds,
 "rounds_started":sum("Round started." in x for x in lines),
 "server_version":[x for x in lines if "Barotrauma Dedicated Server" in x][:10],
 "more_content_loaded":any("Loading content package More Content for Europa" in x for x in lines),
 "new_wrecks_loaded":any("Loading content package New Wrecks" in x for x in lines),
 "msw_loaded":any("Loading content package Movable and Sellable Wrecks" in x for x in lines),
 "probe_loaded":any("[QYZ MC Probe] loaded" in x for x in lines),
 "target_hits":hits,
 "summary_lines":summaries,
 "category_hit_counts":cats,
 "severe":severe[-240:],
 "tail":lines[-120:]
}
report["natural_more_content_seen"]=len(hits)>0
# G3 asks whether candidate-authored content actually instantiated in a real round.
# Do not conflate that with the broader 12-seed sampling/lifecycle target.
report["g3_content_pass"]=all([
 report["rounds_started"]>0,report["more_content_loaded"],report["new_wrecks_loaded"],
 not report["msw_loaded"],report["probe_loaded"],report["natural_more_content_seen"],not report["severe"]
])
report["sample_matrix_complete"]=report["rounds_started"]==len(seeds)
report["sample_matrix_status"]="COMPLETE" if report["sample_matrix_complete"] else "PARTIAL"
report["pass"]=report["g3_content_pass"]
(out.with_suffix(".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["g3_content_pass"]:sys.exit(1)
