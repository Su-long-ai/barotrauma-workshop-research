#!/usr/bin/env python3
from __future__ import annotations
import argparse,json,os,pathlib,re,subprocess,threading,time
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
    ap.add_argument("--fake-client",default="",help="Optional pinned fake-client DLL for lobby-first keepalive")
    ap.add_argument("--keepalive-clients",type=int,default=0)
    ap.add_argument("--strict-sub-identity",action="store_true")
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
    selected_sub_verified=False;active_sub_verified=False
    fake_proc=None;fake_logf=None;fake_log=out/"fake_keepalive.txt"
    fake_state={"requested":bool(args.fake_client and args.keepalive_clients>0),"clients":max(0,args.keepalive_clients),
                "lobby_ready":False,"ingame_ready":False,"last":None}
    fake_rx=re.compile(r"\[fake\] t=(\d+)s connected=(\d+) lobby=(\d+) ingame=(\d+) recv_kb=(\d+) sent_kb=(\d+) msgs_in=(\d+) events=(\d+) disconnects=(\d+) last_error=(.*)")
    def latest_fake():
        if not fake_log.exists():return None
        found=None
        for line in fake_log.read_text(encoding="utf-8",errors="replace").splitlines():
            m=fake_rx.search(line)
            if m:
                found={"t":int(m[1]),"connected":int(m[2]),"lobby":int(m[3]),"ingame":int(m[4]),
                       "recv_kb":int(m[5]),"sent_kb":int(m[6]),"msgs_in":int(m[7]),"events":int(m[8]),
                       "disconnects":int(m[9]),"last_error":m[10].strip()}
        return found
    def wait_fake(field,target,timeout):
        end=time.time()+timeout
        while time.time()<end:
            st=latest_fake()
            if st and int(st.get(field,0))>=target:return True
            if fake_proc is not None and fake_proc.poll() is not None:return False
            time.sleep(.25)
        return False
    try:
        server_started=wait(r"Server started",180)
        if not server_started:raise RuntimeError("server did not start")
        send("enablecheats",.5);send("gamemode sandbox",.5)
        sub_mark=len(snap());send(f'sub "{args.sub}"',.8)
        selected_sub_verified=wait(r"Selected sub:\s*"+re.escape(args.sub)+r"(?:\s|$)",12,sub_mark) if args.strict_sub_identity else None
        if args.strict_sub_identity and not selected_sub_verified:
            raise RuntimeError(f"requested submarine was not selected: {args.sub!r}")
        send(f'seed "{args.seed}"',.5)
        if fake_state["requested"]:
            fake=pathlib.Path(args.fake_client)
            if not fake.is_file():raise RuntimeError(f"fake client missing: {fake}")
            fake_logf=fake_log.open("w",encoding="utf-8",errors="replace")
            fake_proc=subprocess.Popen(
                ["dotnet",str(fake),"127.0.0.1","27015",str(args.keepalive_clients),str(args.seconds+300),"QYZSOAK","1"],
                cwd=str(fake.parent),env={**os.environ,"BARO_DIR":str(root)},
                stdout=fake_logf,stderr=subprocess.STDOUT,text=True)
            fake_state["lobby_ready"]=wait_fake("lobby",args.keepalive_clients,150)
            if not fake_state["lobby_ready"]:raise RuntimeError(f"keepalive client did not reach lobby: {latest_fake()}")
        mark=len(snap());send("start",1)
        round_started=wait(r"Round started\.",240,mark)
        if not round_started:raise RuntimeError("round did not start")
        active_sub_verified=wait(r"Submarine:\s*"+re.escape(args.sub)+r"(?:\s|$)",15,mark) if args.strict_sub_identity else None
        if args.strict_sub_identity and not active_sub_verified:
            raise RuntimeError(f"round started on a different submarine than requested: {args.sub!r}")
        if fake_state["requested"]:
            fake_state["ingame_ready"]=wait_fake("ingame",args.keepalive_clients,150)
            if not fake_state["ingame_ready"]:raise RuntimeError(f"keepalive client did not reach ingame: {latest_fake()}")
        send("godmode_mainsub",.5)
        for _ in range(max(0,args.spawn_crawlers)):send("spawncharacter crawler near",.04)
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
        if fake_proc is not None and fake_proc.poll() is None:
            try:fake_proc.terminate();fake_proc.wait(8)
            except Exception:
                try:fake_proc.kill()
                except Exception:pass
        if fake_logf is not None:
            try:fake_logf.close()
            except Exception:pass
        fake_state["last"]=latest_fake()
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
      "submarine":args.sub,"strict_sub_identity":args.strict_sub_identity,
      "selected_sub_verified":selected_sub_verified,"active_sub_verified":active_sub_verified,
      "seed":args.seed,"server_started":server_started,"round_started":round_started,
      "round_ended":round_ended,"responsive_checks":barriers,"probe_error":error,"hard_errors":hard[-200:],
      "fake_keepalive":fake_state,"summary":summary,"samples":samples}
    # The optional fake client is a keepalive transport for long server-residency
    # measurements, not a client/protocol acceptance subject. Once it has reached
    # lobby and ingame it has fulfilled that role. A later mod-specific fake-client
    # kick (for example an unimplemented third-party verification handshake) is
    # retained in fake_keepalive.last as an observation, but cannot invalidate a
    # completed, responsive server-residency sample. Protocol behavior is gated
    # separately by probe_windows_protocol_clients.py.
    report["pass"]=bool(error is None and server_started and round_started and round_ended and not hard
      and (not args.strict_sub_identity or (selected_sub_verified and active_sub_verified))
      and len(samples)>=max(10,int(args.seconds/max(args.interval,.1)*.8))
      and barriers and all(x["ok"] for x in barriers)
      and (not fake_state["requested"] or (
          fake_state["lobby_ready"] and fake_state["ingame_ready"])))
    (out/"RESULT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="samples"},ensure_ascii=True,indent=2))
    return 0 if report["pass"] else 2
if __name__=="__main__":raise SystemExit(main())
