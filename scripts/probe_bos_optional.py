import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);targets_path=pathlib.Path(sys.argv[3])
meta=json.loads(targets_path.read_text(encoding="utf-8"))
targets=set(meta["unique_bos_names"])
overlap=set(meta["overlap_names"])
seeds=[f"QYZ-BOS{i}" for i in range(1,9)]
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
for seed in seeds:
    if not p.isalive():break
    send("seed "+seed,1)
    send("startgame",25)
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
target_lines=[x for x in lines if "[QYZ BOS Probe] unique=" in x]
overlap_lines=[x for x in lines if "[QYZ BOS Probe] overlap=" in x]
summary_lines=[x for x in lines if "[QYZ BOS Probe] summary" in x]
dep=[x for x in lines if re.search(r"depend|requires|required mod|missing.*mod",x,re.I)]
severe=[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)]
report={
 "seeds":seeds,
 "rounds_started":sum("Round started." in x for x in lines),
 "server_version":[x for x in lines if "Barotrauma Dedicated Server" in x][:10],
 "new_wrecks_loaded":any("Loading content package New Wrecks" in x for x in lines),
 "bos_loaded":any("Loading content package [BOS]Wrecks" in x or "Loading content package [BOS] Wrecks" in x for x in lines),
 "msw_loaded":any("Loading content package Movable and Sellable Wrecks" in x for x in lines),
 "luacs_loaded":any("LuaCsForBarotrauma loaded" in x for x in lines),
 "nw_support_loaded":any("[QYZ New Wrecks CN] runtime support loaded" in x for x in lines),
 "probe_loaded":any("[QYZ BOS Probe] loaded" in x for x in lines),
 "unique_target_lines":target_lines,
 "overlap_target_lines":overlap_lines,
 "summary_lines":summary_lines,
 "dependency_errors":dep[-120:],
 "severe":severe[-200:]
}
report["natural_unique_bos_seen"]=bool(target_lines)
report["pass"]=all([
 report["rounds_started"]==len(seeds),report["new_wrecks_loaded"],report["bos_loaded"],
 not report["msw_loaded"],report["luacs_loaded"],report["nw_support_loaded"],report["probe_loaded"],
 report["natural_unique_bos_seen"],not report["dependency_errors"],not report["severe"]
])
(out.with_suffix(".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(1)
