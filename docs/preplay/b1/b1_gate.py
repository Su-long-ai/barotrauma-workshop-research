#!/usr/bin/env python3
"""One B1 candidate, one exact public-source/first-party Windows dedicated smoke; not publication."""
import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
BASE_REF = "b3066c36ce7a0a7d91046eb0e2d247f4961ad047"
BASE_PROFILE = "release/steam-ready-v1/profiles/QYZ_ONE_CLICK_PREPLAY_EXPANDED_B0_V1.xml"
BASE_PROFILE_SHA = "3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad"
SUPPORT_REF = "9d0a334fb84f8852a6e31b70ddcf94d4f60f3c59"
SUPPORT_ROOT = "docs/preplay/localization/upgrade/"
SUPPORTS = {
    "QYZ LuaCs Settings CN 1.0": "QYZ_LuaCs_Settings_CN_1.0",
    "QYZ BetterHealthUI CN Delta 2.3.0.2": "QYZ_BetterHealthUI_CN_Delta_2.3.0.2",
}
WORLD_SEED = "QYZ-FLEETPAIR-01"
BASE_SOFT = ["2772926011", "3846835191"]
WSID = re.compile(r"[0-9]{6,10}\Z")
SHA = re.compile(r"[0-9a-f]{64}\Z")
NAME = re.compile(r"[\w .()\[\]\-]{1,100}\Z")
TEMP_OUTPUTS = ("B1_PROFILE.xml", "member_delta.json", "workshop_ids.txt")

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])

def blob(repo, ref, path):
    return git(repo, "cat-file", "blob", f"{ref}:{path}")

def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")

def current_b0_public_lock():
    source = json.loads((REPO/"docs/preplay/collection/B0-Azimuth-public-shape.json").read_bytes())
    raw = base64.b64decode(source["original_public_zip_base64"], validate=True)
    if digest(raw) != source["verified"]["artifact_sha256"]:
        raise ValueError("immutable B0 closed artifact failed SHA")
    with ZipFile(io.BytesIO(raw)) as archive:
        raw_server = archive.read("server.json")
    if digest(raw_server) != source["verified"]["server_json_sha256"]:
        raise ValueError("B0 server evidence digest drift")
    evidence = json.loads(raw_server)
    members = json.loads((REPO/"docs/preplay/collection/B0-server-evidence.json").read_bytes())
    pub = members["public_workshop_active"]
    rows = {row["workshop_id"]:row for row in evidence["normalized_load_order"] if row["workshop_id"] in pub}
    trees = {row["folder"]:row["payload_sha256"] for row in evidence["package_payload_fingerprints"] if row["folder"] in pub}
    if list(rows) != pub or set(rows) != set(trees) or len(pub)!=15 or members["public_workshop_subscription_only"]!=BASE_SOFT:
        raise ValueError("B0 public baseline membership drift")
    return pub, {wid:{"filelist_sha256":rows[wid]["filelist_sha256"],"payload_sha256":trees[wid]} for wid in pub}

