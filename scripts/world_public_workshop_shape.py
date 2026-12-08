"""Isolated 9-Workshop fixture. Uses only public Git bytes and synthetic IDs.

The four numeric placeholders are fixture labels, not Steam Workshop items.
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
PROFILE_NAME="QYZ_ONE_CLICK_PREPLAY_WORLD_WORKSHOP_SHAPE_V1.xml"
REFERENCE="QYZ_ONE_CLICK_PREPLAY_WORLD_NO_BT_V1.xml"
V2_PROFILE="929123b9e46d14f11a54551086a0736ec0b63572875e2ddf665955ca6d9d4a7a"
SYNTHETIC={
 "QYZ LuaCs Settings CN 1.0":("909999999901","QYZ_LuaCs_Settings_CN_1.0",[],False),
 "QYZ New Wrecks CN Runtime 1.0":("909999999902","QYZ_New_Wrecks_CN_Runtime_1.0",["Lua/Autorun/newwrecks_cn_runtime.lua"],True),
 "QYZ ADV Beacon CN Runtime 1.0":("909999999903","QYZ_ADV_Beacon_CN_Runtime_1.0",["Lua/Autorun/adv_beacon_cn_runtime.lua"],False),
 "QYZ T.S.M CN Delta 1.0":("909999999904","QYZ_TSM_CN_Delta_1.0",[],True),
}
def h(raw):
    return sha256(raw).hexdigest()

def plan():
    source=(RELEASE/"profiles"/REFERENCE).read_bytes()
    if h(source)!=V2_PROFILE:
        raise ValueError("unexpected first-playable base")
    el=ET.fromstring(source)
    el.set("name","QYZ technical 9-Workshop shape fixture - NOT FOR INSTALL")
    for child in el:
        if child.tag!="Local":
            continue
        wid,_,_,_=SYNTHETIC[child.get("name")]
        child.tag="Workshop"
        child.set("id",wid)
    if len(el.findall("Workshop"))!=9 or el.findall("Local"):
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

def verify_output(out):
    s=json.loads((out/"server.json").read_bytes())
    if s["status"]!="PASS" or s["profile_file_sha256"]!=h(plan()):
        raise ValueError("not the exact nine-Workshop fixture PASS")
    mats=s["normalized_load_order"]
    if len(mats)!=9 or any(r["entry_type"]!="Workshop" for r in mats):
        raise ValueError("actual fixture loader did not materialize nine Workshop slots")
    for r in mats:
        wid=r["workshop_id"]
        if wid in {rec[0] for rec in SYNTHETIC.values()} and r["manifest_workshop_id"]!=wid:
            raise ValueError("synthetic effective manifest identity did not reach runtime")
    marks=("[QYZ New Wrecks CN] runtime support loaded","[QYZ ADV CN] runtime support loaded")
    evidence={"schema":1,"status":"PASS","checked_out_sha":s["checked_out_sha"],"profile_sha256":h(plan()),
              "base_source_profile_sha256":V2_PROFILE,"scope":"Public-source fixed-byte content + nine Workshop slots with four synthetic IDs; no actual private Steam identity or client GUI claimed.",
              "terminal_evidence":{}}
    for p in ("server-conpty.log","server-reload-conpty.log"):
        t=(out/p).read_text("utf-8")
        if not all(m in t for m in marks) or not any("InternalsAwareAssembly" in ln and "T.S.M" in ln for ln in t.splitlines()):
            raise ValueError("needed C#/translation hooks did not actually execute")
        evidence["terminal_evidence"][p]=h((out/p).read_bytes())
    (out/"world-public-workshop-shape.json").write_text(json.dumps(evidence,indent=2)+"\n","utf-8")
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
        print("4 synthetic fixture paths built from public source; zero private inputs")
    elif action=="verify":
        verify_output(Path(sys.argv[2]))
    else:
        raise SystemExit("expected build, stage or verify")
