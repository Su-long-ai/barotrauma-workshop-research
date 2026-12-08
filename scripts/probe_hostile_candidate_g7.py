#!/usr/bin/env python3
"""Hostile candidate G7 lifecycle/stability probe.

Runs three clean server processes against one campaign save:
fresh campaign round -> save -> reload round -> save -> reload round -> save.
Each real round is held under resource sampling. This is lifecycle G7 only and
does not claim station transition G6.
"""
from __future__ import annotations
import argparse, datetime, hashlib, json, pathlib, pexpect, psutil, re, signal, time

HARD_RX = re.compile(
    r"\berror\s+CS\d{4}\b|Compilation failed for assembly|Package Error:|"
    r"Unhandled Exception|Fatal Error|MoonSharp.*Exception|failed to load content|"
    r"could not load content|Could not load file or assembly|duplicate identifier",
    re.I,
)
CMD_RX = re.compile(
    r"unknown command|no command found|command .*not found|invalid mission|mission .*not found",
    re.I,
)

def sha256(path:pathlib.Path)->str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()

def find_save(name:str,server:pathlib.Path)->pathlib.Path|None:
    roots=[
        pathlib.Path.home()/".local/share/Daedalic Entertainment GmbH/Barotrauma/Multiplayer",
        pathlib.Path.home()/".local/share/Daedalic Entertainment GmbH/Barotrauma",
        server/"Multiplayer",
    ]
    exact=[]
    for root in roots:
        if root.exists():exact+=list(root.rglob(name+".save"))
    if exact:return max(exact,key=lambda p:p.stat().st_mtime_ns)
    return None

def resource_snapshot(pid:int):
    rss=threads=0;procs=0
    try:
        root=psutil.Process(pid)
        family=[root]+root.children(recursive=True)
    except Exception:
        return {"rss_mib":0.0,"threads":0,"processes":0}
    for p in family:
        try:
            rss+=p.memory_info().rss
            threads+=p.num_threads()
            procs+=1
        except (psutil.NoSuchProcess,psutil.AccessDenied):
            pass
    return {"rss_mib":round(rss/1024/1024,2),"threads":threads,"processes":procs}

