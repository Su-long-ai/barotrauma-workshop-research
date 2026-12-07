#!/usr/bin/env python3
import argparse,csv,json,re,sys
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
    inline_cn_name=set()
    inline_cn_desc=set()
    for p in iter_xml(root):
        try:
            xr=ET.parse(p).getroot()
        except Exception as e:
            errors.append({"path":str(p.relative_to(root)),"error":repr(e)})
            continue
        language=xr.attrib.get("language") or xr.attrib.get("Language") or ""
        rel=str(p.relative_to(root)).replace("\\","/")
        # Translation packs can wrap hundreds of localization entries inside <Override>.
        # Scan all descendants rather than only direct root children.
        descendant_tags=[tag(x.tag) for x in xr.iter() if x is not xr]
        filename_cn=bool(re.search(r"(chinese|schinese|zh[-_]?cn|simplified|(^|[/_])sc([._/]|$))", rel, re.I))
        looks_text=bool(language) or filename_cn or any(
            t.lower().startswith(("entityname.","entitydescription.","afflictionname.","afflictiondescription.","jobname.","talentname.","talentdescription."))
            for t in descendant_tags
        )
        if looks_text:
            key=language or ("Simplified Chinese (filename)" if filename_cn else "(unspecified)")
            langs[key].update(descendant_tags)
            files.append({"path":rel,"language":key,"entries":len(descendant_tags),"unique":len(set(descendant_tags))})
        # Replacement translations sometimes duplicate the whole Item package and place
        # Chinese directly in Item name/description attributes instead of Text tags.
        for node in xr.iter():
            if tag(node.tag).lower()!="item":
                continue
            ident=node.attrib.get("identifier","")
            if not ident:
                continue
            if has_cjk(node.attrib.get("name","")):
                inline_cn_name.add(ident)
            if has_cjk(node.attrib.get("description","")):
                inline_cn_desc.add(ident)
    return langs,files,errors,inline_cn_name,inline_cn_desc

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

def has_cjk(s):
    return bool(re.search(r"[\u3400-\u9fff]", s or ""))

def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap=argparse.ArgumentParser()
    ap.add_argument("target_catalog")
    ap.add_argument("patch_root")
    ap.add_argument("out")
    ap.add_argument("--target-name",default="target")
    ap.add_argument("--patch-name",default="translation")
    a=ap.parse_args()
    ids=load_target_ids(a.target_catalog)
    langs,files,errors,inline_cn_name,inline_cn_desc=scan_patch(a.patch_root)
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
    tagcov=coverage(ids,zh) if zh else coverage(ids,set())
    direct_name=ids & inline_cn_name
    direct_desc=ids & inline_cn_desc
    tag_named={i for i in ids if "entityname."+i in zh}
    tag_desc={i for i in ids if "entitydescription."+i in zh}
    combined_name=tag_named|direct_name
    combined_desc=tag_desc|direct_desc
    combined_any=combined_name|combined_desc
    result["simplified_or_chinese_union"]={
        "unique_tags":len(zh),
        "tag_coverage":tagcov,
        "inline_chinese_name_count":len(direct_name),
        "inline_chinese_description_count":len(direct_desc),
        "combined_coverage":{
            "target_items":len(ids),
            "name_count":len(combined_name),
            "description_count":len(combined_desc),
            "both_count":len(combined_name&combined_desc),
            "any_count":len(combined_any),
            "neither_count":len(ids-combined_any),
            "neither_sample":sorted(ids-combined_any,key=str.lower)[:150]
        }
    }
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
        "target":a.target_name,"patch":a.patch_name,
        "target_items":len(ids),
        "chinese":result["simplified_or_chinese_union"]
    },ensure_ascii=False,indent=2))

if __name__=="__main__": main()
