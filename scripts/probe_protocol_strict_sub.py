#!/usr/bin/env python3
import argparse,json,os,pathlib,re,subprocess,threading,time
import pexpect,psutil

ap=argparse.ArgumentParser()
ap.add_argument("--server",required=True)
ap.add_argument("--fake-client",required=True)
ap.add_argument("--out",required=True)
ap.add_argument("--clients",type=int,required=True)
ap.add_argument("--seconds",type=int,default=75)
ap.add_argument("--seed",default="qyz-current-b0-rebound-protocol")
ap.add_argument("--sub",default="Dugong")
ap.add_argument("--spawn-crawlers",type=int,default=0)
args=ap.parse_args()

sv=pathlib.Path(args.server); fake=pathlib.Path(args.fake_client); out=pathlib.Path(args.out)
out.mkdir(parents=True,exist_ok=True)
slog=out/f"server_{args.clients}.txt"; flog=out/f"fake_{args.clients}.txt"
server=Pexpect=None
buf=[]; lock=threading.Lock(); stop=False
sf=slog.open("w",encoding="utf-8",errors="replace")
server=pexpect.spawn(str(sv/"DedicatedServer"),cwd=str(sv),env={**os.environ,"TERM":"xterm"},encoding="utf-8",codec_errors="replace",timeout=5)
server.logfile_read=sf
proc=psutil.Process(server.pid)

def pump(sec):
    end=time.monotonic()+sec
    while time.monotonic()<end and server.isalive():
        try:
            i=server.expect([r"\x1b\[6n",pexpect.EOF,pexpect.TIMEOUT],timeout=min(1,max(.05,end-time.monotonic())))
            if i==0: server.send("\x1b[1;1R")
            elif i==1: break
        except Exception: pass

def text():
    sf.flush(); return slog.read_text(encoding="utf-8",errors="replace") if slog.exists() else ""

def wait(rx,timeout,start=0):
    end=time.monotonic()+timeout; p=re.compile(rx,re.I)
    while time.monotonic()<end and server.isalive():
        pump(.5)
        if p.search(text()[start:]): return True
    return bool(p.search(text()[start:]))

def send(cmd,settle=.8):
    server.sendline(cmd); pump(settle)

def metrics():
    try:
        m=proc.memory_info(); ct=proc.cpu_times()
        return {"t":time.time(),"rss":m.rss,"vms":m.vms,"threads":proc.num_threads(),"cpu_time":ct.user+ct.system}
    except Exception as e:return {"error":repr(e)}

state={"server_started":False,"selected_sub_verified":False,"active_sub_verified":False,"lobby_ready":False,"round_started":False,"ingame_ready":False,"client_count":args.clients,"submarine":args.sub,"spawn_crawlers":args.spawn_crawlers}
fp=None; ff=None; samples=[]; err=None
try:
    state["server_started"]=wait(r"Server started",90)
    if not state["server_started"]: raise RuntimeError("server did not start")
    send("enablecheats",.5)
    send("gamemode sandbox",.5)
    sub_mark=len(text())
    send(f'sub "{args.sub}"',.8)
    selected_rx=r"Selected sub:\\s*"+re.escape(args.sub)+r"(?:\\s|$)"
    state["selected_sub_verified"]=wait(selected_rx,8,sub_mark)
    if not state["selected_sub_verified"]:
        raise RuntimeError(f"requested submarine was not selected: {args.sub!r}; tail={text()[sub_mark:][-1600:]!r}")
    send(f"seed {args.seed}-{args.clients}",.5)

    # The pinned fake client is a lobby/start-game protocol harness, not a
    # mid-round join harness.  The older known-good 32-client proof connected
    # clients first and only then started the round.  Preserve that ordering.
    ff=flog.open("w",encoding="utf-8",errors="replace")
    fp=subprocess.Popen(["dotnet",str(fake),"127.0.0.1","27015",str(args.clients),str(args.seconds+240),"QYZP","1"],
                        cwd=str(fake.parent),env={**os.environ,"BARO_DIR":str(sv)},stdout=ff,stderr=subprocess.STDOUT,text=True)

    live_rx=re.compile(r"\[fake\] t=(\d+)s connected=(\d+) lobby=(\d+) ingame=(\d+) recv_kb=(\d+) sent_kb=(\d+) msgs_in=(\d+) events=(\d+) disconnects=(\d+) last_error=(.*)")
    def latest_fake():
        try:
            body=flog.read_text(encoding="utf-8",errors="replace")
        except OSError:
            return None
        found=None
        for line in body.splitlines():
            m=live_rx.search(line)
            if m:
                found={"connected":int(m[2]),"lobby":int(m[3]),"ingame":int(m[4]),"disconnects":int(m[9]),"last_error":m[10].strip()}
        return found

    lobby_deadline=time.monotonic()+120
    lobby_state=None
    while time.monotonic()<lobby_deadline:
        lobby_state=latest_fake()
        if lobby_state and lobby_state["connected"]>=args.clients and lobby_state["lobby"]>=args.clients:
            break
        if fp.poll() is not None:
            raise RuntimeError(f"fake client exited before lobby readiness: {lobby_state}")
        pump(.25)
    else:
        raise RuntimeError(f"fake clients did not reach lobby readiness: {lobby_state}")
    state["lobby_ready"]=True

    mark=len(text()); send("start",1)
    state["round_started"]=wait(r"Round started\.",180,mark)
    if not state["round_started"]: raise RuntimeError("round did not start")
    active_rx=r"Submarine:\\s*"+re.escape(args.sub)+r"(?:\\s|$)"
    state["active_sub_verified"]=wait(active_rx,12,mark)
    if not state["active_sub_verified"]:
        raise RuntimeError(f"round started on a different submarine than requested: {args.sub!r}; tail={text()[mark:][-2400:]!r}")
    ingame_deadline=time.monotonic()+120
    ingame_state=None
    while time.monotonic()<ingame_deadline:
        ingame_state=latest_fake()
        if ingame_state and ingame_state["ingame"]>=args.clients:
            break
        if fp.poll() is not None:
            raise RuntimeError(f"fake client exited before ingame readiness: {ingame_state}")
        pump(.25)
    else:
        raise RuntimeError(f"fake clients did not reach ingame readiness: {ingame_state}")
    state["ingame_ready"]=True

    if args.spawn_crawlers > 0:
        for _ in range(args.spawn_crawlers):
            send("spawncharacter crawler near",0.03)
        pump(2)

    t0=time.monotonic()
    while time.monotonic()-t0<args.seconds:
        samples.append(metrics())
        if fp.poll() is not None: break
        pump(.1)
        time.sleep(.9)
    if fp.poll() is None:
        fp.terminate()
        try:fp.wait(8)
        except subprocess.TimeoutExpired:fp.kill()
    send("endgame",3)
