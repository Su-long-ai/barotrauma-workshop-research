#!/usr/bin/env python3
"""Build a runtime-only isolated RCP package containing the S-7 carrier support surface.

The source Workshop root is copied so referenced textures/assets remain available, but filelist.xml
is reduced to non-campaign support definitions plus the S-7 and its recursively linked craft.
LinkedSubmarine LocalMods/... references are rewritten to %ModDir%/... so the isolated package is
self-contained. This script does not redistribute Workshop content; CI creates the package only
from a freshly downloaded source root.
"""
from __future__ import annotations

import argparse
import copy
import gzip
import json
import re
import shutil
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

from fleet_scan_subs import decode_sub_bytes, local, attrs_ci

KEEP_SUPPORT_TAGS = {
    "dependency", "item", "afflictions", "particles", "text", "uistyle",
    "sounds", "sound", "decals", "decal", "structure",
}
TARGET_NAME = "RCP - S-7 SWARMER"
LOCALMODS_RE = re.compile(r"^LocalMods[\\/](.+)$", re.I)

def resolve_declared_file(source: Path, value: str) -> Path | None:
    v=(value or "").replace("\\","/").strip()
    for prefix in ("%ModDir%/","%ModDir%\\"):
        if v.lower().startswith(prefix.lower()):
            v=v[len(prefix):]
            break
    if v.lower().startswith("localmods/"):
        v=v.split("/",2)[-1] if v.count("/")>=2 else v.split("/",1)[-1]
    direct=source / v
    if direct.exists():
        return direct
    base=Path(v).name.lower()
    matches=[p for p in source.rglob("*") if p.is_file() and p.name.lower()==base]
    return matches[0] if len(matches)==1 else None

def encode_sub(root: ET.Element, label: str) -> bytes:
    data=ET.tostring(root,encoding="utf-8",xml_declaration=False)
    if label=="gzip":
        return gzip.compress(data)
    if label=="zlib":
        return zlib.compress(data)
    if label in {"raw","raw-deflate"}:
        return data if label=="raw" else zlib.compress(data,wbits=-zlib.MAX_WBITS)
    raise ValueError(f"unsupported .sub encoding for deterministic rewrite: {label}")

def find_target_sub(source: Path, filelist_root: ET.Element) -> tuple[ET.Element,Path]:
    candidates=[]
    for e in list(filelist_root):
        if local(e.tag) not in {"submarine","submarinefile"}:
            continue
        p=resolve_declared_file(source,attrs_ci(e).get("file",""))
        if not p or not p.exists():
            continue
        try:
            root,_,_=decode_sub_bytes(p.read_bytes())
        except Exception:
            continue
        name=attrs_ci(root).get("name","")
        if name==TARGET_NAME:
            return e,p
        if TARGET_NAME.lower() in (attrs_ci(e).get("file","").lower()):
            candidates.append((e,p))
    if len(candidates)==1:
        return candidates[0]
    raise SystemExit(f"could not uniquely resolve {TARGET_NAME}; fallback candidates={[(str(p)) for _,p in candidates]}")

