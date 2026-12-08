#!/usr/bin/env python3
"""Long-residency current-B0 server soak with a real upstream headless network client.

A test-only server harness may bind the connected network client to an existing live
character so vanilla's empty-crew 120s EndGame rule does not invalidate the soak.
The harness never changes production B0 and this result is not a graphical/client FPS gate.
"""
from __future__ import annotations
import argparse,json,os,pathlib,re,subprocess,time,statistics,signal
import pexpect,psutil

ap=argparse.ArgumentParser()
ap.add_argument("--server",required=True)
ap.add_argument("--headless",required=True)
ap.add_argument("--out",required=True)
ap.add_argument("--seconds",type=int,default=600)
ap.add_argument("--interval",type=float,default=1.0)
ap.add_argument("--seed",default="qyz-b0-headless-long-residency")
args=ap.parse_args()

sv=pathlib.Path(args.server); hd=pathlib.Path(args.headless); out=pathlib.Path(args.out)
out.mkdir(parents=True,exist_ok=True)
slog=out/"server.txt"; clog=out/"headless.txt"
sf=slog.open("w",encoding="utf-8",errors="replace")
server=pexpect.spawn(str(sv/"DedicatedServer"),cwd=str(sv),env={**os.environ,"TERM":"xterm"},encoding="utf-8",codec_errors="replace",timeout=5)
server.logfile_read=sf
proc=psutil.Process(server.pid)
client=None;cf=None
state={"server_started":False,"round_started":False,"headless_initialized":False,"witness_bound":False,"responsive_barriers":[],"probe_error":None}
samples=[]
HARD=re.compile(r"Unhandled Exception|Fatal Error|Compilation failed|error CS\d+|failed to load content|duplicate identifier",re.I)

def text():
    sf.flush()
    return slog.read_text(encoding="utf-8",errors="replace") if slog.exists() else ""

def pump(sec):
    end=time.monotonic()+sec
    while time.monotonic()<end and server.isalive():
        try:
            i=server.expect([r"\x1b\[6n",pexpect.EOF,pexpect.TIMEOUT],timeout=min(1,max(.05,end-time.monotonic())))
            if i==0: server.send("\x1b[1;1R")
            elif i==1: break
        except Exception: pass

def wait(rx,timeout,start=0):
    end=time.monotonic()+timeout;p=re.compile(rx,re.I)
    while time.monotonic()<end and server.isalive():
        pump(.4)
        if p.search(text()[start:]):return True
    return bool(p.search(text()[start:]))

def send(cmd,settle=.5):
    server.sendline(cmd);pump(settle)

def metric(t):
    try:
        mi=proc.memory_info();ct=proc.cpu_times()
        return {"t":t,"rss":mi.rss,"vms":mi.vms,"threads":proc.num_threads(),"cpu_time":ct.user+ct.system}
    except Exception as e:return {"t":t,"metric_error":repr(e)}

try:
    state["server_started"]=wait(r"Server started",90)
    if not state["server_started"]:raise RuntimeError("server did not start")
    for cmd in ("enablecheats","gamemode sandbox","sub Dugong",f"seed {args.seed}"):
        send(cmd,.5)
    mark=len(text());send("start",1)
    state["round_started"]=wait(r"Round started\.",180,mark)
    if not state["round_started"]:raise RuntimeError("round did not start")

    cf=clog.open("w",encoding="utf-8",errors="replace")
    client=subprocess.Popen(["dotnet",str(hd),"127.0.0.1","27015",str(args.seconds+180)],
                            cwd=str(hd.parent),stdout=cf,stderr=subprocess.STDOUT,text=True)
    deadline=time.monotonic()+60
    while time.monotonic()<deadline:
        cf.flush()
        ctext=clog.read_text(encoding="utf-8",errors="replace") if clog.exists() else ""
        if "initialization complete" in ctext.lower():
            state["headless_initialized"]=True;break
        if client.poll() is not None:break
        time.sleep(.5)
    if not state["headless_initialized"]:raise RuntimeError("headless client did not initialize")

    send("qyzg6bindwitness",1)
    mark=len(text());send("qyzg6status",1)
    tail=text()[mark:]
    state["witness_bound"]=bool(re.search(r"connected=(\d+).*alive=(\d+)",tail,re.I) and
                                int(re.search(r"connected=(\d+).*alive=(\d+)",tail,re.I).group(1))>=1 and
                                int(re.search(r"connected=(\d+).*alive=(\d+)",tail,re.I).group(2))>=1)
    if not state["witness_bound"]:raise RuntimeError("could not bind live witness")

    start=time.monotonic();next_barrier=30
    while time.monotonic()-start<args.seconds:
        elapsed=time.monotonic()-start
        samples.append(metric(elapsed))
        if elapsed>=next_barrier:
            mark=len(text());send("gameversion",.8)
            ok=wait(r"1\.15\.34\.1",5,mark)
            state["responsive_barriers"].append({"t":round(elapsed,1),"ok":ok})
            if not ok:raise RuntimeError(f"responsiveness barrier failed at {elapsed:.1f}s")
            next_barrier+=30
        if re.search(r"Round ended\.|Server crash|Fatal Error|Unhandled Exception",text()[max(0,len(text())-20000):],re.I):
            raise RuntimeError("round ended/crashed before requested residency")
        time.sleep(max(.05,args.interval))

    mark=len(text());send("qyzg6status",1)
    final_tail=text()[mark:]
    state["final_witness_alive"]=bool(re.search(r"connected=(\d+).*alive=(\d+)",final_tail,re.I) and
                                      int(re.search(r"connected=(\d+).*alive=(\d+)",final_tail,re.I).group(1))>=1 and
                                      int(re.search(r"connected=(\d+).*alive=(\d+)",final_tail,re.I).group(2))>=1)
    send("endgame",3)
