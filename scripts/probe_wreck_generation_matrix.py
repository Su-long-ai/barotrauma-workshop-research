import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
out.parent.mkdir(parents=True,exist_ok=True)
seeds=["QYZ-A1","QYZ-A2","QYZ-A3","QYZ-A4","QYZ-A5","QYZ-A6","QYZ-A7","QYZ-A8"]
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(180,60))
buf=[];lock=threading.Lock();stop=False
def reader():
    while not stop and p.isalive():
        try:
            s=p.read(4096)
            if s:
                with lock:buf.append(s)
        except Exception:
            break
t=threading.Thread(target=reader,daemon=True);t.start()
def send(s,delay):
    with lock:buf.append("\n>>> "+s+"\n")
    p.write(s+"\r\n");time.sleep(delay)

time.sleep(12)
send("gamemode sandbox",2);send("sub Azimuth",2)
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
summaries=[x for x in lines if "[QYZ Wreck Probe] summary" in x]
targets=[x for x in lines if "[QYZ Wreck Probe] target=" in x]
labels=[x for x in lines if "[QYZ Wreck Probe] label " in x]
patch=[x for x in lines if "[QYZ New Wrecks CN] patched ItemLabel count=" in x]
rounds=sum("Round started." in x for x in lines)
report={
 "seeds":seeds,
 "rounds_started":rounds,
 "probe_summaries":summaries,
 "target_lines":targets,
 "target_label_lines":labels,
 "support_patch_lines":patch,
 "new_wrecks_target_seen":len(targets)>0,
 "target_label_seen":len(labels)>0,
 "positive_patch_seen":any(re.search(r"count=([1-9][0-9]*)",x) for x in patch),
 "severe":[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)][-200:]
}
report["pass_round_matrix"]=rounds>=len(seeds) and not report["severe"]
(out.with_suffix(".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
