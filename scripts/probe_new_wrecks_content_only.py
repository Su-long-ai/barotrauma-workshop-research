import pathlib,time,json,re,sys,threading
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
out.parent.mkdir(parents=True,exist_ok=True)
seeds=["QYZ-A7","QYZ-NW1","QYZ-NW2","QYZ-NW3"]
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
report={
 "seeds":seeds,
 "rounds_started":sum("Round started." in x for x in lines),
 "server_version":[x for x in lines if "Barotrauma Dedicated Server" in x][:10],
 "new_wrecks_loaded":any("Loading content package New Wrecks" in x for x in lines),
 "msw_loaded":any("Loading content package Movable and Sellable Wrecks" in x for x in lines),
 "luacs_loaded":any("LuaCsForBarotrauma loaded" in x for x in lines),
 "support_loaded":any("[QYZ New Wrecks CN] runtime support loaded" in x for x in lines),
 "target_lines":[x for x in lines if "[QYZ Wreck Probe] target=" in x],
 "label_lines":[x for x in lines if "[QYZ Wreck Probe] label " in x],
 "patch_lines":[x for x in lines if "[QYZ New Wrecks CN] patched ItemLabel count=" in x],
 "dependency_errors":[x for x in lines if re.search(r"depend|requires|required mod|missing.*mod",x,re.I)][-120:],
 "severe":[x for x in lines if re.search(r"unhandled exception|fatal|error in content package|failed to load|duplicate identifier|failed to add the prefab|\[Lua.*ERROR",x,re.I)][-200:]
}
report["positive_patch_seen"]=any(re.search(r"count=([1-9][0-9]*)",x) for x in report["patch_lines"])
report["pass"]=all([
  report["rounds_started"]==len(seeds),
  report["new_wrecks_loaded"],
  not report["msw_loaded"],
  report["luacs_loaded"],
  report["support_loaded"],
  not report["dependency_errors"],
  not report["severe"]
])
(out.with_suffix(".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(1)
