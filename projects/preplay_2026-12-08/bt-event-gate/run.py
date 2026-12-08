"""B0 and stock BT — native lifecycle first; instrumented event probe second."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
import time
from xml.etree import ElementTree as ET

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/"scripts"))
import preplay_exact_server as base
from static import BT, PRODUCTION, scan, sha, wire_target

B0_SHA="3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad"
B0_PATH=Path("release/steam-ready-v1/profiles/QYZ_ONE_CLICK_PREPLAY_EXPANDED_B0_V1.xml")
EXPECTED_B0="60890d66644d370dc6e7962201cbc01f460b893e"
EXPECTED_BT_MOD="1.0.282"
EXPECTED_BT_MANIFEST="3944394b418542b6ce805ce50d9e735cec468b5b96f79cd661792be591e5d7db"
EXPECTED_BT_EVENTS="289ce8313d0e6f81773240f3acb15d7ea2357949a42b0089c848892b677694cf"
HARD_BT=re.compile(r"failed to find config file for species|failed to create character.*matching prefab not found|Error in MonsterEvent: failed to spawn",re.I)
GAME_SEED="QYZ-FLEETPAIR-01"
SAMPLE_SEEDS=("QYZ-BT-ABYSS1","QYZ-BT-ABYSS2")
GAME_VESSEL="Bastion F 1.06"
MOD_DIR="__qyz_bt_event_trace_only"
TIME_PASSIVE=35
TIME_FORCE=24

def load_plan(suite):
    raw=subprocess.check_output(["git","cat-file","blob","HEAD:"+B0_PATH.as_posix()])
    if base.digest(raw)!=B0_SHA: raise ValueError("frozen B0 drift")
    rows, _, proof=base.profile(B0_PATH,raw)
    if any(x.get("id")==BT for k,x in rows): raise ValueError("stock BT unexpectedly installed in B0")
    if suite=="stock":
        i=next(i for i, (_,x) in enumerate(rows) if x.get("id")=="2559634234")
        # Same relative order as the archived rich path: BT just above LuaCs.
        rows.insert(i,("Workshop",{"id":BT,"name":"Barotraumatic"}))
    ids=[x["id"] for k,x in rows if k=="Workshop"]
    proof["test_active_order_sha256"]=base.digest(json.dumps(rows,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode())
    return rows,ids,proof

def boundary(paths):
    if os.environ.get("GITHUB_ACTIONS")!="true" or os.environ.get("RUNNER_OS") not in {"Windows","Linux"}:
        raise ValueError("real engine execution restricted to disposable GitHub runner")
    root=Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    for p in paths:
        if p.resolve()==root or not p.resolve().is_relative_to(root):
            raise ValueError("expected exclusive subdirectory of runner")

def record_native(server,out,proof):
    if os.environ["RUNNER_OS"]!="Windows":
        return {"status":"NOT_RUN","reason":"Windows-only same-save dual-process harness; Linux event proof separate"}
    lifecycle={"status":"FAIL","fresh":{},"reload":{}}
    old=base.HARD
    base.HARD=re.compile(old.pattern+"|"+HARD_BT.pattern,re.I)
    try:
        f=base.run_server(server,out,GAME_VESSEL,lifecycle["fresh"],campaign_seed=GAME_SEED)
        if not f or base.file_receipt(f)!=lifecycle["fresh"]["fresh_campaign_save_receipts"][0]:
            raise ValueError("original save not bound")
        before=base.file_receipt(f)
        lifecycle["first_process_save"]=before
        base.run_server(server,out,GAME_VESSEL,lifecycle["reload"],reload_save={**before,"verified_path":str(f.resolve())})
        lifecycle["status"]="PASS"
    except (ValueError,OSError,RuntimeError,TypeError) as exc:
        lifecycle["failure"]=str(exc)
    finally: base.HARD=old
    return lifecycle

def install_probe(server):
    d=server/"LocalMods"/MOD_DIR
    lua="Lua/Autorun/bt_event_observer.lua"
    (d/lua).parent.mkdir(parents=True)
    shutil.copyfile(HERE/"observer.lua",d/lua)
    (d/"filelist.xml").write_text(f'<contentpackage name="QYZ BT event observation fixture" modversion="1.0.0" corepackage="False" gameversion="1.15.34.1"><Other file="%ModDir%/{lua}" /></contentpackage>',"utf-8")
    file=server/"config_player.xml"
    x=ET.parse(file); rr=x.find("contentpackages/regularpackages")
    ET.SubElement(rr,"package",{"path":f"LocalMods/{MOD_DIR}/filelist.xml","enabled":"true"})
    x.write(file,encoding="utf-8",xml_declaration=True)
    return {"observer_sha256":sha(d/lua),"observer_manifest_sha256":sha(d/"filelist.xml"),"instrumented_config_sha256":sha(file)}

def pt(server,home,steamcmd):
    env={k:v for k,v in os.environ.items() if not k.startswith(("GITHUB_","ACTIONS_"))}
    for k in ("APPDATA","LOCALAPPDATA","HOME","XDG_DATA_HOME","XDG_CONFIG_HOME"):
        p=home/k.lower()
        p.mkdir(parents=True)
        env[k]=str(p)
    if os.environ["RUNNER_OS"]=="Windows":
        from winpty import PtyProcess
        p=PtyProcess.spawn(str(server/"DedicatedServer.exe"),cwd=str(server),env=env,dimensions=(90,210))
        return p,lambda:p.read(4096),lambda line:p.write(line+"\r\n"),lambda:p.terminate(force=True)
    import pexpect
    sdk=Path(env["HOME"])/".steam/sdk64"
    sdk.mkdir(parents=True)
    client=next((q for q in (server/"linux64/steamclient.so",steamcmd/"linux64/steamclient.so") if q.is_file()),None)
    if client is not None:
        shutil.copyfile(client,sdk/"steamclient.so")
        env["LD_LIBRARY_PATH"]=str(sdk)+(os.pathsep+env["LD_LIBRARY_PATH"] if env.get("LD_LIBRARY_PATH") else "")
    p=pexpect.spawn(str(server/"DedicatedServer"),cwd=str(server),env=env,dimensions=(90,210),encoding="utf-8",codec_errors="replace",timeout=1.0)
    write_lock=threading.Lock()
    terminal_state={"tail":"","replies":0}
    def get():
        try:
            data=p.read_nonblocking(4096,timeout=1.0)
            count,terminal_state["tail"]=cursor_queries(terminal_state["tail"],data)
            if count:
                with write_lock: p.send("\x1b[1;1R"*count)
                terminal_state["replies"]+=count
            return data
        except pexpect.TIMEOUT:return ""
        except pexpect.EOF:raise EOFError
    def command(line):
        with write_lock:p.sendline(line)
    p.qyz_terminal_state=terminal_state
    return p,get,command,lambda:p.terminate(force=True)

def cursor_queries(tail,data):
    """Linux ConPTY equivalent: service cursor-position requests even over chunk boundaries."""
    marker="\x1b[6n"
    combined=tail+data
    hits=combined.count(marker)
    remainder=combined.rsplit(marker,1)[-1]
    pending=next((marker[:k] for k in range(len(marker)-1,0,-1) if remainder.endswith(marker[:k])),"")
    return hits,pending

def parse_trace(text):
    rows={}; errs=[]; arm=[]; registry={}; force=[]
    for orig in text.splitlines():
        if "QYZBT|" not in orig: continue
        raw=orig.split("QYZBT|",1)[1].strip().split("|")
        kind,*a=raw
        if kind=="ERROR": errs.append(a)
        if kind=="ARMED" and len(a)==1: arm.append(a[0])
        if kind=="FORCE_RESULT" and len(a)==3: force.append({"event_id":a[0],"status":a[1],"count":int(a[2]) if a[2].isdigit() else None})
        if kind=="REGISTRY" and len(a)==4:
            registry[a[0]]={"available":a[1]=="present","effective_species":a[2],"effective_source_path":a[3]}
        if kind=="EVENT" and len(a) in (9,10):
            serial,phase,ident,species,package,path,parent,minn,maxx=a[:9]
            index=a[9] if len(a)==10 else "-"
            if not serial.isdigit():continue
            rows[serial]={"serial":int(serial),"phase":phase,"event_id":ident,"species_requested":species,
                          "effective_package":package,"source_path":path,"parent_event_set":parent,
                          "native_min":minn,"native_max":maxx,"xml_index":index,"created":{},"released":{},"active":{}}
        if kind=="INITCOUNT" and len(a)==2 and a[0] in rows:
            rows[a[0]]["native_init_count"]=int(a[1]) if a[1].isdigit() else None
        if kind in {"CREATED","RELEASED","ACTIVE"} and len(a)==6 and a[0] in rows:
            serial,phase,ident,cid,species,at=a
            row=rows[serial]
            if phase==row["phase"] and ident==row["event_id"] and cid.isdigit():
                row[kind.lower()][cid]={"species":species, "sample":at}
    return {"event_instances":list(rows.values()),"observer_errors":errs,"force_armed":arm,"native_target_registry":registry,"force_results":force}

def run_events(server,out,stock,targets,steamcmd):
    p,read,send_native,kill=pt(server,out/"process-scratch",steamcmd)
    stop=threading.Event(); mutex=threading.Lock(); chunks=[]
    raw=out/"event-console.log"
    def pump():
        with raw.open("w",encoding="utf-8",errors="replace",newline="") as f:
            while not stop.is_set():
                try: data=read()
                except (EOFError,OSError): break
                if data:
                    with mutex: chunks.append(data)
                    f.write(data);f.flush()
                elif not p.isalive(): break
                else: time.sleep(.05)
    th=threading.Thread(target=pump,daemon=True);th.start()
    report={"status":"FAIL","suite":stock,"commands":[],"rounds":[]}
    def log():
        with mutex: return base.terminal_text("".join(chunks))
    def push(s):
        report["commands"].append(s)
        send_native(s)
    def wait(fn,sec,offset=0):
        until=time.monotonic()+sec
        while time.monotonic()<until:
            visible=log()[offset:]
            if fn(visible):return visible
            if not p.isalive():break
            time.sleep(.25)
        return ""
    try:
        # The pinned Windows harness needed a benign early console wake under ConPTY.
        if os.environ["RUNNER_OS"]=="Windows":
            for _ in range(2):
                time.sleep(8)
                if p.isalive() and "Server started" not in log():
                    push("gameversion")
        if not wait(lambda t:base.report_signals(t)["server_started"],165): raise ValueError("event runner startup not observed")
        report["observer_ready"]=bool(wait(lambda t:"QYZBT|READY|natural" in t,15))
        if not report["observer_ready"]: raise ValueError("event observer did not initialize")
        push("enablecheats");time.sleep(1)
        reg_at=len(log());push("lua QYZBT.registry()")
        reading=wait(lambda t:"QYZBT|REGISTRY_DONE|" in t,12,reg_at)
        report["native_target_registry"]=parse_trace(reading)["native_target_registry"]
        push("sub "+GAME_VESSEL);time.sleep(1)
        push("gamemode 1");time.sleep(1)
        for seed in SAMPLE_SEEDS:
            push("seed "+seed);time.sleep(1)
            push("mission Monster");time.sleep(1)
            offset=len(log());push("start")
            section=wait(lambda t: bool(base.ROUND.search(t)),135,offset)
            if not section:raise ValueError("no true mission round")
            if not re.search(r"^\s*Submarine:\s*Bastion F 1\.06\s*$",section,re.M):
                raise ValueError("reported mission ship different from requested Bastion")
            seeds=re.findall(r"^\s*Level seed:\s*([^\r\n]+)",section,re.M)
            time.sleep(TIME_PASSIVE)
            cutoff=len(log())
            row={"requested_seed":seed,"engine_level_seeds":[s.strip() for s in seeds],
                 "actual_submarine":GAME_VESSEL,"natural_window_seconds":TIME_PASSIVE,
                 "natural":parse_trace(log()[offset:cutoff]),"force_windows":[]}
            report["rounds"].append(row)
            for x in targets:
                if x.get("purpose")=="vanilla_native_positive_control" and seed!=SAMPLE_SEEDS[0]: continue
                id_=x["native_identifier"]
                if not re.fullmatch(r"[A-Za-z0-9_./\\ :+\-\[\]]{1,160}",id_):
                    raise ValueError("unverified native event identifier format")
                raw_path=x["source_file"].replace("\\","/").casefold().removeprefix("localmods/")
                if not re.fullmatch(r"[a-z0-9_./ -]{1,200}",raw_path): raise ValueError("event source path not safe")
                digits=",".join(map(str,x["xml_index"]))
                species=x["source_species"]
                if not re.fullmatch(r"[a-z0-9_]+",species): raise ValueError("event species not safe")
                start=len(log())
                push(f'lua QYZBT.force([[{id_}]],[[{raw_path}]],[[{digits}]],[[{species}]])')
                native=wait(lambda t:"QYZBT|FORCE_RESULT|" in t,20,start)
                if native and "|ACTIVATED|1" in native: time.sleep(TIME_FORCE)
                push("lua QYZBT.done()")
                part=wait(lambda t:"QYZBT|DONE|force" in t,8,start)
                plus=parse_trace(part)
                matches=[e for e in plus["event_instances"] if e["phase"]=="forced" and e["event_id"].casefold()==id_.casefold()
                         and e["species_requested"]==species and e["xml_index"]==digits and e["source_path"].casefold()==raw_path]
                row["force_windows"].append({"exact_source":x,"force_results":plus["force_results"],"source_instances":matches,
                    "other_events":[e for e in plus["event_instances"] if e not in matches],
                    "bad_target_messages":[l.strip() for l in part.splitlines() if HARD_BT.search(l)],
                    "observer_errors":plus["observer_errors"],"force_window_seconds":TIME_FORCE})
            close_at=len(log());push("endgame")
            if not wait(lambda t:"Ending the round" in t,40,close_at):raise ValueError("mission did not confirm ending")
            time.sleep(10)
        push("exit")
        p_exit=time.monotonic()+35
        while p.isalive() and time.monotonic()<p_exit:time.sleep(.25)
        report["normal_exit"]=not p.isalive() and p.exitstatus==0
        if not report["normal_exit"]:raise ValueError("event runner did not exit normally")
        report["status"]="OBSERVATIONS_RECORDED"
    except (ValueError,TypeError,OSError,RuntimeError) as exc:
        report["failure"]=str(exc)
    finally:
        stop.set()
        if p.isalive():
            try:kill()
            except OSError as ex: report["disposable_cleanup_note"]=str(ex)
        th.join(timeout=5)
        terminal=log()
        if hasattr(p,"qyz_terminal_state"):
            report["linux_terminal_cursor_answers"]=p.qyz_terminal_state["replies"]
        report["runtime"] = base.report_signals(terminal)
        report["native_monster_errors"]=[s.strip() for s in terminal.splitlines() if HARD_BT.search(s)][:100]
        report["observer_errors_all"]=parse_trace(terminal)["observer_errors"]
    return report

def main():
    a=argparse.ArgumentParser()
    a.add_argument("step",choices=["plan","run"])
    a.add_argument("--suite",choices=["baseline","stock"],required=True)
    a.add_argument("--out",type=Path,required=True)
    for name in ("server","library","steamcmd"):a.add_argument("--"+name,type=Path)
    args=a.parse_args()
    rows,ids,proof=load_plan(args.suite)
    proof.update({"suite":args.suite,"frozen_source":EXPECTED_B0,"checked_out_sha":subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                  "run_id":os.environ.get("GITHUB_RUN_ID"),"runner":os.environ.get("RUNNER_OS"),
                  "scope":"ISOLATED_PUBLIC_MODS; not distribution, tracked profile, or customer game"})
    args.out.mkdir(parents=True,exist_ok=True)
    if args.step=="plan":
        (args.out/"workshop_ids.txt").write_text("\n".join(ids)+"\n",encoding="ascii")
        base.save(args.out,"bt-plan.json",proof)
        return 0
    try:
        boundary([args.out,args.server,args.library,args.steamcmd])
        base.materialize(args.server,args.library,args.steamcmd,rows,proof)
        files,inventory=base.package_payloads(args.server,proof)
        proof["package_payload_fingerprints"]=files
        receipts=[]
        for e in [*proof["normalized_load_order"],{"materialized_config_entry":"Content/ContentPackages/Vanilla.xml","workshop_id":"Vanilla"}]:
            p=args.server/e["materialized_config_entry"]
            receipts.append(scan(args.server,p,e.get("workshop_id") or e.get("profile_name","?")))
        proof["active_registered_character_scan"]=receipts
        calibration=next(r for r in receipts if r["identity"]=="Vanilla")["vanilla_control_candidates"]
        targets=[]
        if calibration:
            calibrator=next((r for r in calibration if r["source_species"]=="crawler"),calibration[0])
            targets.append({**calibrator,"purpose":"vanilla_native_positive_control"})
        if args.suite=="stock":
            exact=next(r for r in proof["normalized_load_order"] if r["workshop_id"]==BT)
            locked=next(r for r in receipts if r["identity"]==BT)
            if (exact["declared_mod_version"]!=EXPECTED_BT_MOD or exact["manifest_workshop_id"]!=BT
                    or exact["filelist_sha256"]!=EXPECTED_BT_MANIFEST
                    or locked.get("production_event_file_sha256")!=EXPECTED_BT_EVENTS):
                raise ValueError("stock source identity or production registration drift")
            exact_counts={k:sum(1 for r in locked["production_events"] if r["source_species"]==k)
                          for k in ("watcherold","charybdisdol")}
            if exact_counts!={"watcherold":15,"charybdisdol":1}:
                raise ValueError("stock production occurrence count drift")
            proof["original_production_reference_counts"]=exact_counts
            for species in ("watcherold","charybdisdol"):
                t=wire_target(locked["production_events"],species)
                if not t:raise ValueError("production event source drift for "+species)
                targets.append(t)
        proof["selected_native_event_sources"]=targets
        proof["unmodified_campaign_lifecycle"]=record_native(args.server,args.out,proof)
        proof["fixture"]=install_probe(args.server)
        proof["instrumented_mission"]=run_events(args.server,args.out,args.suite,targets,args.steamcmd)
        proof["package_source_drift_after_experiment"]=[str(p.relative_to(args.server)) for p,h in inventory if not p.is_file() or sha(p)!=h]
        proof["status"]="EVIDENCE_ONLY" if (proof["instrumented_mission"]["status"]=="OBSERVATIONS_RECORDED"
                                              and not proof["package_source_drift_after_experiment"]
                                              and not proof["instrumented_mission"]["observer_errors_all"]) else "INCOMPLETE"
    except (OSError,ValueError,KeyError,StopIteration,ET.ParseError,TypeError) as exc:
        proof["status"]="INCOMPLETE"
        proof["failure"]=str(exc)
    base.save(args.out,"bt-event-evidence.json",proof)
    print(json.dumps({"suite":args.suite,"status":proof["status"],"failure":proof.get("failure"),
                      "lifecycle_status":proof.get("unmodified_campaign_lifecycle",{}).get("status"),
                      "observer_failure":proof.get("instrumented_mission",{}).get("failure"),
                      "native_monster_errors":proof.get("instrumented_mission",{}).get("native_monster_errors")},ensure_ascii=True,indent=2))
    return 0 if proof["status"]=="EVIDENCE_ONLY" else 2
if __name__=="__main__":sys.exit(main())
