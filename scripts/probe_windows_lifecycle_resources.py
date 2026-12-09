#!/usr/bin/env python3
import json,pathlib,re,sys,threading,time
import psutil
from winpty import PtyProcess

root=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])
cycles=int(sys.argv[3]) if len(sys.argv)>3 else 8
sub=sys.argv[4] if len(sys.argv)>4 else "[LRSS] D-15歼星舰"
save_name=sys.argv[5] if len(sys.argv)>5 else "qyz-perf-b0-g7"
scope=sys.argv[6] if len(sys.argv)>6 else "CURRENT_B0_SERVER_G7_RESOURCE_EVIDENCE_NOT_CLIENT_OR_FPS"
out.parent.mkdir(parents=True,exist_ok=True)

p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(220,90))
proc=psutil.Process(p.pid)
buf=[];lock=threading.Lock();stop=False
def reader():
    while not stop and p.isalive():
        try:
            s=p.read(8192)
            if s:
                with lock:buf.append(s)
        except Exception:break
threading.Thread(target=reader,daemon=True).start()
def snap():
    with lock:return "".join(buf)
def clean(s):
    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",s)
def wait_for(rx,timeout=60,start=0):
    end=time.time()+timeout;r=re.compile(rx,re.I)
    while time.time()<end and p.isalive():
        if r.search(clean(snap()[start:])):return True
        time.sleep(.2)
    return bool(r.search(clean(snap()[start:])))
def send(cmd,delay=.8):
    with lock:buf.append("\n>>> "+cmd+"\n")
    p.write(cmd+"\r\n");time.sleep(delay)
def metrics():
    try:
        m=proc.memory_info()
        return {"rss":m.rss,"vms":m.vms,"cpu_time":sum(proc.cpu_times()[:2]),
                "threads":proc.num_threads(),"handles":proc.num_handles()}
    except Exception as e:return {"error":repr(e)}
def slope(vals):
    if len(vals)<2:return None
    xs=list(range(len(vals))); xm=sum(xs)/len(xs); ym=sum(vals)/len(vals)
    den=sum((x-xm)**2 for x in xs)
    return sum((x-xm)*(y-ym) for x,y in zip(xs,vals))/den if den else 0.0

server_started=wait_for(r"Server started",180)
records=[]; setup_error=None
try:
    if not server_started: raise RuntimeError("server did not start")
    send(f'sub "{sub}"',1.2)
    send("gamemode campaign",.8)
    if not wait_for(r"Do you want to start a new campaign",12): raise RuntimeError("campaign prompt missing")
    send("y",.5)
    if not wait_for(r"Enter a save name",12): raise RuntimeError("save-name prompt missing")
    base=len(snap());send(save_name,1.0)
    ok=wait_for(r"Round started\.",150,base)
    if not ok: raise RuntimeError("cycle 1 did not start")
    records.append({"cycle":1,"round_started":True,"metrics_after_start":metrics()})

    for c in range(1,cycles+1):
        before_end=len(snap());send("endgame",4.0)
        ended=wait_for(r"Ending the round|Round ended\.|Campaign saved|Saving the game to",45,before_end)
        records[c-1]["end_signal"]=ended
        records[c-1]["metrics_after_end_immediate"]=metrics()
        time.sleep(8)
        records[c-1]["metrics_after_end_cooldown"]=metrics()
        if c==cycles:break
        before_start=len(snap());send("start",1.0)
        ok=wait_for(r"Round started\.",150,before_start)
        records.append({"cycle":c+1,"round_started":ok,"metrics_after_start":metrics()})
        if not ok:break
finally:
    if p.isalive():
        try:send("exit",1.0)
        except Exception:pass
    time.sleep(1);stop=True
    try:
        if p.isalive():p.terminate(force=True)
    except Exception:pass

text=snap();out.with_suffix(".txt").write_text(text,encoding="utf-8",errors="replace")
lines=clean(text).splitlines()
hard=[x for x in lines if re.search(
    r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|"
    r"duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception",
    x,re.I)]
round_count=sum(1 for x in lines if re.search(r"Round started\.",x,re.I))
starts=[r.get("metrics_after_start",{}) for r in records]
rss=[m.get("rss") for m in starts if isinstance(m.get("rss"),int)]
threads=[m.get("threads") for m in starts if isinstance(m.get("threads"),int)]
handles=[m.get("handles") for m in starts if isinstance(m.get("handles"),int)]
cool=[r.get("metrics_after_end_cooldown",{}) for r in records]
cool_rss=[m.get("rss") for m in cool if isinstance(m.get("rss"),int)]

rss_slope=slope(rss)
cool_slope=slope(cool_rss)
last3=(sum(rss[-3:])/len(rss[-3:])) if rss else None
first3=(sum(rss[:3])/len(rss[:3])) if rss else None
strict_rss=bool(len(rss)>1 and all(b>a for a,b in zip(rss,rss[1:])))
strict_threads=bool(len(threads)>1 and all(b>a for a,b in zip(threads,threads[1:])))
resource_signal="NO_MONOTONIC_RESIDUE_SIGNAL"
if strict_rss and rss_slope is not None and rss_slope>16*1024*1024:
    resource_signal="RSS_MONOTONIC_GROWTH_REVIEW"
elif len(rss)>=6 and first3 is not None and last3 is not None and last3-first3>192*1024*1024:
    resource_signal="RSS_HIGHER_LATE_WINDOW_REVIEW"

report={
 "schema":"qyz.performance.windows-lifecycle-resources.v1",
 "scope":scope,
 "composition_sha256":__import__("os").environ.get("B1_FINAL_HASH"),
 "server_started":server_started,
 "requested_cycles":cycles,
 "requested_submarine":sub,
 "records":records,
 "observed_round_started_lines":round_count,
 "hard_errors":hard[-300:],
 "resource_trend":{
   "rss_start_bytes":rss,
   "rss_growth_first_to_last":rss[-1]-rss[0] if len(rss)>=2 else None,
   "rss_slope_bytes_per_cycle":rss_slope,
   "rss_first3_mean":first3,
   "rss_last3_mean":last3,
   "cooldown_rss_bytes":cool_rss,
   "cooldown_rss_slope_bytes_per_cycle":cool_slope,
   "threads_at_start":threads,
   "handles_at_start":handles,
   "strictly_increasing_rss":strict_rss,
   "strictly_increasing_threads":strict_threads,
   "signal":resource_signal
 }
}
report["lifecycle_pass"]=bool(
 server_started and len(records)==cycles and
 all(r.get("round_started") and r.get("end_signal") for r in records) and
 round_count>=cycles and not hard)
report["pass"]=report["lifecycle_pass"]
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
if not report["pass"]:sys.exit(2)
