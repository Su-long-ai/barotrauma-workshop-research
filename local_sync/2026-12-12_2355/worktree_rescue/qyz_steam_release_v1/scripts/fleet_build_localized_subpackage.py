#!/usr/bin/env python3
"""Generate a localized, isolated Local package from a freshly downloaded Workshop root.

Designed for fleet successors whose actual vessel is good but a small set of player-visible
literal strings blocks the Chinese-first gate. The source Workshop assets are copied only at
build/install time; git stores the recipe/config/evidence, not upstream assets.
"""
from __future__ import annotations
import argparse,copy,json,re,shutil,xml.etree.ElementTree as ET
from pathlib import Path

from fleet_scan_subs import decode_sub_bytes,local,attrs_ci,VISIBLE_TEXT_ATTRS
from fleet_build_s7_isolated_package import encode_sub, resolve_declared_file

SUB_TAGS={"submarine","submarinefile"}
FORBIDDEN_ROOT_TAGS={
    "jobs","job","character","randomevents","randomevent","missions","mission",
    "factions","faction","talents","talent","talenttrees","talenttree",
    "beaconstation","nonplayersubmarine","outpost","outpostmodule","outpostconfig",
    "locationtypes","locationtype","npcsets","npcset","npcconversations","npcconversation",
}

def load_targets(source:Path, root:ET.Element, wanted:set[str]):
    found={}
    entries={}
    for e in list(root):
        if local(e.tag) not in SUB_TAGS:continue
        p=resolve_declared_file(source,attrs_ci(e).get("file",""))
        if not p or not p.exists():continue
        try:r,enc,_=decode_sub_bytes(p.read_bytes())
        except Exception:continue
        name=attrs_ci(r).get("name","")
        if name in wanted:
            if name in found:raise SystemExit(f"duplicate target submarine {name}")
            found[name]=(p,r,enc);entries[name]=e
    missing=sorted(wanted-set(found))
    if missing:raise SystemExit(f"target submarines not found: {missing}")
    return found,entries

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--source",required=True)
    ap.add_argument("--out",required=True)
    ap.add_argument("--config",required=True)
    ap.add_argument("--manifest",required=True)
    a=ap.parse_args()
    source=Path(a.source);out=Path(a.out);cfg=json.loads(Path(a.config).read_text(encoding="utf-8"))
    wanted=set(cfg["target_submarines"]);translations=dict(cfg.get("translations",{}))
    allow_no_translation=bool(cfg.get("allow_no_translation",False))
    if not wanted:raise SystemExit("target_submarines must be non-empty")
    if not translations and not allow_no_translation:
        raise SystemExit("translations must be non-empty unless allow_no_translation=true")
    if not (source/"filelist.xml").exists():raise SystemExit("source filelist.xml missing")

    tree=ET.parse(source/"filelist.xml");root=tree.getroot()
    active_tags=[local(e.tag) for e in list(root)]
    forbidden=sorted(set(active_tags)&FORBIDDEN_ROOT_TAGS)
    if forbidden:raise SystemExit(f"refuse broad root isolation with world/campaign tags: {forbidden}")

    targets,entries=load_targets(source,root,wanted)
    shutil.rmtree(out,ignore_errors=True);shutil.copytree(source,out)

    replacements=[];touched=[]
    link_rewrites=dict(cfg.get("linked_submarine_path_rewrites",{}))
    applied_link_rewrites=[]
    for name,(srcp,parsed,enc) in targets.items():
        changed=False
        for e in parsed.iter():
            if local(e.tag)=="linkedsubmarine":
                for attr in list(e.attrib):
                    if str(attr).lower() not in {"filepath","file","shuttlename","name"}:
                        continue
                    value=e.attrib[attr]
                    normalized=value.replace("\\","/")
                    for old_prefix,new_prefix in link_rewrites.items():
                        old_norm=str(old_prefix).replace("\\","/")
                        if normalized.startswith(old_norm):
                            rewritten=str(new_prefix).replace("\\","/")+normalized[len(old_norm):]
                            e.set(attr,rewritten);changed=True
                            applied_link_rewrites.append({
                                "submarine":name,"file":str(srcp.relative_to(source)).replace("\\","/"),
                                "attribute":str(attr).lower(),"from":value,"to":rewritten
                            })
                            break
            for attr in list(e.attrib):
                key=str(attr).lower();value=e.attrib[attr]
                normalized_value=" ".join(value.split()).strip()
                if key in VISIBLE_TEXT_ATTRS and normalized_value in translations:
                    e.set(attr,translations[normalized_value]);changed=True
                    replacements.append({
                        "submarine":name,"file":str(srcp.relative_to(source)).replace("\\","/"),
                        "tag":local(e.tag),"attribute":key,"from":value,
                        "normalized_from":normalized_value,"to":translations[normalized_value]
                    })
        if changed:
            dst=out/srcp.relative_to(source)
            dst.write_bytes(encode_sub(parsed,enc))
            touched.append(str(srcp.relative_to(source)).replace("\\","/"))

    seen_sources={x.get("normalized_from",x["from"]) for x in replacements}
    missing=sorted(set(translations)-seen_sources)

    new_root=ET.Element(root.tag)
    for k,v in root.attrib.items():
        if k.lower() in {"steamworkshopid","expectedhash","installtime"}:continue
        new_root.set(k,v)
    new_root.set("name",cfg["generated_package_name"])
    if cfg.get("target_game_version"):
        new_root.set("gameversion",cfg["target_game_version"])

    kept=[]
    for e in list(root):
        t=local(e.tag)
        if t in SUB_TAGS:
            keep=False
            for name,entry in entries.items():
                if e is entry:
                    keep=True;break
            if not keep:continue
        new_root.append(copy.deepcopy(e));kept.append(t)
    ET.indent(new_root,space="  ")
    ET.ElementTree(new_root).write(out/"filelist.xml",encoding="utf-8",xml_declaration=True)

    removed_unselected_sub_files=[]
    if cfg.get("remove_unselected_sub_files",False):
        target_rel={p.relative_to(source).as_posix() for p,_,_ in targets.values()}
        for p in sorted(out.rglob("*.sub")):
            if p.relative_to(out).as_posix() not in target_rel:
                removed_unselected_sub_files.append(p.relative_to(out).as_posix())
                p.unlink()

    manifest={
        "source_workshop_id":cfg.get("source_workshop_id",""),
        "source_package_name":root.attrib.get("name",""),
        "generated_package_name":cfg["generated_package_name"],
        "target_submarines":sorted(wanted),
        "target_files":sorted(str(v[0].relative_to(source)).replace("\\","/") for v in targets.values()),
        "target_game_version":cfg.get("target_game_version",""),
        "translation_keys":len(translations),
        "replacement_occurrences":len(replacements),
        "missing_translation_source_values":missing,
        "linked_reference_rewrites":applied_link_rewrites,
        "expected_linked_reference_rewrites":int(cfg.get("expected_linked_reference_rewrites",0)),
        "removed_unselected_sub_files":removed_unselected_sub_files,
        "touched_sub_files":sorted(touched),
        "kept_content_types":sorted(set(kept)),
        "forbidden_source_content_types":forbidden,
        "does_not_vendor_workshop_assets_in_git":True,
        "replacements":replacements,
    }
    expected_min=int(cfg.get("expected_min_replacements",len(translations)))
    text_change_ok=(len(touched)==len(wanted)) if translations else allow_no_translation
    expected_links=int(cfg.get("expected_linked_reference_rewrites",0))
    manifest["pass"]=not missing and len(replacements)>=expected_min and text_change_ok and len(targets)==len(wanted) and len(applied_link_rewrites)>=expected_links
    Path(a.manifest).parent.mkdir(parents=True,exist_ok=True)
    Path(a.manifest).write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in manifest.items() if k!="replacements"},ensure_ascii=False,indent=2))
    if not manifest["pass"]:raise SystemExit(2)

if __name__=="__main__":
    main()
