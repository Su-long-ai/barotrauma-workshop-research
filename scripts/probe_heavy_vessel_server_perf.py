#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, os, pathlib, re, statistics, subprocess, sys, threading, time
import psutil
from winpty import PtyProcess

ANSI_RE=re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
def strip_ansi(s:str)->str:
    return ANSI_RE.sub("",s)

def pct(vals,q):
    if not vals: return None
    s=sorted(vals); i=(len(s)-1)*q; lo=int(i); hi=min(lo+1,len(s)-1); f=i-lo
    return s[lo]*(1-f)+s[hi]*f

def run_case(root:pathlib.Path, submarine:str, save_name:str, warmup:float, duration:float, interval:float, primary_command:str="showseed", primary_pattern:str=r"Level seed:", fallback_command:str|None=None, fallback_pattern:str|None=None):
    if fallback_command is None: fallback_command = "campaigninfo" if primary_command.lower() != "campaigninfo" else "showseed"
    if fallback_pattern is None: fallback_pattern = r"CAMPAIGN STATUS" if fallback_command.lower() == "campaigninfo" else r"Level seed:"
    p=PtyProcess.spawn(str(root/"DedicatedServer.exe"),cwd=str(root),dimensions=(220,90))
    proc=psutil.Process(p.pid); buf=[]; lock=threading.Lock(); stop=False
    def reader():
        while not stop and p.isalive():
            try:
                s=p.read(8192)
                if s:
                    with lock: buf.append(s)
            except Exception: break
    threading.Thread(target=reader,daemon=True).start()
    def snap():
        with lock: return "".join(buf)
    def wait(rx,timeout=60,start=0):
        r=re.compile(rx,re.I); end=time.perf_counter()+timeout
        while time.perf_counter()<end and p.isalive():
            if r.search(snap()[start:]): return True
            time.sleep(.005)
        return bool(r.search(snap()[start:]))
    def write(cmd):
        with lock: buf.append("\n>>> "+cmd+"\n")
        p.write(cmd+"\r\n")
    server_started=wait(r"Server started",180)
    round_started=False
    if server_started:
        write('sub "'+submarine.replace('"','\\\"')+'"'); time.sleep(1.0)
        write("gamemode campaign"); time.sleep(.6)
        wait(r"Do you want to start a new campaign",10); write("y"); time.sleep(.4)
        wait(r"Enter a save name",10); write(save_name); time.sleep(.8)
        st=len(snap()); round_started=wait(r"Round started\.",120,st)
    if round_started: time.sleep(warmup)
    measure_mark=len(snap())
    lat=[]; timeouts=0; liveness_lat=[]; fallback_successes=0; double_timeouts=0; samples=[]; measure_start=time.perf_counter()
    while round_started and time.perf_counter()-measure_start<duration:
        loop=time.perf_counter(); st=len(snap()); t0=time.perf_counter(); write(primary_command)
        ok=wait(primary_pattern,1.5,st)
        dt=(time.perf_counter()-t0)*1000.0
        fallback_ok=False; fallback_dt=None
        if ok:
            lat.append(dt); liveness_lat.append(dt)
        else:
            timeouts+=1
            # showseed has historically stopped emitting after a while on otherwise-live rounds.
            # Distinguish command-specific silence from an actually unresponsive server by asking
            # for campaign status within the same nominal 2 s probe slot.
            fst=len(snap()); ft0=time.perf_counter(); write(fallback_command)
            fallback_ok=wait(fallback_pattern,0.35,fst)
            fallback_dt=(time.perf_counter()-ft0)*1000.0
            if fallback_ok:
                fallback_successes+=1; liveness_lat.append(fallback_dt)
            else:
                double_timeouts+=1
        try:
            mi=proc.memory_info(); ct=sum(proc.cpu_times()[:2])
            samples.append({"elapsed_s":time.perf_counter()-measure_start,"rtt_ms":dt if ok else None,
                            "fallback_campaigninfo_ok":fallback_ok,
                            "fallback_campaigninfo_rtt_ms":fallback_dt if fallback_ok else None,
                            "rss":mi.rss,"vms":mi.vms,"threads":proc.num_threads(),
                            "handles":proc.num_handles(),"cpu_time":ct})
        except Exception: pass
        time.sleep(max(0.0,interval-(time.perf_counter()-loop)))
    measured=time.perf_counter()-measure_start
    text=snap()
    try:
        if p.isalive(): write("exit"); time.sleep(.5)
    except Exception: pass
    stop=True
    try:
        if p.isalive(): p.terminate(force=True)
    except Exception: pass
    clean_text=strip_ansi(text)
    lines=clean_text.splitlines()
    hard=[x for x in lines if re.search(r"Unhandled Exception|Fatal Error|error in content package|failed to load content|could not load content|Compilation failed|error CS\d{4}|LuaCs.*(?:error|exception)|Lua error|attempt to (?:index|call|concatenate|perform)",x,re.I)]
    measured_text=strip_ansi(snap()[measure_mark:]) if round_started else ""
    slow=[x for x in measured_text.splitlines() if re.search(r"Running slowly \(\d+ updates/s\)!",x,re.I)]
    dtvn_cn_markers=[x for x in lines if "[QYZ DTVN CN]" in x]
    selected=[x for x in lines if "Selected sub:" in x]
    prefix=(re.match(r"^[\x00-\x7f]+",submarine).group(0).rstrip() if re.match(r"^[\x00-\x7f]+",submarine) else "")
    selected_match=any(submarine.lower() in x.lower() for x in selected) or bool(prefix and any(("Selected sub: "+prefix).lower() in x.lower() for x in selected))
    identity=selected_match
    observed_game_version=None
    # Save inspection is stronger for non-ASCII names and is also the runtime
    # version authority: it records the version written by the actual server.
    localappdata=os.environ.get("LOCALAPPDATA")
    if localappdata:
        try:
            save_dir=pathlib.Path(localappdata)/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"
            saves=sorted(save_dir.glob(save_name+"*.save"),key=lambda x:x.stat().st_mtime,reverse=True)
            if saves:
                insp=pathlib.Path(__file__).with_name("inspect_barotrauma_save.py")
                out=saves[0].with_suffix(".sp1.inspect.json")
                cp=subprocess.run([sys.executable,str(insp),str(saves[0]),"--out",str(out)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace")
                if cp.returncode==0 and out.exists():
                    inspected=json.loads(out.read_text(encoding="utf-8"))
                    got=inspected.get("submarine","")
                    identity = identity or got==submarine
                    observed_game_version=(inspected.get("root_attrib") or {}).get("version")
        except Exception: pass
    resp={
        "successful_probes":len(lat),"timeouts":timeouts,
        "p50_ms":pct(lat,.50),"p95_ms":pct(lat,.95),"p99_ms":pct(lat,.99),
        "max_ms":max(lat) if lat else None,
        "over_50ms":sum(x>50 for x in lat),"over_100ms":sum(x>100 for x in lat),
        "over_250ms":sum(x>250 for x in lat),
    }
    liveness={
        "successful_probes":len(liveness_lat),
        "primary_successes":len(lat),
        "fallback_successes":fallback_successes,
        "double_timeouts":double_timeouts,
        "p50_ms":pct(liveness_lat,.50),"p95_ms":pct(liveness_lat,.95),"p99_ms":pct(liveness_lat,.99),
        "max_ms":max(liveness_lat) if liveness_lat else None,
        "over_250ms":sum(x>250 for x in liveness_lat),
    }
    return {"submarine":submarine,"server_started":server_started,"round_started":round_started,
            "identity_confirmed":identity,"observed_game_version":observed_game_version,
            "warmup_seconds":warmup,"measured_seconds":measured,
            "probe_interval_seconds":interval,"primary_probe_command":primary_command,"primary_probe_pattern":primary_pattern,"responsiveness":resp,"liveness":liveness,
            "native_slow_warning_count":len(slow),"native_slow_warnings":slow[-50:],
            "hard_errors":hard[-200:],"dtvn_cn_markers":dtvn_cn_markers[-50:],"samples":samples}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--server",type=pathlib.Path,required=True)
    ap.add_argument("--out",type=pathlib.Path,required=True)
    ap.add_argument("--composition",required=True)
    ap.add_argument("--reference",default="Bastion F 1.06")
    ap.add_argument("--candidate",required=True)
    ap.add_argument("--game-version")
    ap.add_argument("--warmup",type=float,default=15.0)
    ap.add_argument("--seconds",type=float,default=120.0)
    ap.add_argument("--interval",type=float,default=2.0)
    a=ap.parse_args()
    game_version=a.game_version
    if not game_version:
        target=pathlib.Path(__file__).resolve().parents[1]/"docs/governance/PRODUCT_TARGET.json"
        game_version=json.loads(target.read_text(encoding="utf-8"))["game_version"]
    ref=run_case(a.server,a.reference,"qyz-sp1-reference",a.warmup,a.seconds,a.interval)
    cand=run_case(a.server,a.candidate,"qyz-sp1-candidate",a.warmup,a.seconds,a.interval)
    doc={"schema":"qyz.performance.server-sp1-heavy-vessel.v1","composition_sha256":a.composition,
         "game_version":game_version,"reference":ref,"candidate":cand}
    # Use the same constants as the independent validator; the validator remains authoritative.
    import validate_heavy_vessel_perf_receipt as v
    provisional=dict(doc); provisional["pass"]=True
    verdict=v.validate_document(provisional,a.composition,a.candidate,game_version)
    doc["pass"]=not verdict["errors"]; doc["validation"]=verdict
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    compact={
        "schema":doc["schema"],"composition_sha256":doc["composition_sha256"],"game_version":doc["game_version"],
        "pass":doc["pass"],"errors":verdict["errors"],
        "reference":{k:v for k,v in ref.items() if k not in {"samples","native_slow_warnings"}},
        "candidate":{k:v for k,v in cand.items() if k not in {"samples","native_slow_warnings"}},
    }
    print(json.dumps(compact,ensure_ascii=True,indent=2))
    return 0 if doc["pass"] else 2
if __name__=="__main__": sys.exit(main())