except Exception as e:
    err=repr(e)
finally:
    if fp and fp.poll() is None:
        try:fp.kill()
        except:pass
    if ff:
        try:ff.close()
        except:pass
    try:send("exit",.5)
    except:pass
    try:
        if server.isalive():server.close(force=True)
    except:pass
    sf.close()

fake_text=flog.read_text(encoding="utf-8",errors="replace") if flog.exists() else ""
server_text=slog.read_text(encoding="utf-8",errors="replace") if slog.exists() else ""
rx=re.compile(r"\[fake\] t=(\d+)s connected=(\d+) lobby=(\d+) ingame=(\d+) recv_kb=(\d+) sent_kb=(\d+) msgs_in=(\d+) events=(\d+) disconnects=(\d+) last_error=(.*)")
states=[]
for line in fake_text.splitlines():
    m=rx.search(line)
    if m:
        states.append({"t":int(m[1]),"connected":int(m[2]),"lobby":int(m[3]),"ingame":int(m[4]),"recv_kb":int(m[5]),"sent_kb":int(m[6]),"msgs_in":int(m[7]),"events":int(m[8]),"disconnects":int(m[9]),"last_error":m[10].strip()})
hard=[l for l in server_text.splitlines() if re.search(r"Unhandled Exception|Fatal Error|Compilation failed|error CS\d+|failed to load content|duplicate identifier",l,re.I)]
rss=[s["rss"] for s in samples if isinstance(s.get("rss"),int)]
threads=[s["threads"] for s in samples if isinstance(s.get("threads"),int)]
last=states[-1] if states else {}
report={
 "schema":"qyz.performance.strict-sub-protocol-load.v1",
 "clients":args.clients,"requested_seconds":args.seconds,"seed":f"{args.seed}-{args.clients}",
 "server_started":state["server_started"],"selected_sub_verified":state["selected_sub_verified"],"round_started":state["round_started"],"active_sub_verified":state["active_sub_verified"],
 "probe_error":err,"fake_states":states,"last_fake_state":last,
 "hard_errors":hard[-100:],
 "resource_summary":{
   "samples":len(samples),
   "rss_mean":sum(rss)/len(rss) if rss else None,
   "rss_peak":max(rss) if rss else None,
   "threads_min":min(threads) if threads else None,
   "threads_max":max(threads) if threads else None,
   "threads_last":threads[-1] if threads else None
 }
}
report["pass"]=bool(
 state["server_started"] and state["selected_sub_verified"] and state["round_started"] and state["active_sub_verified"] and err is None and not hard and states and
 max((x["connected"] for x in states),default=0)>=args.clients and
 max((x["ingame"] for x in states),default=0)>=args.clients and
 last.get("disconnects",999)==0 and last.get("last_error","none")=="none"
)
(out/f"RESULT_{args.clients}.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"clients":args.clients,"pass":report["pass"],"last":last,"resource_summary":report["resource_summary"],"hard_errors":hard[-20:],"probe_error":err},ensure_ascii=False,indent=2))
raise SystemExit(0 if report["pass"] else 2)
