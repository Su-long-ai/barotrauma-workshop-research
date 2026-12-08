import pathlib,time,json,re,sys,threading
from winpty import PtyProcess
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.parent.mkdir(parents=True,exist_ok=True)
seeds=[f"QYZ-ADV-CN-V14-{i}" for i in range(1,13)]
p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(200,70))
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
time.sleep(12);send("sub Azimuth",2)
for seed in seeds:
    if not p.isalive():break
    send("seed "+seed,1);send("startgame",38);send("endgame",6)
if p.isalive():send("exit",2)
time.sleep(1);stop=True
try:
    if p.isalive():p.terminate(force=True)
except Exception:pass
t.join(timeout=3)
with lock:text="".join(buf)
out.write_text(text,encoding="utf-8",errors="replace")
lines=text.splitlines()
counts=[];cumulative=[];unresolved=[]
for x in lines:
    if "[QYZ ADV CN] patched ItemLabel count=" in x:
        m=re.search(r"patched ItemLabel count=(\d+)",x)
        if m:counts.append(int(m.group(1)))
        m=re.search(r"cumulative=(\d+)",x)
        if m:cumulative.append(int(m.group(1)))
    if "[QYZ ADV CN] unresolved ItemLabel count=" in x:
        m=re.search(r"unresolved ItemLabel count=(\d+)",x)
        if m:unresolved.append(int(m.group(1)))
severe=[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)]
report={
 "seeds":seeds,"rounds_started":sum("Round started." in x for x in lines),
 "adv_loaded":any("Loading content package ADV Beacon Stations" in x for x in lines),
 "support_loaded":any(re.search(r"\\[QYZ ADV CN\\] runtime support loaded v\\d+(?:\\.\\d+)*",x) for x in lines),
 "new_wrecks_loaded":any("Loading content package New Wrecks" in x for x in lines),
 "patch_counts":counts,"cumulative_patch_counts":cumulative,"max_cumulative":max(cumulative) if cumulative else 0,
 "unresolved_counts":unresolved,"max_unresolved":max(unresolved) if unresolved else None,
 "samples":[x for x in lines if "[QYZ ADV CN] unresolved samples=" in x][-40:],
 "hex":[x for x in lines if "[QYZ ADV CN] unresolved hex=" in x][-40:],
 "severe":severe
}
report["pass"]=all([report["rounds_started"]==len(seeds),report["adv_loaded"],report["support_loaded"],report["new_wrecks_loaded"],report["max_cumulative"]>0,len(unresolved)==report["rounds_started"],all(n==0 for n in unresolved),not severe])
out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(1)