def freeze(plan, base_xml):
    if (plan["schema"]!="qyz.preplay.b1.freeze.v1" or plan["status"]!="FROZEN_FOR_ISOLATED_SMOKE_NOT_RELEASED"
            or plan["baseline_profile_sha256"]!=BASE_PROFILE_SHA or digest(base_xml)!=BASE_PROFILE_SHA
            or plan["game_version"]!="1.15.34.1" or not NAME.fullmatch(plan["campaign_vessel"])):
        raise ValueError("candidate has not been frozen/valid for isolated smoke")
    old,lock = current_b0_public_lock()
    raw=ET.fromstring(base_xml)
    old_local=[n.get("name") for n in raw if n.tag=="Local"]
    if (len(old_local)!=6 or [n.get("id") for n in raw if n.tag=="Workshop"]!=old
            or plan["same_coordinate_support_revisions"]!=list(SUPPORTS)):
        raise ValueError("baseline slot shape or support list drift")
    items=plan["additions"]
    ids=[x["workshop_id"] for x in items]
    extra_soft=plan["extra_subscribe_only"]
    if (len(set(ids+extra_soft))!=len(ids+extra_soft) or set(ids+extra_soft)&set(old+BASE_SOFT)
            or any(not WSID.fullmatch(w) for w in ids+extra_soft)):
        raise ValueError("duplicate, old, or non-public Workshop slot in delta")
    included=set(old+ids+BASE_SOFT+extra_soft)
    hard_enabled=set(old+ids)
    required_new=set()
    last_anchor={}
    # Preserve all existing B0 positions relative to each other, and use stable declared anchors.
    for item in items:
        wid,anchor=item["workshop_id"],item["after_active_workshop_id"]
        stable=last_anchor.get(anchor,anchor)
        matches=[e for e in raw if e.tag=="Workshop" and e.get("id")==stable]
        deps=item["required_items"]; hard=item["filelist_must_enable_public_ids"]
        if (len(matches)!=1 or anchor not in old or not SHA.fullmatch(item["filelist_sha256"])
                or (item.get("payload_sha256") and not SHA.fullmatch(item["payload_sha256"]))
                or not item["original_workshop_dependency_evidence"] or not item["chinese_evidence"]
                or len(set(deps))!=len(deps) or not set(deps)<=included or wid in deps
                or len(set(hard))!=len(hard) or not set(hard)<=hard_enabled or wid in hard):
            raise ValueError("new member lacks exact public filelist/Chinese/dependency/anchor evidence: "+wid)
        required_new.update(deps)
        i=list(raw).index(matches[0])+1
        raw.insert(i,ET.Element("Workshop",{"name":item["name"],"id":wid}))
        lock[wid]={"filelist_sha256":item["filelist_sha256"],"payload_sha256":item.get("payload_sha256"),
                   "mod_version":item.get("mod_version"),"declared_game_version":item.get("declared_game_version")}
        last_anchor[anchor]=wid
    soft_rows=plan.get("extra_subscribe_only_evidence",{})
    if set(extra_soft)!=set(soft_rows):
        raise ValueError("extra subscribe-only rows have no documented closed dependency graph")
    for wid,row in soft_rows.items():
        if not row.get("source") or not set(row["required_items"])<=included:
            raise ValueError("extra subscribe-only row lacks recursively closed evidence: "+wid)
    frontier=set(required_new)
    visited=set()
    while frontier:
        wid=frontier.pop()
        if wid in visited: continue
        visited.add(wid)
        frontier.update(set(soft_rows.get(wid,{}).get("required_items",[]))-visited)
    if not set(extra_soft)<=visited:
        raise ValueError("unnecessary subscribed item not needed by candidate")
    raw.set("name","QYZ PREPLAY B1 1.15.34.1 candidate")
    ET.indent(raw)
    xml=ET.tostring(raw,encoding="utf-8",xml_declaration=True)
    active=[e.get("id") for e in raw if e.tag=="Workshop"]
    if [wid for wid in active if wid not in ids]!=old or [e.get("name") for e in raw if e.tag=="Local"]!=old_local:
        raise ValueError("relative B0 load order changed")
    public_soft=BASE_SOFT+extra_soft
    diff={"scope":"PUBLIC_AND_LOCAL_SOURCE_CANDIDATE_NOT_STEAM_READBACK","game_version":plan["game_version"],
          "candidate_profile_sha256":digest(xml),"baseline_profile_sha256":BASE_PROFILE_SHA,
          "original_public_active":old,"candidate_public_active":active,"public_additions":ids,"public_removals":[],
          "public_subscribe_only":public_soft,"additional_subscribe_only":extra_soft,"support_active_names_retained":old_local,
          "same_coordinate_support_bytes_revised":list(SUPPORTS),"active_mods_excluding_vanilla":len(active)+len(old_local),
          "proposed_subscribe_member_count_if_owner_verified":len(active)+len(old_local)+len(public_soft),
          "one_candidate_single_vessel":plan["campaign_vessel"],"seed":WORLD_SEED,
          "published_steam_state_changed":False,"requires_exact_owner_native_and_client_followup":True}
    return xml,lock,diff

