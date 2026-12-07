#!/usr/bin/env python3
import argparse,datetime,hashlib,json,pathlib,pexpect,re,signal,time,xml.etree.ElementTree as ET

def semantic_profile_sha256(path):
    r=ET.parse(path).getroot()
    payload={"root":{"tag":r.tag.split("}")[-1],"attrs":sorted(r.attrib.items())},
             "entries":[{"tag":e.tag.split("}")[-1],"attrs":sorted(e.attrib.items())} for e in list(r)]}
    return hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--server-dir",required=True,type=pathlib.Path)
    ap.add_argument("--profile",required=True,type=pathlib.Path)
    ap.add_argument("--subs-json",required=True,type=pathlib.Path)
    ap.add_argument("--outdir",required=True,type=pathlib.Path)
    ap.add_argument("--logdir",default="/tmp",type=pathlib.Path)
    ap.add_argument("--round-seconds",type=int,default=45)
    a=ap.parse_args()
    subs=json.loads(a.subs_json.read_text(encoding="utf-8"))
    results=[];a.outdir.mkdir(parents=True,exist_ok=True);a.logdir.mkdir(parents=True,exist_ok=True)
    for idx,name in enumerate(subs,1):
        log=a.logdir/f"fleet_vessel_{idx:02d}.log";started=False;cursor_queries=0;probe_error=None
        with log.open("w",encoding="utf-8") as lf:
            c=pexpect.spawn(str(a.server_dir/"DedicatedServer"),cwd=str(a.server_dir),encoding="utf-8",codec_errors="replace",timeout=5)
            c.logfile=lf
            def pump(seconds,wait_for_start=False):
                nonlocal started,cursor_queries
                deadline=time.monotonic()+seconds
                while time.monotonic()<deadline:
                    try:i=c.expect([r"\x1b\[6n",r"Server started",pexpect.EOF,pexpect.TIMEOUT],timeout=min(1.0,max(.05,deadline-time.monotonic())))
                    except Exception:continue
                    if i==0:cursor_queries+=1;c.send("\x1b[1;1R")
                    elif i==1:
                        started=True
                        if wait_for_start:return True
                    elif i==2:return False
                return started if wait_for_start else True
            try:
                if not pump(100,True):probe_error="server did not reach started state"
                else:
                    c.sendline("sub "+name);pump(3)
                    c.sendline('sub "'+name.replace('"','\\"')+'"');pump(3)
                    c.sendline("start");pump(a.round_seconds)
            except Exception as e:probe_error=repr(e)
            finally:
                try:c.sendcontrol("c");pump(2);c.close(force=True)
                except Exception:
                    try:c.kill(signal.SIGKILL)
                    except Exception:pass
        lines=log.read_text(errors="ignore").splitlines()
        selected=[x for x in lines if "Selected sub:" in x]
        selected_exact=any(re.search(r"Selected sub:\s*"+re.escape(name)+r"(?:\s|$)",x,re.I) for x in selected)
        round_signals=[x for x in lines if re.search(r"(round started|starting (?:a )?round|loading.*level|game started)",x,re.I)]
        hard=[x for x in lines if re.search(r"\berror\s+CS\d{4}\b|Compilation failed for assembly|Package Error:|assembly compilation failed|Unhandled Exception|Fatal Error|failed to load content|could not load content|duplicate identifier",x,re.I)]
        rejected=[x for x in lines if re.search(r"Failed to start a new round",x,re.I)]
        rec={"submarine":name,"pass":bool(started and selected_exact and round_signals and not probe_error and not hard and not rejected),
             "server_started":started,"selected_exact":selected_exact,"selected_lines":selected[-8:],
             "round_signals":round_signals[-20:],"probe_error":probe_error,"hard_errors":hard[-30:],
             "start_rejections":rejected[-20:],"terminal_cursor_queries_answered":cursor_queries,"log_tail":lines[-500:]}
        results.append(rec);print(json.dumps({k:v for k,v in rec.items() if k!="log_tail"},ensure_ascii=False))
        time.sleep(2)
    summary={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
             "profile":str(a.profile),"profile_sha256":semantic_profile_sha256(a.profile),
             "results":[{k:v for k,v in x.items() if k!="log_tail"} for x in results]}
    summary["pass"]=len(results)==len(subs) and all(x["pass"] for x in results)
    (a.outdir/"RESULT.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    for i,x in enumerate(results,1):(a.outdir/f"{i:02d}.json").write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding="utf-8")
    raise SystemExit(0 if summary["pass"] else 2)
if __name__=="__main__": main()
