"""Isolated expanded B0 21-Workshop fixture. Uses only public Git bytes and synthetic IDs.

The six numeric placeholders are fixture labels, not Steam Workshop items.
No private published item IDs, credentials, catalog data or downloaded private
bytes are read here. The CRLF variants are reproduced solely from public source.
"""
from pathlib import Path
from xml.etree import ElementTree as ET
from hashlib import sha256
import json
import os
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
RELEASE=ROOT/"release/steam-ready-v1"
PROFILE_NAME="QYZ_ONE_CLICK_PREPLAY_EXPANDED_B0_WORKSHOP_SHAPE_V1.xml"
REFERENCE="QYZ_ONE_CLICK_PREPLAY_EXPANDED_B0_V1.xml"
B0_PROFILE="3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad"
SYNTHETIC={
 "QYZ LuaCs Settings CN 1.0":("909999999901","QYZ_LuaCs_Settings_CN_1.0",[],False),
 "QYZ New Wrecks CN Runtime 1.0":("909999999902","QYZ_New_Wrecks_CN_Runtime_1.0",["Lua/Autorun/newwrecks_cn_runtime.lua"],True),
 "QYZ ADV Beacon CN Runtime 1.0":("909999999903","QYZ_ADV_Beacon_CN_Runtime_1.0",["Lua/Autorun/adv_beacon_cn_runtime.lua"],False),
 "QYZ T.S.M CN Delta 1.0":("909999999904","QYZ_TSM_CN_Delta_1.0",[],True),
 "QYZ BetterHealthUI CN Delta 2.3.0.2":("909999999905","QYZ_BetterHealthUI_CN_Delta_2.3.0.2",[],True),
 "QYZ Kubek CN Full 3.5.6":("909999999906","QYZ_Kubek_CN_Full_3.5.6",[],True),
}
def h(raw):
    return sha256(raw).hexdigest()

def plan(source=None):
    source=(RELEASE/"profiles"/REFERENCE).read_bytes() if source is None else source
    if h(source)!=B0_PROFILE:
        raise ValueError("unexpected first-playable base")
    el=ET.fromstring(source)
    el.set("name","QYZ technical B0 21-Workshop shape fixture - NOT FOR INSTALL")
    for child in el:
        if child.tag!="Local":
            continue
        wid,_,_,_=SYNTHETIC[child.get("name")]
        child.tag="Workshop"
        child.set("id",wid)
    if len(el.findall("Workshop"))!=21 or el.findall("Local"):
        raise ValueError("not the expected public fixture activation order")
    ET.indent(el)
    return ET.tostring(el,encoding="utf-8",xml_declaration=True)

def prepared_library(folder):
    tmp=Path(os.environ["RUNNER_TEMP"]).resolve()
    if os.environ.get("GITHUB_ACTIONS")!="true" or os.environ.get("RUNNER_OS")!="Windows" or not folder.resolve().is_relative_to(tmp):
        raise ValueError("fixture may only stage in an ephemeral Windows runner")
    if (RELEASE/"profiles"/PROFILE_NAME).read_bytes()!=plan():
        raise ValueError("fixture profile drift")
    out=folder/"steamapps"/"workshop"/"content"/"602960"
    tags={}
    for name,(wid,rel,lua,old_style) in SYNTHETIC.items():
        bundle=RELEASE/"workshop_packages"/rel
        target=out/wid
        target.mkdir(parents=True,exist_ok=False)
        pick=("filelist.xml","Texts/SimplifiedChinese.xml",*lua)
        digests={}
        for file in pick:
            src=(bundle/file).read_bytes()
            if src.startswith(bytes.fromhex("efbbbf")):
                raise ValueError("unexpected source BOM")
            p=target/file;p.parent.mkdir(parents=True,exist_ok=True)
            active=src.replace(bytes((13,10)),bytes((10,))).replace(bytes((10,)),bytes((13,10))) if old_style else src
            if file=="filelist.xml":
                # In-game Workshop import inserts this identity on the same element.
                # Preserve every actual child and dependency path.
                el=ET.fromstring(active)
                if el.attrib.get("steamworkshopid") not in {None,"","0"}:
                    raise ValueError("public local input unexpectedly bears a Workshop ID")
                pat=br"<contentpackage(?=\s|>)"
                active,n=re.subn(pat,b'<contentpackage steamworkshopid="'+wid.encode()+b'"',active,count=1)
                if n!=1:
                    raise ValueError("failed to project synthetic identity")
            p.write_bytes(active)
            digests[file]={"original_public_tree_file_sha256":h(src),"synthetic_runner_file_sha256":h(active)}
        tags[name]={"synthetic_id":wid,"actual_workshop_id":None,"files":digests}
    return tags

def planned_ids(include_synthetic=True):
    fake={p[0] for p in SYNTHETIC.values()}
    values=[p.get("id") for p in ET.fromstring(plan()).findall("Workshop")]
    assert len(set(values))==21 and fake <= set(values) and "3848036735" not in values
    return values if include_synthetic else [x for x in values if x not in fake]


