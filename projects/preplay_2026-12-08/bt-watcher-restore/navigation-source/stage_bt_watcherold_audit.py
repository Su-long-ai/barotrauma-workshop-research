#!/usr/bin/env python3
"""Stage a local Watcherold identity-recovery experiment from official downloads.

Never publishes or redistributes anything. A fresh scratch output contains
copyrighted runtime files locally reconstructed from the official Steam donor;
do not upload that directory or expose it as an Actions artifact.
"""
from __future__ import annotations
import argparse
from datetime import datetime,timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
from xml.etree import ElementTree as ET

import audit_bt_monsterevent as core

BT_LIST="3944394b418542b6ce805ce50d9e735cec468b5b96f79cd661792be591e5d7db"
BT_EVENTS="289ce8313d0e6f81773240f3acb15d7ea2357949a42b0089c848892b677694cf"
DONOR_LIST="26d3d8b76439770b0b2949588275a90d2fa7d9268caa25222828181da9e994bc"
DONOR_PREFAB="aadd46bd645132bd91606c29879de8d3416487204a1e66ee46c2e339827028a8"
SOURCE_PLAN_SHA256="9b0a57c777666b8b421bae8a03cee315e1e72ef351a96a4f2cb253a6374ab94e"
PRE="Characters/Watcherold/"
SHEET=PRE+"Watcher.png"
PREFAB=PRE+"Watcherold.xml"
RAG=PRE+"Ragdolls/WatcheroldDefaultRagdoll.xml"
PROBE_NAME="QYZ Test Only - Historical Watcherold Identity"

def require(ok,msg):
    if not ok: raise ValueError(msg)

def stage_folder(out, sources,vanilla):
    # Scope this to a fresh single-use scratch path, not an actual game/profile.
    require(".." not in out.parts and out.name.startswith("bt-watcher-audit-"),"fresh named audit output only")
    require(not out.exists() and not out.is_symlink(),"will not overwrite output")
    require(out.parent.is_dir() and all(not x.is_symlink() for x in (out.parent,*out.parent.parents)),
            "audit output ancestry must be ordinary directories")
    require(not any(part.casefold() in {"steamapps","localmods","workshopmods",".git"} for part in out.resolve().parts),"game path is forbidden")
    require(not any((p/".git").exists() or (p/"DedicatedServer").exists() or (p/"DedicatedServer.exe").exists()
                    for p in (out.parent,*out.parent.parents)),"will not stage beneath a repository or game")
    require(not any(out.resolve().is_relative_to(s.resolve()) for s in (*sources,vanilla)),
            "audit output cannot be inside inputs")
    return out

def check_file(root,relative,expect):
    p=root/relative
    require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root.resolve()),"expected official source file missing")
    raw=p.read_bytes()
    require(sha256(raw).hexdigest()==expect,"official source fingerprint drift at "+relative)
    return raw

def load_inputs(bt, donor, source_plan):
    check_file(bt,"filelist.xml",BT_LIST)
    check_file(bt,core.MAIN,BT_EVENTS)
    check_file(donor,"filelist.xml",DONOR_LIST)
    require(core.attrs(ET.parse(bt/"filelist.xml").getroot()).get("modversion")=="1.0.282","BT version drift")
    d=core.attrs(ET.parse(donor/"filelist.xml").getroot())
    require(d.get("modversion")=="1.0.182" and d.get("steamworkshopid")==core.DONOR_ID,"donor version drift")
    require(source_plan["game_version"]=="1.15.34.1" and source_plan["donor_workshop_id"]==core.DONOR_ID,
            "source plan version drift")
    files=source_plan["files"]
    require(files.get(PREFAB)==DONOR_PREFAB and {PREFAB,RAG,SHEET}<=files.keys(),"incomplete pinned Watcherold footprint")
    expected_actual={p.relative_to(donor).as_posix() for p in (donor/PRE).rglob("*") if p.is_file()}
    require(expected_actual==set(files),"missing, duplicate, or unrecognized Donor footprint")
    for path in files:
        require(core.local_norm(path)==path and path.startswith(PRE),"unsafe donor plan path")
    contents={p:check_file(donor,p,h) for p,h in sorted(files.items())}
    species, _, _=core.identity(ET.fromstring(contents[PREFAB]))
    require(species=="Watcherold","would create an unplanned creature identity")
    # Ensure all BT occurrences are unchanged. Do not alias any other token.
    event_counts={}
    for row in core.xpath_rows(bt/core.MAIN):
        target=row["target"].casefold()
        if target in core.TARGETS: event_counts[target]=event_counts.get(target,0)+1
    require(event_counts=={"watcherold":15,"charybdisdol":1},"production event gate drift")
    return contents

