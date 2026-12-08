import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
out.parent.mkdir(parents=True,exist_ok=True)
seeds=["QYZ-BE1","QYZ-BE2","QYZ-BE3","QYZ-BE4","QYZ-BE5","QYZ-BE6","QYZ-BE7","QYZ-BE8"]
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
for seed in seeds:
    if not p.isalive():break
    send("seed "+seed,1)
    send("startgame",24)
    send("endgame",7)
if p.isalive():send("exit",3)
time.sleep(2);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
t.join(timeout=3)
with lock:text="".join(buf)
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
targets=[x for x in lines if "[QYZ BE Probe] target=" in x]
summaries=[x for x in lines if "[QYZ BE Probe] summary" in x]
report={
 "seeds":seeds,
 "rounds_started":sum("Round started." in x for x in lines),
 "server_version":[x for x in lines if "Barotrauma Dedicated Server" in x][:10],
 "adv_loaded":any("Loading content package ADV Beacon Stations" in x for x in lines),
 "be_loaded":any("Loading content package Beacons Extended" in x for x in lines),
 "new_wrecks_loaded":any("Loading content package New Wrecks" in x for x in lines),
 "msw_loaded":any("Loading content package Movable and Sellable Wrecks" in x for x in lines),
 "probe_loaded":any("[QYZ BE Probe] loaded" in x for x in lines),
 "target_lines":targets,
 "summary_lines":summaries,
 "dependency_errors":[x for x in lines if re.search(r"depend|requires|required mod|missing.*mod",x,re.I)][-120:],
 "severe":[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)][-200:]
}
report["natural_be_seen"]=bool(targets)
report["pass"]=all([
 report["rounds_started"]==len(seeds),report["adv_loaded"],report["be_loaded"],
 report["new_wrecks_loaded"],not report["msw_loaded"],report["probe_loaded"],
 report["natural_be_seen"],not report["dependency_errors"],not report["severe"]
])
(out.with_suffix(".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(1)
