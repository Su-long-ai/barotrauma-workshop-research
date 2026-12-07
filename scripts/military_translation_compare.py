#!/usr/bin/env python3
import argparse,csv,json,re
from collections import defaultdict
from pathlib import Path
import xml.etree.ElementTree as ET

def tag(x):
    return x.rsplit("}",1)[-1] if "}" in x else x

def load_target_ids(catalog):
    with Path(catalog).open(encoding="utf-8-sig",newline="") as f:
        return {r["identifier"] for r in csv.DictReader(f) if r.get("identifier")}

def iter_xml(root):
    root=Path(root)
    for p in root.rglob("*.xml"):
        yield p

def scan_patch(root):
    root=Path(root)
    langs=defaultdict(set)
    files=[]
    errors=[]
    for p in iter_xml(root):
        try:
            xr=ET.parse(p).getroot()
        except Exception as e:
            errors.append({"path":str(p.relative_to(root)),"error":repr(e)})
            continue
        language=xr.attrib.get("language") or xr.attrib.get("Language") or ""
        rel=str(p.relative_to(root)).replace("\\","/")
        # Text files normally declare language on root. Some translation patches use textoverride
        # roots without a language; keep them under unspecified so they remain visible.
        child_tags=[tag(x.tag) for x in list(xr)]
        looks_text=bool(language) or any(
            t.lower().startswith(("entityname.","entitydescription.","afflictionname.","afflictiondescription.","jobname.","talentname.","talentdescription."))
            for t in child_tags
        )
        if looks_text:
            key=language or "(unspecified)"
            langs[key].update(child_tags)
            files.append({"path":rel,"language":key,"entries":len(child_tags),"unique":len(set(child_tags))})
    return langs,files,errors

def coverage(ids,tags):
    named={i for i in ids if "entityname."+i in tags}
    described={i for i in ids if "entitydescription."+i in tags}
    both=named&described
    anycov=named|described
    return {
        "target_items":len(ids),
        "name_count":len(named),
        "description_count":len(described),
        "both_count":len(both),
        "any_count":len(anycov),
        "neither_count":len(ids-anycov),
        "neither_sample":sorted(ids-anycov,key=str.lower)[:150]
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("target_catalog")
    ap.add_argument("patch_root")
    ap.add_argument("out")
    ap.add_argument("--target-name",default="target")
    ap.add_argument("--patch-name",default="translation")
    a=ap.parse_args()
    ids=load_target_ids(a.target_catalog)
    langs,files,errors=scan_patch(a.patch_root)
    result={
        "target":a.target_name,"patch":a.patch_name,
        "target_item_count":len(ids),
        "patch_localization_files":files,
        "parse_errors":errors,
        "languages":{k:{
            "unique_tags":len(v),
            "coverage":coverage(ids,v)
        } for k,v in sorted(langs.items())}
    }
    # Union all Chinese-declared files; replacement mods sometimes split Chinese files.
    zh=set()
    for k,v in langs.items():
        if "chinese" in k.lower() or "中文" in k.lower():
            zh.update(v)
    result["simplified_or_chinese_union"]={
        "unique_tags":len(zh),
        "coverage":coverage(ids,zh) if zh else coverage(ids,set())
    }
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
        "target":a.target_name,"patch":a.patch_name,
        "target_items":len(ids),
        "chinese":result["simplified_or_chinese_union"]
    },ensure_ascii=False,indent=2))

if __name__=="__main__": main()
