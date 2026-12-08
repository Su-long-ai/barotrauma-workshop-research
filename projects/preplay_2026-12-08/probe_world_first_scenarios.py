"""Direct scenario evidence without adding a mod, changing package bytes, or touching user state."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import time
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from preplay_exact_server import (EXPECTED, file_receipt, materialize, medical_merchant_source_check,
                                 package_payloads, profile, report_signals, terminal_text)

EXACT = "929123b9e46d14f11a54551086a0736ec0b63572875e2ddf665955ca6d9d4a7a"
PROFILE = Path("release/steam-ready-v1/profiles/QYZ_ONE_CLICK_PREPLAY_WORLD_NO_BT_V1.xml")
SEEDS = ("QYZ-A7", "QYZ-ADV-CN1", "QYZ-NW1")
COMMAND_ERROR = re.compile(r"unknown command|invalid mission|could not find [^\n]*(?:mission|human prefab)|"
                           r"matching (?:item )?prefab not found|insufficient [^\n]*spawnpoint|"
                           r"cannot spawn [^\n]*(?:NPC|character)|syntax error|ScriptRuntimeException",
                           re.I)

def npc_command(label):
    return (
        "lua local n=0; for _,c in pairs(Character.CharacterList) do if c.IsHuman then n=n+1 end end; "
        "print([[QYZ_SCEN_]]..[[" + label + "=]]..tostring(n))"
    )

WORLD_DETAILS = (
    "lua for _,s in pairs(Submarine.Loaded) do if s and s.Info then "
    "print([[QYZ_SCEN_]]..[[SUB=]]..tostring(s.Info.Name)..[[ TYPE=]]..tostring(s.Info.Type)) end end; "
    "local gm=Game.GameSession and Game.GameSession.GameMode; "
    "if gm then for _,m in pairs(gm.Missions) do "
    "print([[QYZ_SCEN_]]..[[MISSION=]]..tostring(m.Prefab.Identifier)) end end"
)

def tsm_missions(server):
    base=(server/"LocalMods/2852411866").resolve()
    manifests=ET.parse(base/"filelist.xml").getroot()
    mission_documents=[]
    for element in manifests:
        if element.tag.casefold() not in {"mission","missions"}:
            continue
        raw=element.get("file","").replace("\\","/")
        if not raw.startswith("%ModDir%/"):
            raise ValueError("unexpected non-local TSM mission file declaration")
        path=(base/raw[len("%ModDir%/"):]).resolve()
        if not path.is_relative_to(base) or not path.is_file():
            raise ValueError("invalid TSM mission file declaration")
        mission_documents.append(path)
    if not mission_documents:
        raise ValueError("the effective TSM filelist declared no Mission files")
    definitions={}
    for path in mission_documents:
        for node in ET.parse(path).getroot().iter():
            ident=next((v.casefold() for k,v in node.attrib.items() if k.casefold()=="identifier"),"")
            if re.fullmatch(r"tsmmission[\w.-]+",ident,re.ASCII):
                definitions[ident]={"path":path.relative_to(base).as_posix(),"file_sha256":file_receipt(path)["sha256"],
                                    "tag":node.tag}
    if not definitions:
        raise ValueError("no project-owned T.S.M mission identifiers in current package")
    return definitions

def run_scenarios(server, out, result, owned_missions):
    from winpty import PtyProcess
    p = PtyProcess.spawn(str(server / "DedicatedServer.exe"), cwd=str(server), dimensions=(240, 60))
    blocks = []
    closed = threading.Event()
    transcript = out / "targeted-world-scenarios.log"
    commands = out / "targeted-world-commands.txt"
    def pump():
        with transcript.open("w", encoding="utf-8", errors="replace", newline="") as handle:
            while not closed.is_set():
                try:
                    raw = p.read(4096)
                except (EOFError, OSError):
                    break
                if raw:
                    blocks.append(raw)
                    handle.write(raw)
                    handle.flush()
                elif not p.isalive():
                    break
    t = threading.Thread(target=pump, daemon=True)
    t.start()
    def log():
        return terminal_text("".join(blocks))
    def wait_until(pred, seconds, pos=0):
        until = time.monotonic() + seconds
        while time.monotonic() < until:
            s = log()
            if report_signals(s)["material_errors"] or COMMAND_ERROR.search(s):
                raise ValueError("game emitted material error; inspect original transcript")
            if pred(s[pos:]):
                return s[pos:]
            if not p.isalive():
                break
            time.sleep(.25)
        raise ValueError(f"missing targeted scenario signal after {seconds}s")
    def send(command):
        with commands.open("a", encoding="utf-8") as f:
            f.write(command+"\n")
        p.write(command+"\r\n")
    def finish():
        at=len(log())
        send("endgame")
        wait_until(lambda x: "Ending the round" in x, 35, at)
        time.sleep(10)
    try:
        time.sleep(15)
        if p.isalive() and "Server started" not in log():
            send("gameversion")
        wait_until(lambda x: report_signals(x)["server_started"], 165)
        send("enablecheats")
        time.sleep(1)
        send("sub Azimuth")
        time.sleep(2)
        send("gamemode 1")
        time.sleep(2)
        rows=result["scenarios"]
        for seed in SEEDS:
            send("seed "+seed)
            time.sleep(1.5)
            send("mission Monster")
            time.sleep(1.5)
            at=len(log())
            send("start")
            section=wait_until(lambda x: report_signals(x)["round_marker"], 125, at)
            actual_vessel=bool(re.search(r"^\s*Submarine:\s*Azimuth\s*$", section, re.M))
            if not actual_vessel:
                raise ValueError("actual round vessel was not Vanilla Azimuth")
            time.sleep(12)
            if not rows:
                at_npc=len(log())
                send(npc_command("NPC_BEFORE"))
                before=int(re.search(r"QYZ_SCEN_NPC_BEFORE=(\d+)",wait_until(lambda x: "QYZ_SCEN_NPC_BEFORE=" in x,16,at_npc))[1])
                send("spawnnpc outpostnpcs1 merchantmedical inside 2 false")
                time.sleep(3)
                at_npc=len(log())
                send(npc_command("NPC_AFTER"))
                after=int(re.search(r"QYZ_SCEN_NPC_AFTER=(\d+)",wait_until(lambda x: "QYZ_SCEN_NPC_AFTER=" in x,16,at_npc))[1])
                at_npc=len(log())
                send("lua print([[QYZ_SCEN_]]..[[NPC_PROBE_COMPLETE]])")
                wait_until(lambda x: "QYZ_SCEN_NPC_PROBE_COMPLETE" in x,16,at_npc)
                result["medical_merchant"]={"same_round_live_humans_before": before,"same_round_live_humans_after":after,
                                            "native_command": "spawnnpc outpostnpcs1 merchantmedical inside 2 false",
                                            "pass": after == before + 1}
            at_probe=len(log())
            send(WORLD_DETAILS)
            wait_until(lambda x: "QYZ_SCEN_SUB=" in x, 18, at_probe)
            time.sleep(2)
            section=log()[at:]
            subs=[x.strip() for x in re.findall(r"QYZ_SCEN_SUB=(.+)",section)]
            missions=[x.strip() for x in re.findall(r"QYZ_SCEN_MISSION=([\w.-]+)",section)]
            activated=sorted(set(k.casefold() for k in missions)&set(owned_missions))
            row={"seed":seed,"actual_vessel":actual_vessel,"true_round":True,"spawned_subs":subs,
                 "TSM_mission_instantiated":bool(activated),
                 "TSM_actual_missions":{k:owned_missions[k] for k in activated},
                 "new_wrecks_positive_localized":bool(re.search(r"\[QYZ New Wrecks CN\] patched ItemLabel count=[1-9]\d*",section)),
                 "adv_positive_localized":bool(re.search(r"\[QYZ ADV CN\] patched ItemLabel count=\d+ cumulative=[1-9]\d*",section))}
            rows.append(row)
            finish()
            if len(rows)>=2 and all(any(r[key] for r in rows) for key in ("TSM_mission_instantiated","new_wrecks_positive_localized","adv_positive_localized")):
                break
        send("exit")
        deadline=time.monotonic()+35
        while p.isalive() and time.monotonic()<deadline:
            time.sleep(.25)
        result["normal_exit"]=not p.isalive() and p.exitstatus==0
    finally:
        closed.set()
        if p.isalive():
            p.terminate(force=True)
        t.join(timeout=5)
        result["runtime_signals"]=report_signals(log())
        result["command_errors"]=COMMAND_ERROR.findall(log())[:20]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("server","library","steamcmd","artifacts"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--reuse-materialized",action="store_true")
    a=parser.parse_args()
    if os.environ.get("GITHUB_ACTIONS")!="true" or os.environ.get("RUNNER_OS")!="Windows":
        raise SystemExit("only the Windows isolated Actions runner is allowed")
    tmp=Path(os.environ["RUNNER_TEMP"]).resolve()
    server,library,steamcmd,out=(x.resolve() for x in (a.server,a.library,a.steamcmd,a.artifacts))
    if any(p==tmp or not p.is_relative_to(tmp) for p in (server,library,steamcmd,out)):
        raise SystemExit("only dedicated subdirectories of the isolated runner may be used")
    out.mkdir(parents=True,exist_ok=True)
    plan={}
    result={"schema":1,"status":"FAIL","profile_file_sha256":EXACT,"source_commit":os.environ["GITHUB_SHA"],
            "scenarios":[],"boundaries":"Native console commands and read-only Lua observations; no added test mod; no mission completion, shop UI, or GUI claimed."}
    try:
        raw=subprocess.check_output(["git","cat-file","blob","HEAD:"+PROFILE.as_posix()])
        if hashlib.sha256(raw).hexdigest()!=EXACT:
            raise ValueError("not the exact no-BT profile")
        entries,ids,record=profile(PROFILE,raw)
        if a.reuse_materialized:
            plan=json.loads((out/"server.json").read_bytes())
            if plan["status"]!="PASS" or plan["profile_file_sha256"]!=EXACT or plan["checked_out_sha"]!=os.environ["GITHUB_SHA"]:
                raise ValueError("cannot reuse non-passing or different package evidence")
        else:
            materialize(server,library,steamcmd,entries,plan)
        result["medical_inventory_static_check"]=medical_merchant_source_check(server,plan)
        result["package_payload_fingerprints"],owned=package_payloads(server,plan)
        if a.reuse_materialized and result["package_payload_fingerprints"]!=plan["package_payload_fingerprints"]:
            raise ValueError("case launcher activated different package bytes than campaign test")
        owned_missions=tsm_missions(server)
        result["current_TSM_mission_definitions"]=len(owned_missions)
        run_scenarios(server,out,result,owned_missions)
        drift=[str(p.relative_to(server)) for p,d in owned if file_receipt(p)["sha256"]!=d]
        result["active_file_drift"]=drift
        runtime=result["runtime_signals"]
        if (not drift and runtime["observed_server_versions"]==[EXPECTED] and not runtime["material_errors"]
                and not result["command_errors"] and result["normal_exit"] and result["medical_merchant"]["pass"]
                and all(any(r[k] for r in result["scenarios"]) for k in ("TSM_mission_instantiated","new_wrecks_positive_localized","adv_positive_localized"))):
            result["status"]="PASS"
    except (OSError, ValueError, IndexError, TypeError, KeyError, subprocess.SubprocessError) as e:
        result["failure"]=str(e)
    raw=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    (out/"targeted-world-scenarios.json").write_text(raw,encoding="utf-8")
    print(json.dumps(result,ensure_ascii=True,indent=2))
    return 0 if result["status"]=="PASS" else 2

if __name__=="__main__":
    sys.exit(main())
