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
    profile_text=a.profile.read_text(encoding="utf-8",errors="ignore")
    fleet_cn_expected={}
    fleet_cn_validation=pathlib.Path("global_compat/generated_support/QYZ_Fleet_NEXT_CN_Runtime_1.1/VALIDATION.json")
    if "QYZ Fleet NEXT CN Runtime 1.1" in profile_text and fleet_cn_validation.exists():
        fleet_cn_expected={str(k):int(v) for k,v in json.loads(fleet_cn_validation.read_text(encoding="utf-8")).get("targets",{}).items()}
    pisces_expected=0
    pisces_validation=pathlib.Path("global_compat/generated_support/QYZ_Constellation_Pisces_CN_Runtime_1.0/VALIDATION.json")
    if "QYZ Constellation Pisces CN Runtime 1.0" in profile_text and pisces_validation.exists():
        pv=json.loads(pisces_validation.read_text(encoding="utf-8"))
        pisces_expected=len(pv.get("mappings",{})) if isinstance(pv.get("mappings"),dict) else 4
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
        missing_item_prefab_errors=[x for x in lines if re.search(r'Error loading item - item prefab .*identifier "[^"]+"\) not found\.',x,re.I)]
        missing_item_prefab_ids=[]
        for x in missing_item_prefab_errors:
            m=re.search(r'identifier "([^"]+)"',x,re.I)
            if m and m.group(1) not in missing_item_prefab_ids: missing_item_prefab_ids.append(m.group(1))
        vessel_integrity_pass=not missing_item_prefab_errors
        fleet_cn_lines=[x for x in lines if "[QYZ Fleet NEXT CN] patched "+name+" ::" in x]
        fleet_cn_sources=set()
        for x in fleet_cn_lines:
            m=re.search(r"::\s*(.*?)\s*->",x)
            if m:fleet_cn_sources.add(m.group(1))
        fleet_cn_expected_count=int(fleet_cn_expected.get(name,0))
        fleet_cn_pass=(fleet_cn_expected_count==0 or len(fleet_cn_sources)>=fleet_cn_expected_count)
        pisces_counts=[]
        if name=="双鱼座~Pisces" and pisces_expected:
            for x in lines:
                m=re.search(r"\[QYZ Fleet CN\]\[3724580862\] patched CircuitBoxLabel count=(\d+)",x)
                if m:pisces_counts.append(int(m.group(1)))
        pisces_cn_pass=(not (name=="双鱼座~Pisces" and pisces_expected) or (pisces_counts and max(pisces_counts)>=pisces_expected))
        cn_runtime_pass=bool(fleet_cn_pass and pisces_cn_pass)
        rec={"submarine":name,"pass":bool(started and selected_exact and round_signals and not probe_error and not hard and not rejected and vessel_integrity_pass and cn_runtime_pass),
             "server_started":started,"selected_exact":selected_exact,"selected_lines":selected[-8:],
             "vessel_integrity_pass":vessel_integrity_pass,
             "missing_item_prefab_errors":missing_item_prefab_errors[-300:],
             "missing_item_prefab_ids":missing_item_prefab_ids,
             "round_signals":round_signals[-20:],"probe_error":probe_error,"hard_errors":hard[-30:],
             "start_rejections":rejected[-20:],"terminal_cursor_queries_answered":cursor_queries,
             "fleet_cn_expected_count":fleet_cn_expected_count,
             "fleet_cn_unique_sources":sorted(fleet_cn_sources),
             "fleet_cn_patch_line_count":len(fleet_cn_lines),
             "pisces_cn_expected_count":pisces_expected if name=="双鱼座~Pisces" else 0,
             "pisces_cn_observed_counts":pisces_counts,
             "cn_runtime_pass":cn_runtime_pass,
             "log_tail":lines[-500:]}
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
