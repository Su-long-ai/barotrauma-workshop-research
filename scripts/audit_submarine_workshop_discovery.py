#!/usr/bin/env python3
from __future__ import annotations
import argparse, gzip, hashlib, json, os, pathlib, re, sys, xml.etree.ElementTree as ET

def sha256(p:pathlib.Path)->str:
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def strip_moddir(v:str)->str:
    v=v.replace("\\","/")
    v=re.sub(r"^%ModDir%/?","",v,flags=re.I)
    v=re.sub(r"^%WorkshopDir%/?","",v,flags=re.I)
    return v.lstrip("/")

def case_walk(root:pathlib.Path, rel:str):
    cur=root
    mismatches=[]
    for part in pathlib.PurePosixPath(rel).parts:
        if part in ("","."): continue
        exact=cur/part
        if exact.exists():
            cur=exact; continue
        if not cur.is_dir(): return None,mismatches+[{"component":part,"reason":"parent_not_directory"}]
        matches=[p for p in cur.iterdir() if p.name.lower()==part.lower()]
        if len(matches)==1:
            mismatches.append({"requested":part,"actual":matches[0].name,"parent":str(cur)})
            cur=matches[0]
        else:
            return None,mismatches+[{"component":part,"reason":"missing_or_ambiguous","parent":str(cur)}]
    return cur,mismatches

def audit(root:pathlib.Path, workshop_id:str)->dict:
    fl=root/"filelist.xml"
    if not fl.is_file(): raise SystemExit(f"{workshop_id}: missing filelist.xml")
    tree=ET.parse(fl); cp=tree.getroot()
    refs=[]
    for e in cp.iter():
        tag=e.tag.split("}")[-1]
        for k,v in e.attrib.items():
            if ".sub" not in v.lower(): continue
            rel=strip_moddir(v)
            exact=root/pathlib.PurePosixPath(rel)
            resolved,mismatches=case_walk(root,rel)
            refs.append({
                "tag":tag,"attribute":k,"raw":v,"relative":rel,
                "exact_exists":exact.exists(),
                "case_insensitive_resolved":str(resolved) if resolved else None,
                "case_mismatches":mismatches,
                "resolved_sha256":sha256(resolved) if resolved and resolved.is_file() else None,
                "resolved_size":resolved.stat().st_size if resolved and resolved.is_file() else None,
            })
    subs=[]
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix.lower()==".sub":
            meta=None; parse_error=None
            try:
                with gzip.open(p,"rb") as g:
                    subroot=ET.fromstring(g.read())
                meta={
                    "xml_tag":subroot.tag.split("}")[-1],
                    "name":subroot.attrib.get("name",""),
                    "type":subroot.attrib.get("type",""),
                    "tags":subroot.attrib.get("tags",""),
                    "class":subroot.attrib.get("class",""),
                    "gameversion":subroot.attrib.get("gameversion",""),
                    "price":subroot.attrib.get("price",""),
                    "tier":subroot.attrib.get("tier",""),
                }
            except Exception as e:
                parse_error=repr(e)
            subs.append({
                "relative":p.relative_to(root).as_posix(),
                "name":p.name,
                "size":p.stat().st_size,
                "sha256":sha256(p),
                "metadata":meta,
                "parse_error":parse_error
            })
    return {
        "schema":"qyz.submarine-workshop-discoverability.v1",
        "workshop_id":workshop_id,
        "contentpackage":{
            "name":cp.attrib.get("name",""),
            "modversion":cp.attrib.get("modversion",""),
            "gameversion":cp.attrib.get("gameversion",""),
            "steamworkshopid":cp.attrib.get("steamworkshopid",""),
            "filelist_sha256":sha256(fl),
        },
        "submarine_refs":refs,
        "sub_files":subs,
        "sub_ref_count":len(refs),
        "sub_file_count":len(subs),
        "all_declared_sub_paths_exact":bool(refs) and all(x["exact_exists"] for x in refs),
        "any_case_only_resolution":any((not x["exact_exists"]) and x["case_insensitive_resolved"] for x in refs),
        "platform":os.environ.get("RUNNER_OS",os.name)
    }

def main()->int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap=argparse.ArgumentParser()
    ap.add_argument("--content-root",type=pathlib.Path,required=True)
    ap.add_argument("--ids",nargs="+",required=True)
    ap.add_argument("--out",type=pathlib.Path,required=True)
    a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    result={}
    for wid in a.ids:
        result[wid]=audit(a.content_root/wid,wid)
    doc={"schema":"qyz.submarine-workshop-discoverability-batch.v1","packages":result}
    (a.out/"RESULT.json").write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(doc,ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__":raise SystemExit(main())
