#!/usr/bin/env python3
"""Build a local Chinese DTV-N package from a freshly downloaded Workshop root.

No Workshop assets are stored in git. The output is generated at install/test time from the
subscribed source package. It patches player-visible literal text and rewrites LocalMods/DTV-N
linked-craft references to %ModDir% so the local package is self-contained.
"""
from __future__ import annotations
import argparse,copy,gzip,json,re,shutil,xml.etree.ElementTree as ET,zlib
from pathlib import Path

from fleet_scan_subs import decode_sub_bytes,local,attrs_ci,VISIBLE_TEXT_ATTRS,CJK_RE
def encode_sub(root: ET.Element, label: str) -> bytes:
    data = ET.tostring(root, encoding="utf-8", xml_declaration=False)
    if label == "gzip":
        return gzip.compress(data)
    if label == "zlib":
        return zlib.compress(data)
    if label in {"raw", "raw-deflate"}:
        return data if label == "raw" else zlib.compress(data, wbits=-zlib.MAX_WBITS)
    raise ValueError(f"unsupported .sub encoding for deterministic rewrite: {label}")

TRANSLATIONS={
    "Diver Propulsion Vehicle":"潜水推进载具",
    "This model is a heavily refitted version of the transport ships used by the descendants of Europa. It is equipped with a variety of modules and weaponry, and features an expanded hangar bay designed to accommodate drones and combat shuttles.":"本舰由木卫二后裔使用的运输舰深度改装而来，配备多种模块与武器，并扩建了机库，可容纳无人机和战斗穿梭艇。",
    "Fuel":"燃料",
    "Battery":"电池",
    "Coils":"线圈",
    "Recon":"侦察",
    "Bomber":"轰炸",
    "It is versatile, from recon, transport and combat, but it is disadvantageous for long-term operations due to its high battery consumption, and it is difficult to control, requiring a capable crew to operate it smoothly.":"该穿梭艇兼顾侦察、运输与战斗，但耗电较高，不利于长期作业，且操控难度较高，需要熟练船员才能稳定发挥。",
    "DEPTH CHARGE":"深水炸弹",
    "! CAUTION !":"！警告！",
    "N - 01 Shuttle":"N-01 穿梭艇",
    "This is a small, rugged reconnaissance drone. It is easy to control and offers a wide field of view, but it is slow and difficult to resupply.":"这是一架小型坚固的侦察无人机，操控简单、视野开阔，但速度较慢且补给不便。",
}
TARGET_SUBS={"DTV-N","Bomber Drone","N-01 Shuttle","Recon Drone","DPV - 1"}
LOCAL_DTV_RE=re.compile(r"^LocalMods[\\/]DTV-N[\\/](.+)$",re.I)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--source",required=True)
    ap.add_argument("--out",required=True)
    ap.add_argument("--manifest",required=True)
    a=ap.parse_args()
    source=Path(a.source);out=Path(a.out);manifest_path=Path(a.manifest)
    if not (source/"filelist.xml").exists():raise SystemExit("DTV-N source filelist.xml missing")
    shutil.rmtree(out,ignore_errors=True);shutil.copytree(source,out)

    replacements=[];rewrites=[];touched=[]
    for p in sorted(out.rglob("*.sub")):
        try:root,enc,_=decode_sub_bytes(p.read_bytes())
        except Exception:continue
        subname=attrs_ci(root).get("name","")
        changed=False
        for e in root.iter():
            for attr in list(e.attrib):
                key=str(attr).lower();value=e.attrib[attr]
                if key in VISIBLE_TEXT_ATTRS and value in TRANSLATIONS:
                    e.set(attr,TRANSLATIONS[value]);changed=True
                    replacements.append({"submarine":subname,"file":str(p.relative_to(out)).replace("\\","/"),
                                         "tag":local(e.tag),"attribute":key,"from":value,"to":TRANSLATIONS[value]})
                if local(e.tag)=="linkedsubmarine" and key in {"filepath","file","shuttlename","name"}:
                    m=LOCAL_DTV_RE.match(value.replace("\\","/"))
                    if m:
                        new=f"%ModDir%/{m.group(1)}"
                        e.set(attr,new);changed=True
                        rewrites.append({"submarine":subname,"from":value,"to":new})
        if changed:
            p.write_bytes(encode_sub(root,enc));touched.append(str(p.relative_to(out)).replace("\\","/"))

    ft=ET.parse(out/"filelist.xml");fr=ft.getroot()
    old_name=fr.attrib.get("name","")
    for k in list(fr.attrib):
        if k.lower() in {"steamworkshopid","expectedhash","installtime"}:
            del fr.attrib[k]
    fr.set("name","QYZ DTV-N CN Local")
    fr.set("gameversion","1.15.34.1")
    ET.indent(fr,space="  ");ft.write(out/"filelist.xml",encoding="utf-8",xml_declaration=True)

    missing=sorted(set(TRANSLATIONS)-{x["from"] for x in replacements})
    manifest={
        "source_workshop_id":"3851090051","source_package_name":old_name,
        "generated_package_name":"QYZ DTV-N CN Local",
        "translation_keys":len(TRANSLATIONS),"replacement_occurrences":len(replacements),
        "missing_translation_source_values":missing,"touched_sub_files":sorted(set(touched)),
        "linked_path_rewrites":rewrites,"replacements":replacements,
        "does_not_vendor_workshop_assets_in_git":True,
    }
    manifest["pass"]=not missing and len(replacements)>=18 and len(rewrites)>=4
    manifest_path.parent.mkdir(parents=True,exist_ok=True)
    manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in manifest.items() if k not in {"replacements","linked_path_rewrites"}},ensure_ascii=False,indent=2))
    if not manifest["pass"]:raise SystemExit(2)

if __name__=="__main__":
    main()