def run_cycle(server:pathlib.Path, logpath:pathlib.Path, save_name:str, cycle:int, fresh:bool, hold_seconds:int):
    state={"server_started":False,"campaign_started":False,"campaign_loaded":False,"round_started":False,
           "round_ended":False,"responsive_after_end":False,"probe_error":None}
    receipts=[];samples=[]
    with logpath.open("w",encoding="utf-8") as lf:
        c=pexpect.spawn(str(server/"DedicatedServer"),cwd=str(server),encoding="utf-8",codec_errors="replace",timeout=5)
        c.logfile=lf

        def pump(sec:float,until=None,sample=False):
            end=time.monotonic()+sec;next_sample=time.monotonic()
            while time.monotonic()<end:
                now=time.monotonic()
                if sample and now>=next_sample:
                    snap=resource_snapshot(c.pid);snap["t_s"]=round(now-(end-sec),2);samples.append(snap);next_sample=now+5
                try:
                    i=c.expect([
                        r"\x1b\[6n",r"Server started",r"Campaign started!",r"Campaign loaded!",
                        r"Round started",r"Starting (?:a )?round",r"Round ended|Ending round|Round summary",
                        r"Selected sub:\s*Dugong",r"Current location:",pexpect.EOF,pexpect.TIMEOUT
                    ],timeout=min(1,max(.05,end-time.monotonic())))
                except Exception:
                    continue
                if i==0:c.send("\x1b[1;1R")
                elif i==1:state["server_started"]=True
                elif i==2:state["campaign_started"]=True
                elif i==3:state["campaign_loaded"]=True
                elif i in (4,5):state["round_started"]=True
                elif i==6:state["round_ended"]=True
                elif i==7:receipts.append("Selected sub: Dugong")
                elif i==8:receipts.append("Current location:")
                elif i==9:return False
                if until and until(state):return True
            return True

        def send(cmd:str,wait:float=1):
            receipts.append("> "+cmd);c.sendline(cmd);pump(wait)

        try:
            pump(100,until=lambda s:s["server_started"])
            if not state["server_started"]:raise RuntimeError("server did not start")
            send("sub Dugong",2);send("gamemode 3",2)
            if fresh:
                receipts.append("> <campaign setup y>");c.sendline("y");pump(1)
                receipts.append("> <campaign name> "+save_name);c.sendline(save_name)
                pump(90,until=lambda s:s["campaign_started"] and s["round_started"])
                if not state["campaign_started"]:raise RuntimeError("fresh campaign did not start")
            else:
                receipts.append("> <campaign setup n>");c.sendline("n");pump(2)
                receipts.append("> <campaign index 0>");c.sendline("0")
                pump(55,until=lambda s:s["campaign_loaded"])
                if not state["campaign_loaded"]:raise RuntimeError("campaign reload did not complete")
            if not state["round_started"]:
                send("start",65)
            if not state["round_started"]:raise RuntimeError("real round did not start")
            pump(hold_seconds,sample=True)
            send("end",20)
            # EndRound console wording is not stable; responsiveness after end is authoritative.
            send("campaigninfo",4)
            state["responsive_after_end"]=c.isalive()
        except Exception as e:
            state["probe_error"]=repr(e)
        finally:
            try:c.sendcontrol("c");pump(3);c.close(force=True)
            except Exception:
                try:c.kill(signal.SIGKILL)
                except Exception:pass

    if samples:
        rss=[x["rss_mib"] for x in samples];thr=[x["threads"] for x in samples]
        resource={
            "samples":samples,
            "rss_start_mib":rss[0],"rss_end_mib":rss[-1],"rss_max_mib":max(rss),
            "rss_delta_mib":round(rss[-1]-rss[0],2),
            "thread_start":thr[0],"thread_end":thr[-1],"thread_max":max(thr),
            "thread_delta":thr[-1]-thr[0],
        }
    else:
        resource={"samples":[],"rss_start_mib":0,"rss_end_mib":0,"rss_max_mib":0,"rss_delta_mib":0,
                  "thread_start":0,"thread_end":0,"thread_max":0,"thread_delta":0}

    lines=logpath.read_text(encoding="utf-8",errors="ignore").splitlines()
    hard=[x for x in lines if HARD_RX.search(x)]
    cmd=[x for x in lines if CMD_RX.search(x)]
    save=find_save(save_name,server)
    save_rec=None
    if save and save.exists():
        save_rec={"path":str(save),"size":save.stat().st_size,"sha256":sha256(save),"mtime_ns":save.stat().st_mtime_ns}
    cycle_rec={
        "cycle":cycle,"fresh":fresh,"state":state,"receipts":receipts,
        "resource":resource,"save":save_rec,"hard_errors":hard,"command_errors":cmd,
        "tail":lines[-900:],
    }
    # Generous fail-closed runaway limits: catch obvious leaks, not normal content variance.
    cycle_rec["resource_ok"]=(
        bool(samples)
        and resource["rss_delta_mib"] < 1536
        and (resource["rss_start_mib"]<=0 or resource["rss_end_mib"] < resource["rss_start_mib"]*2.5+256)
        and resource["thread_delta"] < 64
        and resource["thread_max"] < 256
    )
    cycle_rec["pass"]=all([
        state["server_started"],state["round_started"],state["responsive_after_end"],
        state["campaign_started"] if fresh else state["campaign_loaded"],
        not state["probe_error"],not hard,not cmd,
        save_rec is not None and save_rec["size"]>0,
        "Selected sub: Dugong" in receipts,
        cycle_rec["resource_ok"],
    ])
    return cycle_rec

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--server",type=pathlib.Path,required=True)
    ap.add_argument("--candidate",required=True)
    ap.add_argument("--save-name",required=True)
    ap.add_argument("--order-file",type=pathlib.Path,required=True)
    ap.add_argument("--out",type=pathlib.Path,required=True)
    ap.add_argument("--round-seconds",type=int,default=70)
    a=ap.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    server=a.server.resolve()
    cycles=[]
    for idx in range(1,4):
        rec=run_cycle(server,a.out/f"cycle-{idx}.log",a.save_name,idx,idx==1,a.round_seconds)
        cycles.append(rec)
        if not rec["pass"]:break
        time.sleep(2)
    cfg=server/"config_player.xml"
    aggregate={
        "schema":"qyz.hostile.candidate-g7.v1",
        "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "candidate":a.candidate,"game_target":"1.15.34.1",
        "load_order":a.order_file.read_text(encoding="utf-8").splitlines(),
        "config_sha256":sha256(cfg) if cfg.exists() else None,
        "round_seconds":a.round_seconds,
        "cycles":cycles,
    }
    aggregate["pass"]=len(cycles)==3 and all(x["pass"] for x in cycles)
    (a.out/"RESULT.json").write_text(json.dumps(aggregate,ensure_ascii=False,indent=2),encoding="utf-8")
    brief={k:v for k,v in aggregate.items() if k!="cycles"}
    brief["cycles"]=[{
        "cycle":x["cycle"],"fresh":x["fresh"],"pass":x["pass"],"state":x["state"],
        "save":x["save"],"resource":{k:v for k,v in x["resource"].items() if k!="samples"},
        "hard_error_count":len(x["hard_errors"]),"command_error_count":len(x["command_errors"])
    } for x in cycles]
    print(json.dumps(brief,ensure_ascii=False,indent=2))
    if not aggregate["pass"]:raise SystemExit(2)

if __name__=="__main__":
    main()