def safe_parts(relative):
    p=PurePosixPath(relative)
    windows_unsafe=set('<>:"\\|?*')
    if p.is_absolute() or any(v in ("","..",".") or windows_unsafe.intersection(v) for v in p.parts):
        raise ValueError("unsafe Git-relative asset path")
    if p.as_posix()!=relative: raise ValueError("non-canonical Git path")
    return p.parts

def stage_packages(pinned, support, out, active_names):
    upgrade_receipt=json.loads(blob(support,SUPPORT_REF,SUPPORT_ROOT+"RECEIPT.json"))
    if (upgrade_receipt["baseline_profile_sha256"]!=BASE_PROFILE_SHA
            or upgrade_receipt["status"]!="INDEPENDENT_SAME_SUPPORT_CANDIDATE_NOT_RELEASED"
            or upgrade_receipt["upgrade_scope"]["new_workshop_members_required"]!=0):
        raise ValueError("wrong first-party upgrade source")
    sha_by_path = upgrade_receipt["upgrade_files_sha256"]
    old_root="release/steam-ready-v1/workshop_packages/"
    leaves=git(pinned,"ls-tree","-r","--name-only",BASE_REF,"--",old_root).decode("utf-8").splitlines()
    old_by_name={}
    for f in leaves:
        if f.endswith("/filelist.xml"):
            expected=ET.fromstring(blob(pinned,BASE_REF,f)).get("name")
            if expected in old_by_name: raise ValueError("duplicate original support name")
            old_by_name[expected]=f.removesuffix("/filelist.xml")
    proof=[]
    for name in active_names:
        if name in SUPPORTS:
            folder=SUPPORTS[name]
            src=SUPPORT_ROOT+folder+"/"
            files=git(support,"ls-tree","-r","--name-only",SUPPORT_REF,"--",src).decode("utf-8").splitlines()
            if set(files)!={SUPPORT_ROOT+k for k in sha_by_path if k.startswith(folder+"/")}:
                raise ValueError("upgrade support Git tree differs from its asset receipt: "+name)
            ref,repo=SUPPORT_REF,support
        else:
            src=old_by_name[name]+"/"
            folder=src.rstrip("/").rsplit("/",1)[1]
            files=[f for f in leaves if f.startswith(src)]
            ref,repo=BASE_REF,pinned
        sizes={}
        for f in files:
            raw=blob(repo,ref,f)
            leaf=f.removeprefix(src)
            if name in SUPPORTS and digest(raw)!=sha_by_path[f.removeprefix(SUPPORT_ROOT)]:
                raise ValueError("first-party asset does not hash-match for "+folder+"/"+leaf)
            dst=out/folder/Path(*safe_parts(leaf))
            dst.parent.mkdir(parents=True,exist_ok=True)
            dst.write_bytes(raw)
            sizes[leaf]=digest(raw)
        if ET.parse(out/folder/"filelist.xml").getroot().get("name")!=name:
            raise ValueError("upgraded support identity changed")
        proof.append({"name":name,"asset_source_git":ref,"same_workshop_id_should_be_preserved_owner_only":True,
                      "source_relative_directory":src.rstrip("/"),"files_sha256":sizes})
    return proof

def require_runner(*paths):
    if os.environ.get("RUNNER_OS")!="Windows" or os.environ.get("GITHUB_ACTIONS")!="true":
        raise ValueError("native game runs only in hosted disposable Windows Actions")
    root=Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    if any(p.resolve()==root or not p.resolve().is_relative_to(root) for p in paths):
        raise ValueError("expected isolated runner subdirectories")

