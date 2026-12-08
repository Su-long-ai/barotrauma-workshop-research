#!/usr/bin/env python3
"""Candidate-level hostile G5 campaign persistence probe.

Creates a fresh multiplayer campaign, runs a real round, ends/saves, exits,
then starts a clean second server process and reloads the same archived save.
This is G5 only; it does not claim station-transition G6 or final-composition G8.
"""
from __future__ import annotations
import argparse, datetime, hashlib, json, os, pathlib, pexpect, re, signal, time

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

def sha256(path: pathlib.Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def find_save(name: str, server: pathlib.Path) -> pathlib.Path | None:
    roots=[
        pathlib.Path.home()/".local/share/Daedalic Entertainment GmbH/Barotrauma/Multiplayer",
        pathlib.Path.home()/".local/share/Daedalic Entertainment GmbH/Barotrauma",
        server/"Multiplayer",
    ]
    exact=[]
    for root in roots:
        if not root.exists(): continue
        exact += list(root.rglob(name+".save"))
    if exact:
        return max(exact,key=lambda p:p.stat().st_mtime_ns)
    candidates=[]
    for root in roots:
        if root.exists(): candidates += list(root.rglob("*.save"))
    return max(candidates,key=lambda p:p.stat().st_mtime_ns) if candidates else None

def run_server(server:pathlib.Path,logpath:pathlib.Path,action):
    state={"server_started":False,"campaign_started":False,"campaign_loaded":False,"round_started":False,"probe_error":None}
    receipts=[]
    with logpath.open("w",encoding="utf-8") as lf:
        c=pexpect.spawn(str(server/"DedicatedServer"),cwd=str(server),encoding="utf-8",codec_errors="replace",timeout=5)
        c.logfile=lf
        def pump(sec:float, *, until=None):
            end=time.monotonic()+sec
            while time.monotonic()<end:
                try:
                    i=c.expect([
                        r"\x1b\[6n",
                        r"Server started",
                        r"Campaign started!",
                        r"Campaign loaded!",
                        r"Round started",
                        r"Starting (?:a )?round",
                        r"Selected sub:\s*Dugong",
                        pexpect.EOF,pexpect.TIMEOUT
                    ],timeout=min(1,max(.05,end-time.monotonic())))
                except Exception:
                    continue
                if i==0: c.send("\x1b[1;1R")
                elif i==1: state["server_started"]=True
                elif i==2: state["campaign_started"]=True
                elif i==3: state["campaign_loaded"]=True
                elif i in (4,5): state["round_started"]=True
                elif i==6: receipts.append("Selected sub: Dugong")
                elif i==7: return False
                if until and until(state): return True
            return True
        def send(cmd:str,wait:float=1):
            receipts.append("> "+cmd)
            c.sendline(cmd); pump(wait)
        try:
            pump(100,until=lambda s:s["server_started"])
            if not state["server_started"]: raise RuntimeError("server did not start")
            action(c,pump,send,state,receipts)
        except Exception as e:
            state["probe_error"]=repr(e)
        finally:
            try:
                c.sendcontrol("c"); pump(3); c.close(force=True)
            except Exception:
                try:c.kill(signal.SIGKILL)
                except Exception:pass
    return state,receipts

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--server",type=pathlib.Path,required=True)
    ap.add_argument("--candidate",required=True)
    ap.add_argument("--save-name",required=True)
    ap.add_argument("--order-file",type=pathlib.Path,required=True)
    ap.add_argument("--out",type=pathlib.Path,required=True)
    a=ap.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    server=a.server.resolve()
    commands=[]

    def create(c,pump,send,state,receipts):
        send("sub Dugong",2); send("gamemode 3",2)
        receipts.append("> <campaign setup: y>"); c.sendline("y"); pump(1)
        receipts.append("> <campaign save name> "+a.save_name); c.sendline(a.save_name)
        pump(90,until=lambda s:s["campaign_started"] and s["round_started"])
        if not state["campaign_started"]: raise RuntimeError("fresh campaign did not report Campaign started")
        if not state["round_started"]:
            send("start",60)
        if not state["round_started"]: raise RuntimeError("fresh campaign did not reach a real round")
        pump(10); send("campaigninfo",3); send("end",25)

    p1=a.out/"create.log"
    create_state,create_receipts=run_server(server,p1,create)
    save=find_save(a.save_name,server)
    save_receipt=None
    if save and save.exists():
        save_receipt={"path":str(save),"size":save.stat().st_size,"sha256":sha256(save),"mtime_ns":save.stat().st_mtime_ns}

    def reload(c,pump,send,state,receipts):
        send("sub Dugong",2); send("gamemode 3",2)
        receipts.append("> <campaign setup: n>"); c.sendline("n"); pump(2)
        receipts.append("> <campaign save index: 0>"); c.sendline("0")
        pump(45,until=lambda s:s["campaign_loaded"])
        if not state["campaign_loaded"]: raise RuntimeError("second process did not report Campaign loaded")
        send("campaigninfo",3)
        if not state["round_started"]: send("start",65)
        if not state["round_started"]: raise RuntimeError("reloaded campaign did not enter a real round")
        pump(10)

    p2=a.out/"reload.log"
    reload_state,reload_receipts=run_server(server,p2,reload) if save_receipt else (
        {"server_started":False,"campaign_started":False,"campaign_loaded":False,"round_started":False,"probe_error":"save file missing"},
        []
    )

    all_lines=[]
    for p in (p1,p2):
        if p.exists(): all_lines += p.read_text(encoding="utf-8",errors="ignore").splitlines()
    hard=[x for x in all_lines if HARD_RX.search(x)]
    cmd_errors=[x for x in all_lines if CMD_RX.search(x)]
    campaign_lines=[x for x in all_lines if re.search(r"Campaign (?:started|loaded)!|campaigninfo|location|level seed|Selected sub:|Saving|Saved",x,re.I)]
    order=a.order_file.read_text(encoding="utf-8").splitlines()
    cfg=server/"config_player.xml"
    rec={
        "schema":"qyz.hostile.candidate-g5.v1",
        "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "candidate":a.candidate,
        "game_target":"1.15.34.1",
        "load_order":order,
        "config_sha256":sha256(cfg) if cfg.exists() else None,
        "create":create_state,
        "reload":reload_state,
        "create_receipts":create_receipts,
        "reload_receipts":reload_receipts,
        "save":save_receipt,
        "hard_errors":hard,
        "command_errors":cmd_errors,
        "campaign_receipts":campaign_lines[-200:],
        "tail":all_lines[-1400:],
    }
    rec["pass"]=all([
        create_state["server_started"],create_state["campaign_started"],create_state["round_started"],
        save_receipt is not None and save_receipt["size"]>0,
        reload_state["server_started"],reload_state["campaign_loaded"],reload_state["round_started"],
        not create_state["probe_error"],not reload_state["probe_error"],not hard,not cmd_errors,
        "Selected sub: Dugong" in create_receipts and "Selected sub: Dugong" in reload_receipts,
    ])
    (a.out/"RESULT.json").write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in rec.items() if k!="tail"},ensure_ascii=False,indent=2))
    if not rec["pass"]: raise SystemExit(2)

if __name__=="__main__":
    main()
