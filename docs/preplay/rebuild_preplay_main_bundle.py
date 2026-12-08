#!/usr/bin/env python3
"""Build the compact main-branch intake bundle from two immutable evidence sets."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path
from xml.etree import ElementTree as ET

SLUG="Su-long-ai/barotrauma-workshop-research"
BASE="c4b08e83422e6d0909d504ec28d2aa7cde013e66"
AUDIT="75fc2e024a1b7c316908010e1559b664bb1ce21b"
P="projects/preplay_2026-12-08"
W="projects/world_exploration_2026-12-08"
R="release/steam-ready-v1"
OLD={
    "PREPLAY_INTAKE.md", "PREPLAY_INTAKE.csv","PREPLAY_ROUTE_EVIDENCE.csv",
    "PREPLAY_OPEN_INTAKE.csv","PREPLAY_INTAKE_RECEIPT.json","build_preplay_intake.py",
}
TAR="PREPLAY_SOURCE_SNAPSHOT_2026-12-08.tar.gz"
ROLLUP="PREPLAY_CANDIDATE_STATUS.csv"
MANIFEST="PREPLAY_SOURCES.json"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(repo,*args):
    return subprocess.check_output(["git","-C",str(repo),*args])


def require(test, detail):
    if not test:
        raise ValueError(detail)


def old_load(location):
    if location.is_dir():
        return {x:(location/x).read_bytes() for x in OLD}
    with tarfile.open(location,"r:gz") as archive:
        require(set(archive.getnames())==OLD,"unexpected historical snapshot files")
        return {x:archive.extractfile(x).read() for x in OLD}


def csv_read(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline="")))


def run(args):
    hist=old_load(args.history)
    receipt=json.loads(hist["PREPLAY_INTAKE_RECEIPT.json"])
    require(all(sha(hist[n])==v for n,v in receipt["generated_csv_sha256"].items()),"history receipt CSV hash mismatch")
    require(sha(hist["build_preplay_intake.py"])==receipt["collector_sha256"],"history collector hash mismatch")
    orig=csv_read(hist["PREPLAY_INTAKE.csv"])
    opened=csv_read(hist["PREPLAY_OPEN_INTAKE.csv"])
    keys={x["WorkshopId"] for x in orig}
    open_keys={x["WorkshopId"] for x in opened}
    require(len(orig)==len(keys)==154,"old manifest 154 nonunique")
    require(len(opened)==len(open_keys)==1581 and keys.isdisjoint(open_keys),"open candidate count/membership mismatch")
    require(receipt["private_owner_support_total_snapshot"]==12,"unexpected old private aggregate")
    provenance={}
    audit_blobs={
        "steamworks_30_public_rows":"6cd6f7df9c1623ffdd0e8a2853d944f6bad2f1dd",
        "rich_staged_report":"bf61edd21e2263003c7352407b3019ca005a7bec",
        "rich_staged_profile":"315a42741a6261092b499f1f0b5bb100f557fe27",
        "safe_staged_report":"c7588a09e002fc43df8274e5474cd744b5a41edf",
        "safe_staged_profile":"883ffe017e32a4c8be4208fbc96643da048b7178",
    }
    def obj(key, ref, path):
        raw=git(args.repo,"show",f"{ref}:{path}")
        provenance[key]=dict(
            commit=(ref if ref!=args.audit_local else AUDIT),
            repo_path=path, git_blob=git(args.repo,"rev-parse",f"{ref}:{path}").decode().strip(),
            sha256=sha(raw))
        if key in audit_blobs:
            require(audit_blobs[key]==provenance[key]["git_blob"],f"{key} does not match the exact remote blob")
        provenance[key]["url"]=f"https://github.com/{SLUG}/blob/{provenance[key]['commit']}/{path}"
        return raw
    baseline=obj("historical_original_profile",BASE,f"{R}/profiles/QYZ_ONE_CLICK_MAIN_V1.xml")
    source_manifest=csv_read(obj("original_public_manifest",BASE,f"{R}/collection/COLLECTION_MANIFEST_V2.csv"))
    require(keys=={x["WorkshopId"] for x in source_manifest},"published roster differs from frozen prior snapshot")
    steam=json.loads(obj("steamworks_30_public_rows",args.audit_local,f"{P}/STEAM_REQUIRED_ITEMS_LIVE_2026-12-08.json"))
    st=steam["collection_readback"]
    checks=(st["actualCount"],st["manifestPresentCount"],st["extraCount"],st["visibility"],st["ownerVerified"],st["applyRequested"],st["noRemovals"],st["noPrivacyChanges"])
    require(checks==(166,154,12,"Private",True,False,True,True),"unexpected private collection readback")
    rows=steam["workshop_public_rows"]
    require(len(rows)==30 and all(r["status"]=="OK" and r["visibility"]=="Public" and
                                 r["declaredChildren"]==len(r["children"]) for r in rows),"Steamworks rows incomplete")
    soft={x["id"]:set(x["children"]) for x in rows}
    require(len(soft)==30 and set(soft)<=keys and set().union(*soft.values())<=set(soft),"unconfirmed returned Steam IDS")
    require(soft["2184257427"]=={"2772926011"} and soft["2772926011"]=={"2184257427","2559634234"} and soft["2852411866"]=={"2559634234","3846835191"},
            "soft graph differs; review rather than force closure")
    oldw={x.attrib["id"] for x in ET.fromstring(baseline) if x.tag=="Workshop"}
    require(len(oldw)==26 and oldw<=keys,"old release profile not as expected")
    world_ref=receipt["pins"]["world"]
    v6=obj("world_v6_profile",world_ref,f"{W}/profiles/QYZ_WORLD_MAIN_V6.xml")
    these={x.attrib["id"] for x in ET.fromstring(v6) if x.tag=="Workshop"}
    log=json.loads(obj("world_v6_run",world_ref,f"{W}/cloud_new_wrecks_main_campaign/MAIN_V6_CAMPAIGN_GATE.json"))
    require("2184257427" in these and "2772926011" not in these and
            all(log[k] for k in ("campaign_started","round_started","reload_pass","msw_absent","pass"))
            and log["severe"]==[] and log["msw_lines"]==[],"M&S scope evidence not confirmed")
    obj("world_are_disposition",world_ref,f"{W}/ARE_DECISION_V3.md")
    opt={}
    def visit(ordered):
        pending=list(ordered); seen=set(); edges=set()
        while pending:
            key=pending.pop()
            if key in seen:
                continue
            seen.add(key)
            for target in soft[key]:
                edges.add((key,target)); pending.append(target)
        return seen,edges
    excludes={
        "rich":{"3218219821","3851110956","2911269447"},
        "safe":{"3218219821","3851110956","2911269447","2184257427","2852411866"},
    }
    for lane,short,target,expected in (
        ("rich","CANDIDATE.json","QYZ_ONE_CLICK_PREPLAY_V1.xml",(31,23,7,25,13)),
        ("safe","CANDIDATE_SAFE.json","QYZ_ONE_CLICK_PREPLAY_SAFE_V1.xml",(27,21,5,21,8)),
    ):
        note=json.loads(obj(f"{lane}_staged_report",args.audit_local,f"{P}/{short}"))
        raw=obj(f"{lane}_staged_profile",args.audit_local,f"{R}/profiles/{target}")
        require(sha(raw)==note["target_digest"],f"{lane} exact profile hash drift")
        root=ET.fromstring(raw)
        ids={n.attrib["id"]:i for i,n in enumerate(root,1) if n.tag=="Workshop"}
        loaded={n.attrib["name"] for n in root if n.tag=="Local"}
        require(len(ids)+len(loaded)+1==len(root) and root[0].tag=="Vanilla",
                f"{lane} has unmatched or duplicate entries")
        require(set(ids)==oldw-excludes[lane],f"{lane} exclusions changed")
        reach,edges=visit(ids)
        require(reach<=keys and reach<=soft.keys(),
                f"{lane} unresolved unsubscribed soft IDs")
        require((len(root),len(ids),len(loaded),len(reach),len(edges))==expected, f"{lane} counts drift")
        require(set(note["removed"])==excludes[lane] | ({n.attrib["name"] for n in ET.fromstring(baseline) if n.tag=="Local"}-loaded),f"{lane} local support removals drift")
        opt[lane]={"status":"PENDING_EXACT_RUNTIME","ids":ids,"counts":{"rows":len(root),"workshop":len(ids),"local":len(loaded),
                 "soft_closure_nodes":len(reach),"soft_closure_edges":len(edges)},
                 "subscribed_not_activated":sorted(reach-set(ids)),"file_sha256":sha(raw)}
    records=[]
    for prev in orig:
        wid=prev["WorkshopId"]
        r,s=(opt[k]["ids"].get(wid) for k in ("rich","safe"))
        reason="REVIEW_NOT_ENABLED"
        if wid=="3851110956" or wid=="2911269447":
            reason="BLOCKED_MISSING_HOME_AND_HARBOR_PREFAB"
        elif wid=="3218219821":
            reason="HELD_ARE_CONTENT_AND_DLC_GATE"
        elif wid in ("2772926011","3846835191"):
            reason="STEAM_SOFT_EDGE_SUBSCRIBED_NOT_ENABLED"
        elif r and not s:
            reason="PENDING_RICH_ONLY_DIAGNOSTIC_SAFE_EXCLUDES"
        elif s:
            reason="PENDING_RICH_AND_SAFE_EXACT_GATES"
        records.append(dict(WorkshopId=wid, Title=prev["Title"], OldManifestStatus=prev["ManifestActivationSnapshot"],
                            RichPosition=r or "", SafePosition=s or "", CurrentReview=reason))
    args.out.mkdir(parents=True,exist_ok=True)
    with (args.out/ROLLUP).open("w",encoding="utf-8",newline="") as dest:
        w=csv.DictWriter(dest,fieldnames=list(records[0]),lineterminator="\n")
        w.writeheader();w.writerows(records)
    with (args.out/TAR).open("wb") as f:
        with gzip.GzipFile(filename="",mode="wb",fileobj=f,mtime=0) as gz,tarfile.open(fileobj=gz,mode="w",format=tarfile.USTAR_FORMAT) as tar:
            for name,raw in sorted(hist.items()):
                i=tarfile.TarInfo(name);i.size=len(raw);i.mtime=0;i.mode=0o644
                tar.addfile(i,io.BytesIO(raw))
    for v in opt.values(): del v["ids"]
    source={"schema":1,"historical":{"archive":TAR,"sha256":sha((args.out/TAR).read_bytes()),
             "inner_files_sha256":{n:sha(data) for n,data in hist.items()},
             "public_catalog_rows":154,"outside_candidates":1581,"source_claim_rows":246},
            "current_candidate_receipt":opt, "steamworks":{"utc":steam["generated_utc"],"public_rows":30,
                    "all_soft_targets_verified_public_and_in_owner_readback":True,"private_support_count_only":12},
            "sources":provenance, "rollup":{"file":ROLLUP, "sha256":sha((args.out/ROLLUP).read_bytes()),"rows":len(records)},
            "ci":"https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48054998108",
            "ci_note":"Candidate receipt deliberately never claims CI passed; use live official run and exact SHA-bound artifacts."}
    (args.out/MANIFEST).write_text(json.dumps(source,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"old":154,"outside":1581,"steamworks":len(soft),"rich":opt["rich"],"safe":opt["safe"]},ensure_ascii=False))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",required=True,type=Path)
    p.add_argument("--history",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    p.add_argument("--audit-local",default=AUDIT,help="materialize source from an equivalent local commit if necessary")
    run(p.parse_args())