def stage(bt,donor,vanilla,source_plan,out):
    out=stage_folder(out,(bt,donor),vanilla)
    contents=load_inputs(bt,donor,source_plan)
    # Preserve the complete official content; the Ragdoll's single original
    # self-reference is rebased to this isolated local test package. No art,
    # AI, combat parameters, spawning, loot or identity edits.
    old=("%ModDir:"+core.DONOR_ID+"%/"+SHEET).encode()
    new=("%ModDir%/"+SHEET).encode()
    before=contents[RAG]
    require(before.count(old)==1 and after_inverse(before,old,new),"donor ownership-path anchor not unique")
    contents[RAG]=before.replace(old,new,1)
    require(contents[RAG].replace(new,old,1)==before,"unexpected Ragdoll bytes changed")

    # Dedicated game depots do not carry client art/audio. Accept absent
    # PNG/OGG only if named verbatim by the contemporary vanilla Watcher,
    # and retain their client-byte status as NOT_TESTED (not PASS).
    stock_reference_files=(vanilla/"Content/Characters/Watcher").rglob("*.xml")
    known_stock_client_media={value.replace("\\","/")
                             for file in stock_reference_files for e in core.doc(file).iter()
                             for value in e.attrib.values() if value.startswith("Content/")}
    stock_refs=set()
    for relative, data in contents.items():
        if not relative.casefold().endswith(".xml"): continue
        for el in ET.fromstring(data).iter():
            for v in el.attrib.values():
                v=v.replace("\\","/")
                if v.startswith("%ModDir%/"):
                    require(v[len("%ModDir%/"):] in contents,"unresolved local stock input "+v)
                elif v.startswith("%ModDir:"):
                    raise ValueError("unresolved external package dependency")
                elif v.startswith("Content/") and "." in Path(v).name:
                    p,status=core.pool_path(vanilla,v)
                    if p is None:
                        require(v in known_stock_client_media and v.casefold().endswith((".png",".ogg")),
                                "unresolved input not named by stock Watcher "+v)
                        status="DECLARED_BY_CURRENT_VANILLA_WATCHER_CLIENT_BYTES_NOT_TESTED"
                    stock_refs.add((v,status))
    out.mkdir(mode=0o700)
    try:
        for p, raw in contents.items():
            target=out/p
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(raw)
        fl=ET.Element("contentpackage",{"name":PROBE_NAME,"corepackage":"False","modversion":"0.0.1","gameversion":"1.15.34.1"})
        ET.SubElement(fl,"Dependency",{"identifier":"barotraumatic","names":"Barotraumatic","ids":core.BT_ID,
                                       "isoptional":"False","order":"Below"})
        ET.SubElement(fl,"Character",{"file":"%ModDir%/"+PREFAB})
        ET.indent(fl)
        ET.ElementTree(fl).write(out/"filelist.xml",encoding="utf-8",xml_declaration=True)
        checked=core.Registered.apply("single-species audit overlay",out/"filelist.xml")
        require(len(checked.rows)==1 and not checked.unavailable and checked.rows[0]["species"]=="Watcherold",
                "one exact active species proof failed")
        require(core.hash_path(bt/core.MAIN)==BT_EVENTS and core.hash_path(bt/"filelist.xml")==BT_LIST,
                "official production input should never be modified")
    except Exception:
        shutil.rmtree(out)
        raise
    return {"status":"STATIC_RECOVERED_15_OF_16_FOCUS_OCCURRENCES_ONLY",
            "created_utc":datetime.now(timezone.utc).isoformat(),
            "game_version":"1.15.34.1","candidate_content_not_for_distribution":True,
            "package_name":PROBE_NAME,"output_filelist_sha256":core.hash_path(out/"filelist.xml"),
            "official_bt_filelist_sha256":BT_LIST,"official_untouched_bt_events_sha256":BT_EVENTS,
            "official_donor_filelist_sha256":DONOR_LIST,"donor_raw_assets":source_plan["files"],
            "technical_path_only_rebase":RAG,"stage_file_hashes":{p:sha256(b).hexdigest() for p,b in sorted(contents.items())},
            "vanilla_asset_reference_classification":sorted(stock_refs),
            "restored_exact_id":"Watcherold","still_unresolved":"Charybdisdol",
            "unrelated_additional_missing_species_not_changed":["WatcherWanderer","Yellowboy_hatchling"],
            "runtime":"NOT_RUN","client":"NOT_RUN","steam_modified":False}

def after_inverse(raw,old,new):
    return new not in raw and raw.replace(old,new,1).replace(new,old,1)==raw

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("bt","donor","vanilla","source-plan","out","receipt"):
        p.add_argument("--"+arg,type=Path,required=True)
    a=p.parse_args()
    require(not a.receipt.exists() and a.receipt.resolve().parent==a.out.resolve().parent,"receipt requires fresh adjacent scratch file")
    plan_raw=a.source_plan.read_bytes()
    require(sha256(plan_raw).hexdigest()==SOURCE_PLAN_SHA256,"pinned official source footprint drift")
    result=stage(a.bt,a.donor,a.vanilla,json.loads(plan_raw),a.out)
    a.receipt.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("status","restored_exact_id","still_unresolved","runtime","steam_modified")}))
if __name__=="__main__": main()