def patch_linked_subs(source: Path, out: Path, target_rel: Path, manifest: dict):
    queue=[target_rel]
    seen=set()
    while queue:
        rel=queue.pop(0)
        key=str(rel).replace("\\","/").lower()
        if key in seen:
            continue
        seen.add(key)
        dst=out/rel
        if not dst.exists():
            raise SystemExit(f"isolated linked sub missing after copy: {rel}")
        root,label,_=decode_sub_bytes(dst.read_bytes())
        changed=False
        for e in root.iter():
            if local(e.tag)!="linkedsubmarine":
                continue
            for attr in list(e.attrib):
                if attr.lower() not in {"filepath","file","shuttlename","name"}:
                    continue
                value=e.attrib.get(attr,"")
                m=LOCALMODS_RE.match(value.replace("\\","/"))
                if not m or not value.lower().endswith(".sub"):
                    continue
                wanted=Path(m.group(1))
                src=source/wanted
                if not src.exists():
                    matches=[p for p in source.rglob("*.sub") if p.name.lower()==wanted.name.lower()]
                    if len(matches)!=1:
                        raise SystemExit(f"cannot resolve linked craft {value}; matches={[str(x) for x in matches]}")
                    src=matches[0]
                craft_dst=out/wanted
                craft_dst.parent.mkdir(parents=True,exist_ok=True)
                if not craft_dst.exists():
                    shutil.copy2(src,craft_dst)
                new=f"%ModDir%/{str(wanted).replace(chr(92),'/')}"
                e.set(attr,new)
                manifest["rewrites"].append({"sub":str(rel).replace("\\","/"),"from":value,"to":new,"source":str(src.relative_to(source)).replace("\\","/")})
                queue.append(wanted)
                changed=True
        if changed:
            dst.write_bytes(encode_sub(root,label))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--source",required=True)
    ap.add_argument("--out",required=True)
    ap.add_argument("--manifest",required=True)
    a=ap.parse_args()
    source=Path(a.source);out=Path(a.out);manifest_path=Path(a.manifest)
    if not (source/"filelist.xml").exists():
        raise SystemExit("source filelist.xml missing")
    shutil.rmtree(out,ignore_errors=True)
    shutil.copytree(source,out)

    tree=ET.parse(source/"filelist.xml");root=tree.getroot()
    target_entry,target_src=find_target_sub(source,root)
    target_rel=target_src.relative_to(source)
    target_dst=out/target_rel

    manifest={
        "source_root":source.name,
        "package_name":"RCP S-7 Isolated",
        "target_submarine":TARGET_NAME,
        "target_source_file":str(target_rel).replace("\\","/"),
        "kept_entries":[],
        "dropped_entry_counts":{},
        "rewrites":[],
    }

    new_root=ET.Element(root.tag)
    for k,v in root.attrib.items():
        if k.lower() in {"steamworkshopid","expectedhash","installtime"}:
            continue
        new_root.set(k,v)
    new_root.set("name","RCP S-7 Isolated")

    kept_sub_sources={str(target_rel).replace("\\","/").lower()}
    for e in list(root):
        t=local(e.tag)
        if t in KEEP_SUPPORT_TAGS:
            new_root.append(copy.deepcopy(e))
            manifest["kept_entries"].append({"type":t,"file":attrs_ci(e).get("file","")})
            continue
        if e is target_entry:
            ee=copy.deepcopy(e)
            # The copied Workshop tree retains the same relative target path.
            for k in list(ee.attrib):
                if k.lower()=="file":
                    ee.set(k,f"%ModDir%/{str(target_rel).replace(chr(92),'/')}")
            new_root.append(ee)
            manifest["kept_entries"].append({"type":"submarine","file":str(target_rel).replace("\\","/"),"name":TARGET_NAME})
            continue
        manifest["dropped_entry_counts"][t]=manifest["dropped_entry_counts"].get(t,0)+1

    patch_linked_subs(source,out,target_rel,manifest)

    # Register recursively copied linked craft as submarine entries if the original package declared them.
    rewrite_sources={x["source"].lower() for x in manifest["rewrites"]}
    for e in list(root):
        if local(e.tag) not in {"submarine","submarinefile"}:
            continue
        p=resolve_declared_file(source,attrs_ci(e).get("file",""))
        if not p:
            continue
        rel=str(p.relative_to(source)).replace("\\","/")
        if rel.lower() not in rewrite_sources or rel.lower() in kept_sub_sources:
            continue
        ee=copy.deepcopy(e)
        for k in list(ee.attrib):
            if k.lower()=="file":
                # Linked path destination is determined by the rewrite target, not necessarily source rel.
                matches=[x for x in manifest["rewrites"] if x["source"].lower()==rel.lower()]
                if matches:
                    ee.set(k,matches[0]["to"])
        new_root.append(ee)
        kept_sub_sources.add(rel.lower())
        manifest["kept_entries"].append({"type":"submarine_linked_craft","source":rel})

    ET.indent(new_root,space="  ")
    ET.ElementTree(new_root).write(out/"filelist.xml",encoding="utf-8",xml_declaration=True)

    # Verify campaign/world injections are absent from the generated filelist.
    forbidden={"jobs","job","character","randomevents","randomevent","talents","talent","talenttrees","talenttree","beaconstation","nonplayersubmarine","missions","mission","factions","faction"}
    active=[local(e.tag) for e in list(new_root)]
    bad=sorted(set(active)&forbidden)
    if bad:
        raise SystemExit(f"forbidden isolated content tags survived: {bad}")
    manifest["active_content_counts"]={t:active.count(t) for t in sorted(set(active))}
    manifest["forbidden_active_tags"]=bad
    manifest["pass"]=not bad and any(x.get("name")==TARGET_NAME for x in manifest["kept_entries"])
    manifest_path.parent.mkdir(parents=True,exist_ok=True)
    manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(manifest,ensure_ascii=False,indent=2))
    if not manifest["pass"]:
        raise SystemExit(2)

if __name__=="__main__":
    main()
