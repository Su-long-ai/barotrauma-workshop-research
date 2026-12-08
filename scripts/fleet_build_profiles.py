#!/usr/bin/env python3
from __future__ import annotations
import argparse,csv,json,xml.etree.ElementTree as ET
from pathlib import Path

BASE_DEFAULT="projects/latest_unrestricted_cn_2026-12-07/decisions/QYZ_LATEST_CN_RICH_CAMPAIGN_V4.xml"
MAIN_CSV="projects/latest_unrestricted_cn_2026-12-07/fleet/final_complete/FLEET_DEFAULT_MAIN_V3.csv"
S7_RESULT="projects/latest_unrestricted_cn_2026-12-07/fleet/optional_s7_v1/RESULT.json"
S7_ISOLATED_RESULT="projects/latest_unrestricted_cn_2026-12-07/fleet/s7_isolated_v1/RESULT.json"
S7_ISOLATED_LOCAL_NAME="RCP S-7 Isolated"
RUNTIME_RESULT="projects/latest_unrestricted_cn_2026-12-07/fleet/runtime_main_v1/RESULT.json"
FULL_V4_RESULT="projects/latest_unrestricted_cn_2026-12-07/fleet/runtime_full_v4_v1/RESULT.json"
DTVN_CN_RESULT="projects/latest_unrestricted_cn_2026-12-07/fleet/dtvn_cn_v1/RESULT.json"
DTVN_LOCAL_NAME="QYZ DTV-N CN Local"
DTVN_FULL_V4_RESULT="projects/latest_unrestricted_cn_2026-12-07/fleet/runtime_full_v4_dtvn_v1/RESULT.json"
DTVN_CRAFT_RUNTIME_RESULT="projects/latest_unrestricted_cn_2026-12-07/fleet/dtvn_craft_runtime_v1/RESULT.json"