def verify_output(out):
    s=json.loads((out/"server.json").read_bytes())
    expected_h=h(plan())
    if (s["status"]!="PASS" or s["profile_file_sha256"]!=expected_h or
            s["checked_out_sha"]!=os.environ["GITHUB_SHA"] or s["profile_entries"]!=22):
        raise ValueError("not an exact Windows B0 Workshop fixture PASS")
    mats=s["normalized_load_order"]
    want=planned_ids()
    if [r["workshop_id"] for r in mats]!=want or any(r["entry_type"]!="Workshop" for r in mats):
        raise ValueError("all twenty-one Workshop roles and exact positions must reach the loader")
    staged=json.loads((out/"synthetic_mapping_receipt.json").read_bytes())
    if len(staged)!=6 or any(r["actual_workshop_id"] is not None for r in staged.values()):
        raise ValueError("a staged identity was not synthetic")
    synthetic={r["synthetic_id"]:r for r in staged.values()}
    for r in mats:
        wid=r["workshop_id"]
        if wid in synthetic and (r["manifest_workshop_id"]!=wid or
                r["filelist_sha256"]!=synthetic[wid]["files"]["filelist.xml"]["synthetic_runner_file_sha256"]):
            raise ValueError("synthetic effective manifest identity/filelist did not reach runtime")
    deps=s["filelist_dependency_checks"]
    if not deps or not all(d["pass"] for d in deps) or s["package_payload_drift_before_reload"]:
        raise ValueError("dependency gate or package stability gate failed")
    fresh=s["fresh_windows_lifecycle"]; reload=s["reload_windows_lifecycle"]
    before=s.get("reloaded_save_input")
    if not before or before not in fresh["fresh_campaign_save_receipts"] or not reload["listed_save_path_and_sha256_match"]:
        raise ValueError("save identity mismatch")
    if not fresh["fresh_campaign_confirmed"] or not reload["campaign_reload_confirmed"]:
        raise ValueError("missing actual campaign creation/reload")
    evidence={"schema":1,"status":"PASS","checked_out_sha":s["checked_out_sha"],"profile_sha256":expected_h,
              "base_source_profile_sha256":B0_PROFILE,"active_workshop_slots":21,"public_slots":15,
              "synthetic_slots":6,"filelist_dependency_checks":len(deps),"requested_vessel":s["requested_submarine"],
              "scope":"Public-source synthetic-ID manifest / server configuration, not Steam private identity download, not GUI.",
              "same_save_sha256":before["sha256"],"terminal_evidence":{}}
    marks={"LuaCs":r"LuaCs running state entered","TSM":r"Instantiating[^\n]{0,150}TSM|Lua/Autorun/tsm_reload\.lua",
           "New Wrecks CN":r"\[QYZ New Wrecks CN\] runtime support loaded","ADV CN":r"\[QYZ ADV CN\] runtime support loaded",
           "Enhanced Loading":r"Compiling assembly[^\n]+ContentPackage Enhanced Loading",
           "Kubek":r"\[Kubek's Advanced AI\]\s+Log file:",
           "Bastion":r"\bInstantiating Bastion(?:RoundStartSync|PowerDispatch)\b"}
    for log,row in (("server-conpty.log",fresh),("server-reload-conpty.log",reload)):
        raw=(out/log).read_bytes()
        t=raw.decode("utf-8",errors="replace")
        markers={k:bool(re.search(v,t,re.I)) for k,v in marks.items()}
        if not all(markers.values()) or any(q in t for q in ("Creating hulls between docking ports failed","ContentPackage Barotrauma Performance & Anti-Rubberband")):
            raise ValueError("required runtime hooks missing or forbidden errors")
        if (any(row[f] is not True for f in ("actual_round_submarine_confirmed","requested_submarine_confirmed")) or
                row["normal_exit_code"]!=0 or row["round_sustained_seconds"]<20 or row["material_errors"]):
            raise ValueError("lifecycle test not clean")
        evidence["terminal_evidence"][log]={"sha256":h(raw),"markers":markers,"round_s":row["round_sustained_seconds"],
                                             "exit":row["normal_exit_code"]}
    (out/"expanded-public-workshop-shape.json").write_text(json.dumps(evidence,indent=2)+"\n","utf-8")
    print(json.dumps(evidence))

if __name__=="__main__":
    action=sys.argv[1]
    if action=="build":
        p=RELEASE/"profiles"/PROFILE_NAME
        p.write_bytes(plan())
        print(h(plan()))
    elif action=="stage":
        out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
        data=prepared_library(Path(sys.argv[2]))
        (out/"synthetic_mapping_receipt.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n","utf-8")
        public=planned_ids(False)
        if len(public)!=15:
            raise ValueError("only the fifteen public source Workshop items may contact Steam")
        (out/"public_workshop_ids.txt").write_text("".join(item+"\n" for item in public),encoding="ascii")
        print("Six synthetic fixture paths built from public source; zero private inputs")
    elif action=="verify":
        verify_output(Path(sys.argv[2]))
    else:
        raise SystemExit("expected build, stage or verify")
