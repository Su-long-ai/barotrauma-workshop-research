#!/usr/bin/env python3
from __future__ import annotations
import argparse,json,pathlib,re,subprocess,threading,time,xml.etree.ElementTree as ET
import psutil
from winpty import PtyProcess

HARD_RE=re.compile(r"Unhandled Exception|Fatal Error|Compilation failed|error CS\d+|failed to load content|duplicate identifier",re.I)
FAKE_RE=re.compile(r"\[fake\] t=(\d+)s connected=(\d+) lobby=(\d+) ingame=(\d+) recv_kb=(\d+) sent_kb=(\d+) msgs_in=(\d+) events=(\d+) disconnects=(\d+) last_error=(.*)")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--server",required=True);ap.add_argument("--fake-client",required=True)
    ap.add_argument("--out",required=True);ap.add_argument("--clients",type=int,required=True)
    ap.add_argument("--seconds",type=int,default=75);ap.add_argument("--sub",default="Dugong")
    ap.add_argument("--spawn-crawlers",type=int,default=0);ap.add_argument("--seed",default="qyz-b1-final-protocol")
    args=ap.parse_args()
    sv=pathlib.Path(args.server);fake=pathlib.Path(args.fake_client);out=pathlib.Path(args.out)
    out.mkdir(parents=True,exist_ok=True);slog=out/"server.txt";flog=out/"fake.txt"

    # This is an isolated protocol-test server copy. The production materializer
    # defaults MaxPlayers to 8, which would turn any 32-client probe into a
    # ServerFull harness failure before the product is exercised. Raise only the
    # isolated server capacity to the requested protocol load; this does not alter
    # the B1 composition, package payloads, or released server defaults.
    settings_path=sv/"serversettings.xml"
    original_max_players=None;effective_max_players=None
    if settings_path.is_file():
        tree=ET.parse(settings_path);settings_root=tree.getroot()
        raw=settings_root.attrib.get("MaxPlayers") or settings_root.attrib.get("maxplayers")
        try: original_max_players=int(raw) if raw is not None else None
        except ValueError: original_max_players=None
        effective_max_players=max(args.clients,original_max_players or 0)
        settings_root.set("MaxPlayers",str(effective_max_players))
        tree.write(settings_path,encoding="utf-8",xml_declaration=True)
    else:
        raise RuntimeError(f"serversettings.xml missing: {settings_path}")

    p=PtyProcess.spawn(str(sv/"DedicatedServer.exe"),cwd=str(sv),dimensions=(220,90))
    proc=psutil.Process(p.pid);buf=[];lock=threading.Lock();stop=False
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
    def metrics():
        try:
            m=proc.memory_info();ct=proc.cpu_times()
            return {"t":time.time(),"rss":m.rss,"vms":m.vms,"threads":proc.num_threads(),
                    "handles":proc.num_handles(),"cpu_time":ct.user+ct.system}
        except Exception as e:return {"error":repr(e)}
    def latest_fake():
        if not flog.exists():return None
        found=None
        for line in flog.read_text(encoding="utf-8",errors="replace").splitlines():
            m=FAKE_RE.search(line)
            if m:
                found={"t":int(m[1]),"connected":int(m[2]),"lobby":int(m[3]),"ingame":int(m[4]),
                       "recv_kb":int(m[5]),"sent_kb":int(m[6]),"msgs_in":int(m[7]),"events":int(m[8]),
                       "disconnects":int(m[9]),"last_error":m[10].strip()}
        return found
    fake_proc=None;fake_log=None;samples=[];error=None
    state={"server_started":False,"selected_sub_verified":False,"lobby_ready":False,
           "round_started":False,"active_sub_verified":False,"ingame_ready":False}
    try:
        state["server_started"]=wait(r"Server started",180)
        if not state["server_started"]:raise RuntimeError("server did not start")
        send("enablecheats",.5);send("gamemode sandbox",.5)
        sub_mark=len(snap());send(f'sub "{args.sub}"',.8)
        state["selected_sub_verified"]=wait(r"Selected sub:\s*"+re.escape(args.sub)+r"(?:\s|$)",12,sub_mark)
        if not state["selected_sub_verified"]:
            raise RuntimeError(f"requested submarine was not selected: {args.sub!r}")
        send(f'seed "{args.seed}-{args.clients}"',.5)
        fake_log=flog.open("w",encoding="utf-8",errors="replace")
        fake_proc=subprocess.Popen(["dotnet",str(fake),"127.0.0.1","27015",str(args.clients),str(args.seconds+300),"QYZB1P","1"],
                                   cwd=str(fake.parent),env={**__import__("os").environ,"BARO_DIR":str(sv)},
                                   stdout=fake_log,stderr=subprocess.STDOUT,text=True)
        end=time.time()+150
        while time.time()<end:
            st=latest_fake()
            if st and st["connected"]>=args.clients and st["lobby"]>=args.clients:
                state["lobby_ready"]=True;break
            if fake_proc.poll() is not None:raise RuntimeError(f"fake client exited before lobby: {st}")
            time.sleep(.3)
        if not state["lobby_ready"]:raise RuntimeError(f"lobby readiness timeout: {latest_fake()}")
        mark=len(snap());send("start",1)
        state["round_started"]=wait(r"Round started\.",240,mark)
        if not state["round_started"]:raise RuntimeError("round did not start")
        state["active_sub_verified"]=wait(r"Submarine:\s*"+re.escape(args.sub)+r"(?:\s|$)",15,mark)
        if not state["active_sub_verified"]:
            raise RuntimeError(f"round started on a different submarine than requested: {args.sub!r}")
        end=time.time()+150
        while time.time()<end:
            st=latest_fake()
            if st and st["ingame"]>=args.clients:
                state["ingame_ready"]=True;break
            if fake_proc.poll() is not None:raise RuntimeError(f"fake client exited before ingame: {st}")
            time.sleep(.3)
        if not state["ingame_ready"]:raise RuntimeError(f"ingame readiness timeout: {latest_fake()}")
        send("godmode_mainsub",.4)
        for _ in range(max(0,args.spawn_crawlers)):send("spawncharacter crawler near",.03)
        start=time.monotonic()
        while time.monotonic()-start<args.seconds:
            samples.append(metrics())
            if fake_proc.poll() is not None:break
            time.sleep(1)
        send("endgame",2)
    except Exception as e:error=repr(e)
    finally:
        if fake_proc and fake_proc.poll() is None:
            try:fake_proc.terminate();fake_proc.wait(8)
            except Exception:
                try:fake_proc.kill()
                except Exception:pass
        if fake_log:
            try:fake_log.close()
            except Exception:pass
        if p.isalive():
            try:send("exit",.7)
            except Exception:pass
        time.sleep(.5);stop=True
        try:
            if p.isalive():p.terminate(force=True)
        except Exception:pass
    server_text=clean(snap());slog.write_text(server_text,encoding="utf-8",errors="replace")
    fake_states=[]
    if flog.exists():
        for line in flog.read_text(encoding="utf-8",errors="replace").splitlines():
            m=FAKE_RE.search(line)
            if m:
                fake_states.append({"t":int(m[1]),"connected":int(m[2]),"lobby":int(m[3]),"ingame":int(m[4]),
                                    "recv_kb":int(m[5]),"sent_kb":int(m[6]),"msgs_in":int(m[7]),"events":int(m[8]),
                                    "disconnects":int(m[9]),"last_error":m[10].strip()})
    hard=[x for x in server_text.splitlines() if HARD_RE.search(x)]
    rss=[x["rss"] for x in samples if isinstance(x.get("rss"),int)]
    th=[x["threads"] for x in samples if isinstance(x.get("threads"),int)]
    last=fake_states[-1] if fake_states else {}
    selected_sub_verified=bool(state.get("selected_sub_verified"))
    active_sub_verified=bool(state.get("active_sub_verified"))
    report={"schema":"qyz.performance.b1-final-windows-protocol.v1","composition_sha256":__import__("os").environ.get("B1_FINAL_HASH"),"clients":args.clients,"requested_seconds":args.seconds,
      "submarine":args.sub,"selected_sub_verified":selected_sub_verified,"active_sub_verified":active_sub_verified,
      "server_capacity":{"original_max_players":original_max_players,"effective_max_players":effective_max_players},
      "spawned_crawlers":args.spawn_crawlers,"state":state,"probe_error":error,
      "last_fake_state":last,"fake_states":fake_states,"hard_errors":hard[-100:],
      "resource_summary":{"samples":len(samples),"rss_mean":sum(rss)/len(rss) if rss else None,
                          "rss_peak":max(rss) if rss else None,"threads_min":min(th) if th else None,
                          "threads_max":max(th) if th else None,"threads_last":th[-1] if th else None}}
    report["pass"]=bool(error is None and all(state.values()) and not hard and fake_states
      and selected_sub_verified and active_sub_verified
      and max((x["connected"] for x in fake_states),default=0)>=args.clients
      and max((x["ingame"] for x in fake_states),default=0)>=args.clients
      and last.get("disconnects",999)==0 and last.get("last_error","none")=="none")
    (out/"RESULT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k not in ("fake_states",)},ensure_ascii=True,indent=2))
    return 0 if report["pass"] else 2
if __name__=="__main__":raise SystemExit(main())