except Exception as e:
    state["probe_error"]=repr(e)
finally:
    if client and client.poll() is None:
        client.terminate()
        try:client.wait(8)
        except Exception:
            try:client.kill()
            except:pass
    if cf:
        try:cf.close()
        except:pass
    try:send("exit",.5)
    except:pass
    try:
        if server.isalive():server.close(force=True)
    except:pass
    sf.close()

body=slog.read_text(encoding="utf-8",errors="replace") if slog.exists() else ""
hard=[l for l in body.splitlines() if HARD.search(l)]
rss=[x["rss"] for x in samples if isinstance(x.get("rss"),int)]
thr=[x["threads"] for x in samples if isinstance(x.get("threads"),int)]
cpu=[]
for a,b in zip(samples,samples[1:]):
    if isinstance(a.get("cpu_time"),(int,float)) and isinstance(b.get("cpu_time"),(int,float)):
        dt=max(.001,b["t"]-a["t"]);cpu.append(100*(b["cpu_time"]-a["cpu_time"])/dt)
def slope(vals):
    if len(vals)<2:return None
    xs=range(len(vals));xm=(len(vals)-1)/2;ym=sum(vals)/len(vals)
    den=sum((x-xm)**2 for x in xs)
    return sum((x-xm)*(y-ym) for x,y in zip(xs,vals))/den if den else 0
n=len(rss);q=max(1,n//4) if n else 0
summary={
 "samples":len(samples),"rss_mean":statistics.mean(rss) if rss else None,"rss_peak":max(rss) if rss else None,
 "rss_first_quartile_mean":statistics.mean(rss[:q]) if rss else None,
 "rss_last_quartile_mean":statistics.mean(rss[-q:]) if rss else None,
 "rss_quartile_delta":(statistics.mean(rss[-q:])-statistics.mean(rss[:q])) if rss else None,
 "rss_slope_bytes_per_sample":slope(rss),
 "threads_first_quartile_mean":statistics.mean(thr[:q]) if thr else None,
 "threads_last_quartile_mean":statistics.mean(thr[-q:]) if thr else None,
 "threads_peak":max(thr) if thr else None,
 "threads_strictly_nondecreasing":all(b>=a for a,b in zip(thr,thr[1:])) if len(thr)>1 else False,
 "cpu_mean":statistics.mean(cpu) if cpu else None,
 "cpu_p95":sorted(cpu)[int(.95*(len(cpu)-1))] if cpu else None
}
valid=bool(state["server_started"] and state["round_started"] and state["headless_initialized"] and state["witness_bound"] and
           state.get("final_witness_alive") and state["probe_error"] is None and not hard and
           state["responsive_barriers"] and all(x["ok"] for x in state["responsive_barriers"]))
report={"schema":"qyz.performance.current-b0-headless-long-residency.v1","requested_seconds":args.seconds,
        "state":state,"hard_errors":hard[-100:],"resource_summary":summary,"valid":valid,
        "historic_freeze_attribution":"UNATTRIBUTED",
        "interpretation":"A PASS proves exact-B0 server residency with a real upstream headless network connection and live witness, avoiding vanilla empty-server auto-end. It is server/network G7 evidence, not graphics/FPS evidence."}
(out/"RESULT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
raise SystemExit(0 if valid else 2)