def rows(path):
    with Path(path).open("r",encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def clone_tree(path):
    return ET.ElementTree(ET.fromstring(Path(path).read_text(encoding="utf-8")))

def add_workshops(tree, additions, profile_name):
    root=tree.getroot();root.set("name",profile_name)
    existing={e.attrib.get("id","") for e in root if e.tag=="Workshop"}
    # Keep foundation/core profile order untouched. Insert fleet hulls immediately
    # before T.S.M/LuaCs tail so library/framework ordering remains stable.
    children=list(root)
    insert_at=len(children)
    for i,e in enumerate(children):
        if e.tag=="Workshop" and e.attrib.get("id") in {"2852411866","2559634234"}:
            insert_at=min(insert_at,i)
    for wid,name in additions:
        if wid in existing: continue
        el=ET.Element("Workshop",{"name":name,"id":wid})
        root.insert(insert_at,el);insert_at+=1;existing.add(wid)
    ET.indent(tree,space="  ")
    return tree

def add_local(tree,name,profile_name):
    root=tree.getroot();root.set("name",profile_name)
    if any(e.tag=="Local" and e.attrib.get("name")==name for e in root):
        return tree
    children=list(root);insert_at=len(children)
    for i,e in enumerate(children):
        if e.tag=="Workshop" and e.attrib.get("id") in {"2852411866","2559634234"}:
            insert_at=min(insert_at,i)
    root.insert(insert_at,ET.Element("Local",{"name":name}))
    ET.indent(tree,space="  ")
    return tree

def write(tree,path):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    tree.write(path,encoding="utf-8",xml_declaration=True)

def validate(path, expected, expected_locals=()):
    tree=ET.parse(path);root=tree.getroot()
    ids=[e.attrib.get("id") for e in root if e.tag=="Workshop"]
    locals_=[e.attrib.get("name") for e in root if e.tag=="Local"]
    assert len(ids)==len(set(ids)),f"duplicate Workshop IDs in {path}"
    for wid in expected: assert wid in ids,(path,wid)
    for name in expected_locals: assert name in locals_,(path,name)
    assert "2764968387" in ids and "2852411866" in ids and "2559634234" in ids
    return {"workshop_count":len(ids),"workshop_ids":ids,"local_packages":locals_}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--base",default=BASE_DEFAULT)
    ap.add_argument("--main",default=MAIN_CSV)
    ap.add_argument("--out-dir",default="projects/latest_unrestricted_cn_2026-12-07/fleet/profiles")
    ap.add_argument("--runtime-result",default=RUNTIME_RESULT)
    a=ap.parse_args()
    out=Path(a.out_dir);out.mkdir(parents=True,exist_ok=True)
    fleet=[r for r in rows(a.main) if r.get("FinalBucket")=="MAIN"]
    additions=[]
    seen=set()
    for r in fleet:
        wid=r["WorkshopId"]
        if wid in seen: continue
        seen.add(wid);additions.append((wid,r.get("PackageName") or r.get("SubName") or wid))
    default=add_workshops(clone_tree(a.base),additions,"QYZ Fleet Candidate V1")
    default_path=out/"QYZ_FLEET_CANDIDATE_V1.xml";write(default,default_path)

    runtime_path=Path(a.runtime_result)
    runtime_ok=False
    runtime_detail={"status":"MISSING"}
    if runtime_path.exists():
        rd=json.loads(runtime_path.read_text(encoding="utf-8"))
        expected={(r["WorkshopId"],r["SubName"]) for r in fleet}
        got={(str(x.get("workshop_id","")),str(x.get("submarine",""))) for x in rd.get("results",[])}
        passed={(str(x.get("workshop_id","")),str(x.get("submarine",""))) for x in rd.get("results",[]) if x.get("pass")}
        runtime_ok=bool(rd.get("pass")) and got==expected and passed==expected
        runtime_detail={
            "status":"PASS" if runtime_ok else "STALE_OR_FAILED",
            "result_file":str(runtime_path),
            "reported_pass":bool(rd.get("pass")),
            "expected_main_count":len(expected),
            "result_count":len(got),
            "exact_roster_match":got==expected,
            "all_expected_passed":passed==expected,
            "tested_commit":rd.get("tested_commit",""),
        }

    full_v4_ok=False
    full_v4_detail={"status":"MISSING"}
    full_v4_path=Path(FULL_V4_RESULT)
    if full_v4_path.exists():
        fd=json.loads(full_v4_path.read_text(encoding="utf-8"))
        expected={(r["WorkshopId"],r["SubName"]) for r in fleet}
        got={(str(x.get("workshop_id","")),str(x.get("submarine",""))) for x in fd.get("results",[])}
        passed={(str(x.get("workshop_id","")),str(x.get("submarine",""))) for x in fd.get("results",[]) if x.get("pass")}
        full_v4_ok=bool(fd.get("pass")) and got==expected and passed==expected
        full_v4_detail={
            "status":"PASS" if full_v4_ok else "STALE_OR_FAILED",
            "result_file":str(full_v4_path),
            "reported_pass":bool(fd.get("pass")),
            "expected_main_count":len(expected),
            "result_count":len(got),
            "exact_roster_match":got==expected,
            "all_expected_passed":passed==expected,
            "tested_commit":fd.get("tested_commit",""),
            "profile_sha256":fd.get("profile_sha256",""),
        }

    manifest={
        "candidate":{
            "profile":str(default_path),
            "deployment_status":"RUNTIME_ACCEPTED" if (runtime_ok and full_v4_ok) else ("EA_TSM_RUNTIME_PASS_PENDING_FULL_V4" if runtime_ok else "CANDIDATE_PENDING_RUNTIME"),
            "deployable_main_roots":[{"id":wid,"name":name} for wid,name in additions],
            "runtime_gate":runtime_detail,
            "full_v4_gate":full_v4_detail,
            **validate(default_path,[x[0] for x in additions])
        },
        "runtime_accepted":None,
        "baseline_reference":{
            "id":"2852411866",
            "submarine":"【TSM】重型火力支援舰 '关外'",
            "deployable_main":False,
            "note":"Comparison/reference baseline; package remains in foundation profile, but fresh all-field scan found residual English UI."
        }
    }
    if runtime_ok and full_v4_ok:
        accepted=add_workshops(clone_tree(a.base),additions,"QYZ Fleet Runtime Accepted V1")
        accepted_path=out/"QYZ_FLEET_RUNTIME_ACCEPTED_V1.xml";write(accepted,accepted_path)
        manifest["runtime_accepted"]={
            "profile":str(accepted_path),
            "deployment_status":"RUNTIME_ACCEPTED",
            **validate(accepted_path,[x[0] for x in additions])
        }

    dtvn=Path(DTVN_CN_RESULT)
    if dtvn.exists():
        data=json.loads(dtvn.read_text(encoding="utf-8"))
        if data.get("pass") and data.get("runtime",{}).get("pass"):
            base_for_dtvn=accepted_path if (runtime_ok and full_v4_ok) else default_path
            dt=add_local(clone_tree(base_for_dtvn),DTVN_LOCAL_NAME,"QYZ Fleet + DTV-N CN Candidate V1")
            dt_path=out/"QYZ_FLEET_PLUS_DTVN_CN_CANDIDATE_V1.xml";write(dt,dt_path)
            manifest["dtvn_cn_candidate"]={
                "profile":str(dt_path),
                "classification":"EA_TSM_INCREMENTAL_RUNTIME_PASS_PENDING_FULL_V4_8SHIP",
                "source_workshop_id":"3851090051",
                "source_submarine":"DTV-N",
                "local_package_name":DTVN_LOCAL_NAME,
                "build_script":"scripts/fleet_build_dtvn_cn_package.py",
                "does_not_enable_original_workshop_root":True,
                "translation_literal_count_after":data.get("text_after",{}).get("literal_count"),
                "resolved_craft_count":data.get("links_after",{}).get("resolved_craft_count"),
                **validate(dt_path,[],[DTVN_LOCAL_NAME])
            }

            fullp=Path(DTVN_FULL_V4_RESULT)
            if fullp.exists():
                fd=json.loads(fullp.read_text(encoding="utf-8"))
                expected={(r["WorkshopId"],r["SubName"]) for r in fleet}|{("3851090051","DTV-N")}
                got={(str(x.get("workshop_id","")),str(x.get("submarine",""))) for x in fd.get("results",[])}
                passed={(str(x.get("workshop_id","")),str(x.get("submarine",""))) for x in fd.get("results",[]) if x.get("pass")}
                full_ok=bool(fd.get("pass")) and got==expected and passed==expected
                craftp=Path(DTVN_CRAFT_RUNTIME_RESULT)
                craft_ok=False
                craft_detail={"status":"MISSING"}
                if craftp.exists():
                    cd=json.loads(craftp.read_text(encoding="utf-8"))
                    expected_craft={"Bomber Drone","N-01 Shuttle","Recon Drone","DPV - 1"}
                    got_craft={str(x.get("submarine","")) for x in cd.get("results",[])}
                    pass_craft={str(x.get("submarine","")) for x in cd.get("results",[]) if x.get("pass")}
                    craft_ok=bool(cd.get("pass")) and got_craft==expected_craft and pass_craft==expected_craft
                    craft_detail={
                        "status":"PASS" if craft_ok else "STALE_OR_FAILED",
                        "result_file":str(craftp),
                        "reported_pass":bool(cd.get("pass")),
                        "result_count":len(got_craft),
                        "exact_roster_match":got_craft==expected_craft,
                        "all_expected_passed":pass_craft==expected_craft,
                    }
                manifest["dtvn_cn_candidate"]["full_v4_gate"]={
                    "status":"PASS" if full_ok else "STALE_OR_FAILED",
                    "result_file":str(fullp),
                    "reported_pass":bool(fd.get("pass")),
                    "result_count":len(got),
                    "exact_roster_match":got==expected,
                    "all_expected_passed":passed==expected,
                    "tested_commit":fd.get("tested_commit",""),
                }
                manifest["dtvn_cn_candidate"]["child_craft_runtime_gate"]=craft_detail
                if full_ok and craft_ok:
                    accepted8=add_local(clone_tree(accepted_path if (runtime_ok and full_v4_ok) else default_path),DTVN_LOCAL_NAME,"QYZ Fleet Runtime Accepted + DTV-N V1")
                    accepted8_path=out/"QYZ_FLEET_RUNTIME_ACCEPTED_PLUS_DTVN_V1.xml";write(accepted8,accepted8_path)
                    manifest["dtvn_cn_runtime_accepted"]={
                        "profile":str(accepted8_path),
                        "classification":"FULL_V4_8SHIP_RUNTIME_ACCEPTED",
                        "deployment_status":"RUNTIME_ACCEPTED",
                        "source_workshop_id":"3851090051",
                        "source_submarine":"DTV-N",
                        "local_package_name":DTVN_LOCAL_NAME,
                        "build_script":"scripts/fleet_build_dtvn_cn_package.py",
                        "full_v4_result":str(fullp),
                        "tested_commit":fd.get("tested_commit",""),
                        "result_count":len(got),
                        "exact_roster_match":got==expected,
                        "all_expected_passed":passed==expected,
                        "child_craft_runtime_gate":craft_detail,
                        **validate(accepted8_path,[],[DTVN_LOCAL_NAME])
                    }

    isolated=Path(S7_ISOLATED_RESULT)
    if isolated.exists():
        data=json.loads(isolated.read_text(encoding="utf-8"))
        if data.get("pass") and data.get("runtime",{}).get("pass"):
            s7=add_local(clone_tree(default_path),S7_ISOLATED_LOCAL_NAME,"QYZ Fleet Candidate + Isolated S7 V1")
            s7_path=out/"QYZ_FLEET_DEFAULT_ISOLATED_S7_V1.xml";write(s7,s7_path)
            manifest["isolated_s7"]={
                "profile":str(s7_path),
                "classification":"PROMOTABLE_DEFAULT_CARRIER_ISOLATED_LOCAL",
                "source_workshop_id":"3506299288",
                "source_submarine":"RCP - S-7 SWARMER",
                "local_package_name":S7_ISOLATED_LOCAL_NAME,
                "build_script":"scripts/fleet_build_s7_isolated_package.py",
                "does_not_enable_full_rcp_root":True,
                **validate(s7_path,[],[S7_ISOLATED_LOCAL_NAME])
            }
    else:
        s7p=Path(S7_RESULT)
        if s7p.exists():
            data=json.loads(s7p.read_text(encoding="utf-8"))
            if data.get("text_gate",{}).get("text_gate_pass") and data.get("runtime",{}).get("pass"):
                manifest["optional_s7_full_root"]={
                    "classification":"EVIDENCE_ONLY_NOT_DEFAULT",
                    "source_workshop_id":"3506299288",
                    "note":"Full RCP root runtime passes, but it injects jobs/events/characters/items/other submarines. Use only until the isolated package passes."
                }
    (out/"FLEET_PROFILE_MANIFEST_V1.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(manifest,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
