#!/usr/bin/env python3
from __future__ import annotations
import argparse,json,pathlib,re,threading,time
import psutil
from winpty import PtyProcess

HARD_RE=re.compile(
    r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|"
    r"duplicate identifier|Duplicate affliction|Compilation failed|error CS\d{4}|MoonSharp.*Exception", re.I)

def slope(vals):
    if len(vals)<2:return None
    xs=list(range(len(vals)));xm=sum(xs)/len(xs);ym=sum(vals)/len(vals)
    den=sum((x-xm)**2 for x in xs)
    return sum((x-xm)*(y-ym) for x,y in zip(xs,vals))/den if den else 0.0

def sample_tree(root: psutil.Process):
    procs=[root]
    try:procs+=root.children(recursive=True)
    except (psutil.Error,):pass
    rss=vms=threads=handles=0;cpu_time=0.0;alive=0
    for p in procs:
        try:
            with p.oneshot():
                m=p.memory_info();ct=p.cpu_times()
                rss+=m.rss;vms+=m.vms;threads+=p.num_threads();cpu_time+=ct.user+ct.system;alive+=1
                if hasattr(p,"num_handles"):handles+=p.num_handles()
        except psutil.Error:pass
    return {"t":time.time(),"rss":rss,"vms":vms,"threads":threads,"handles":handles,
            "cpu_time":cpu_time,"processes":alive}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--server",required=True);ap.add_argument("--out",required=True)
    ap.add_argument("--seconds",type=int,default=300);ap.add_argument("--interval",type=float,default=1.0)
    ap.add_argument("--spawn-crawlers",type=int,default=0);ap.add_argument("--sub",default="Dugong")
    ap.add_argument("--seed",default="qyz-b1-final-soak")
    ap.add_argument("--scope",default="B1_FINAL_EXACT_WINDOWS_RESOURCE_SOAK")
    args=ap.parse_args()
    root=pathlib.Path(args.server);out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True)
    log=out/"server.txt";buf=[];lock=threading.Lock();stop=False
    p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(220,90))
    proc=psutil.Process(p.pid)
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
    def clean(s):return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",s)
    def wait(rx,timeout=60,start=0):
        end=time.time()+timeout;rr=re.compile(rx,re.I)
        while time.time()<end and p.isalive():
            if rr.search(clean(snap()[start:])):return True
            time.sleep(.2)
        return bool(rr.search(clean(snap()[start:])))
    def send(cmd,delay=.7):
        with lock:buf.append("\n>>> "+cmd+"\n")
        p.write(cmd+"\r\n");time.sleep(delay)

    samples=[];barriers=[];error=None;server_started=False;round_started=False;round_ended=False
    try:
        server_started=wait(r"Server started",180)
        if not server_started:raise RuntimeError("server did not start")
        send("enablecheats",.5);send("gamemode sandbox",.5);send(f'sub "{args.sub}"',.7);send(f'seed "{args.seed}"',.5)
        mark=len(snap());send("start",1)
        round_started=wait(r"Round started\.",180,mark)
        if not round_started:raise RuntimeError("round did not start")
        send("godmode_mainsub",.5)
        for _ in range(max(0,args.spawn_crawlers)):send("spawn crawler outside",.04)
        started=time.monotonic();next_sample=started;next_barrier=started+20
        while time.monotonic()-started<args.seconds:
            now=time.monotonic()
            if now>=next_sample:
                samples.append(sample_tree(proc));next_sample+=args.interval
            if now>=next_barrier:
                base=len(snap());send("showseed",.6);tail=clean(snap()[base:])[-1500:]
                ok=not re.search(r"No level loaded",tail,re.I) and p.isalive()
                barriers.append({"elapsed_s":round(now-started,2),"ok":ok,"tail":tail})
                if not ok:raise RuntimeError("responsiveness barrier failed")
                next_barrier+=20
            time.sleep(.1)
        base=len(snap());send("endgame",3)
        round_ended=wait(r"Ending the round|Round ended\.|Campaign saved|Saving the game to",35,base)
    except Exception as e:error=repr(e)
    finally:
        if p.isalive():
            try:send("exit",.7)
            except Exception:pass
        time.sleep(.7);stop=True
        try:
            if p.isalive():p.terminate(force=True)
        except Exception:pass

    text=clean(snap());log.write_text(text,encoding="utf-8",errors="replace")
    hard=[x for x in text.splitlines() if HARD_RE.search(x)]
    rss=[x["rss"] for x in samples];threads=[x["threads"] for x in samples];cpu=[x["cpu_time"] for x in samples]
    q=max(1,len(samples)//4) if samples else 1
    first=lambda xs:sum(xs[:q])/len(xs[:q]) if xs else None
    last=lambda xs:sum(xs[-q:])/len(xs[-q:]) if xs else None
    summary={
      "samples":len(samples),"rss_mean_bytes":sum(rss)/len(rss) if rss else None,
      "rss_peak_bytes":max(rss) if rss else None,"rss_first_quartile_mean":first(rss),
      "rss_last_quartile_mean":last(rss),"rss_quartile_delta":(last(rss)-first(rss)) if rss else None,
      "rss_slope_bytes_per_sample":slope(rss),"threads_min":min(threads) if threads else None,
      "threads_max":max(threads) if threads else None,"threads_first_quartile_mean":first(threads),
      "threads_last_quartile_mean":last(threads),"threads_quartile_delta":(last(threads)-first(threads)) if threads else None,
      "cpu_time_delta":(cpu[-1]-cpu[0]) if len(cpu)>1 else None
    }
    report={"schema":"qyz.performance.windows-resource-soak.v1","scope":args.scope,
      "composition_sha256":__import__("os").environ.get("B1_FINAL_HASH"),
      "requested_seconds":args.seconds,"sample_interval_seconds":args.interval,"spawned_crawlers":args.spawn_crawlers,
      "submarine":args.sub,"seed":args.seed,"server_started":server_started,"round_started":round_started,
      "round_ended":round_ended,"responsive_checks":barriers,"probe_error":error,"hard_errors":hard[-200:],
      "summary":summary,"samples":samples}
    report["pass"]=bool(error is None and server_started and round_started and round_ended and not hard
      and len(samples)>=max(10,int(args.seconds/max(args.interval,.1)*.8))
      and barriers and all(x["ok"] for x in barriers))
    (out/"RESULT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="samples"},ensure_ascii=True,indent=2))
    return 0 if report["pass"] else 2
if __name__=="__main__":raise SystemExit(main())