def real_run(args, plan, xml, locks, diff, rec):
    if not all((args.server,args.library,args.steamcmd)):
        raise ValueError("missing host inputs")
    require_runner(args.server,args.library,args.steamcmd,args.out)
    args.server=args.server.resolve()
    if not (args.server/"DedicatedServer.exe").is_file():
        raise ValueError("Windows dedicated server engine absent")
    sys.path.insert(0,str(args.pinned/"scripts"))
    import preplay_exact_server as runtime
    runtime.RELEASE=args.out.resolve()/"source-fixture"
    runtime.TEMPLATE=args.pinned/"projects/latest_unrestricted_cn_2026-12-07/server_probe_v1"
    rec["support_asset_sources"]=stage_packages(args.pinned,args.support,runtime.RELEASE/"workshop_packages",diff["support_active_names_retained"])
    rows,_,info=runtime.profile(Path("B1_PROFILE.xml"),xml)
    rec.update(info)
    runtime.materialize(args.server,args.library.resolve(),args.steamcmd.resolve(),rows,rec)
    rec["package_payload_fingerprints"], files=runtime.package_payloads(args.server,rec)
    payload={r["folder"]:r["payload_sha256"] for r in rec["package_payload_fingerprints"]}
    drift=[]
    exact_new=[]
    for r in rec["normalized_load_order"]:
        if r["entry_type"]!="Workshop": continue
        wid=r["workshop_id"]
        expected=locks[wid]
        if (r["manifest_workshop_id"]!=wid or r["filelist_sha256"]!=expected["filelist_sha256"]
                or (expected["payload_sha256"] and payload.get(wid)!=expected["payload_sha256"])
                or (expected.get("mod_version") and r["declared_mod_version"]!=expected["mod_version"])
                or (expected.get("declared_game_version") and r["declared_game_version"]!=expected["declared_game_version"])):
            drift.append(wid)
        if wid in diff["public_additions"]:
            doc=ET.parse(args.server/r["materialized_config_entry"]).getroot()
            dep=[d for d in rec["filelist_dependency_checks"] if d["owner"]==wid]
            if any(d["required_steam_app_candidates"] and not d["optional"] for d in dep):
                raise ValueError("fresh candidate declares a new unverified required Steam/DLC app: "+wid)
            exact_new.append({"workshop_id":wid,"mod_version":r["declared_mod_version"],
                              "author_declared_game_version":r["declared_game_version"],
                              "actual_filelist_sha256":r["filelist_sha256"],"actual_content_tree_sha256":payload[wid],
                              "registered_file_types":sorted({runtime.tag(e) for e in doc}),
                              "manifest_dependency_rows":dep})
    rec["fresh_candidate_public_inputs"]=exact_new
    rec["workshop_byte_locks_mismatched"]=drift
    if drift: raise ValueError("current public payload drift relative to B0 or selected current receipt")
    rec["medical_merchant_extra_gate"]=runtime.medical_merchant_source_check(args.server,rec)
    if rec["medical_merchant_extra_gate"]["status"]=="BLOCKED_RAW_PREFAB_ABSENT":
        raise ValueError("medical merchant points at absent mandatory item prefab")
    sub=plan["campaign_vessel"]
    rec["fresh_windows_lifecycle"]={}
    old=runtime.HARD
    runtime.HARD=re.compile(old.pattern+"|failed to create character.*matching prefab not found|Error in MonsterEvent: failed to spawn",re.I)
    try:
        result=runtime.run_server(args.server,args.out,sub,rec["fresh_windows_lifecycle"],campaign_seed=WORLD_SEED)
        if result is None: raise ValueError("fresh server did not yield a real save")
        same=runtime.file_receipt(result)
        if same!=rec["fresh_windows_lifecycle"]["fresh_campaign_save_receipts"][0]:
            raise ValueError("campaign save changed before reload")
        rec["reloaded_save_input"]=same
        rec["reload_windows_lifecycle"]={}
        runtime.run_server(args.server,args.out,sub,rec["reload_windows_lifecycle"],reload_save={**same,"verified_path":str(result.resolve())})
    finally:
        runtime.HARD=old
    rec["source_files_changed"]=[p.relative_to(args.server).as_posix() for p,sha in files if not p.is_file() or runtime.file_receipt(p)["sha256"]!=sha]
    if rec["source_files_changed"]: raise ValueError("two processes modified bound source bytes")
    rec["gameplay_and_gui"]="NOT_RUN; only the exact server composition and save lifecycle were exercised"
    rec["private_native_items"]="NOT_RUN; owner release and owner Steam membership untouched"

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("step",choices=("plan","run"))
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--pinned",type=Path,required=True)
    cli.add_argument("--support",type=Path)
    cli.add_argument("--plan",type=Path,default=HERE/"B1_PLAN.json")
    for key in ("server","library","steamcmd"):
        cli.add_argument("--"+key,type=Path)
    args=cli.parse_args()
    if args.step=="run":
        require_runner(args.out)
        if args.plan.resolve()!=HERE/"B1_PLAN.json" or not args.support:
            raise ValueError("CI reads only the committed exact frozen plan")
    args.out=args.out.resolve()
    args.out.mkdir(parents=True,exist_ok=True)
    receipt={"source_git":git(REPO,"rev-parse","HEAD").decode().strip(),"tested_game":"1.15.34.1",
             "b0_git":BASE_REF,"support_git":SUPPORT_REF,"run":os.environ.get("GITHUB_RUN_ID"),
             "case":"ONE_CANDIDATE", "status":"FAIL"}
    try:
        if os.environ.get("GITHUB_SHA") and git(REPO,"rev-parse","HEAD").decode().strip()!=os.environ["GITHUB_SHA"]:
            raise ValueError("Actions did not check out its exact committed input")
        plan_bytes=blob(REPO,"HEAD","docs/preplay/b1/B1_PLAN.json") if args.step=="run" or os.environ.get("GITHUB_ACTIONS")=="true" else args.plan.read_bytes()
        plan=json.loads(plan_bytes)
        receipt["candidate_plan_sha256"]=digest(plan_bytes)
        xml,locks,diff=freeze(plan,blob(args.pinned,BASE_REF,BASE_PROFILE))
        if os.environ.get("GITHUB_ACTIONS")=="true":
            if blob(REPO,"HEAD","docs/preplay/b1/B1_PROFILE.xml")!=xml or json.loads(blob(REPO,"HEAD","docs/preplay/b1/member_delta.json"))!=diff:
                raise ValueError("committed exact outputs do not match frozen plan")
        receipt.update({"profile_sha256":digest(xml),"target":plan["campaign_vessel"],"declared_member_diff":diff})
        (args.out/TEMP_OUTPUTS[0]).write_bytes(xml)
        save(args.out/TEMP_OUTPUTS[1],diff)
        (args.out/TEMP_OUTPUTS[2]).write_text("".join(i+"\n" for i in diff["candidate_public_active"]),encoding="ascii")
        if args.step=="run": real_run(args,plan,xml,locks,diff,receipt)
        receipt["status"]="EXACT_WINDOWS_SERVER_ONLY_PASS" if args.step=="run" else "FROZEN_PUBLIC_PLAN_ONLY"
    except (KeyError,ValueError,TypeError,OSError,ET.ParseError,subprocess.SubprocessError) as exc:
        receipt["error"]=str(exc)
    save(args.out/(args.step+".json"),receipt)
    print(json.dumps({k:receipt[k] for k in ("status","profile_sha256","target","error") if k in receipt},ensure_ascii=True))
    return int(receipt["status"]=="FAIL")
if __name__=="__main__":sys.exit(main())
