#!/usr/bin/env python3
import argparse,csv,json,re
from pathlib import Path
import xml.etree.ElementTree as ET

def strip_ns(t):
    return t.rsplit("}",1)[-1] if "}" in t else t

def has_cjk(s):
    return bool(re.search(r"[\u3400-\u9fff]", s or ""))

def text_of(e):
    return "".join(e.itertext()).strip()

def scan(root):
    root=Path(root)
    langs={}
    direct={}
    parse_errors=[]
    for p in root.rglob("*.xml"):
        try:
            xr=ET.parse(p).getroot()
        except Exception as e:
            parse_errors.append({"path":str(p.relative_to(root)),"error":repr(e)})
            continue
        rel=str(p.relative_to(root)).replace("\\","/")
        lang=xr.attrib.get("language") or xr.attrib.get("Language") or ""
        if not lang:
            if re.search(r"(simplified|schinese|chinese|zh[-_]?cn|(^|[/_])sc([._/]|$))",rel,re.I):
                lang="Simplified Chinese"
            elif re.search(r"english",rel,re.I):
                lang="English"
        if lang:
            m=langs.setdefault(lang,{})
            for e in xr.iter():
                t=strip_ns(e.tag)
                tl=t.lower()
                if tl.startswith("entityname.") or tl.startswith("entitydescription."):
                    v=text_of(e)
                    if v: m[t]=v
        for e in xr.iter():
            if strip_ns(e.tag).lower()!="item": continue
            ident=e.attrib.get("identifier","")
            if not ident: continue
            rec=direct.setdefault(ident,{})
            for k in ("name","description"):
                v=e.attrib.get(k,"").strip()
                if v and k not in rec: rec[k]=v
    return langs,direct,parse_errors

def lower_map(d):
    return {k.lower():v for k,v in d.items()}

def resolve(catalog,target_root,patch_root=None):
    with Path(catalog).open(encoding="utf-8-sig",newline="") as f:
        ids=[r["identifier"] for r in csv.DictReader(f) if r.get("identifier")]
    target_langs,target_direct,target_errors=scan(target_root)
    patch_langs,patch_direct,patch_errors=scan(patch_root) if patch_root else ({},{},[])
    eng={}
    zh={}
    for lang,m in target_langs.items():
        if "english" in lang.lower(): eng.update(lower_map(m))
        if "chinese" in lang.lower() or "中文" in lang.lower(): zh.update(lower_map(m))
    for lang,m in patch_langs.items():
        if "chinese" in lang.lower() or "中文" in lang.lower(): zh.update(lower_map(m))
    rows=[]
    for ident in ids:
        il=ident.lower()
        td=target_direct.get(ident,{})
        pd=patch_direct.get(ident,{})
        en_name=eng.get("entityname."+il) or td.get("name","")
        en_desc=eng.get("entitydescription."+il) or td.get("description","")
        zh_name=zh.get("entityname."+il,"")
        zh_desc=zh.get("entitydescription."+il,"")
        if not zh_name:
            v=pd.get("name","")
            if has_cjk(v): zh_name=v
        if not zh_desc:
            v=pd.get("description","")
            if has_cjk(v): zh_desc=v
        # Native direct Chinese attributes are rare in bilingual target packages, but
        # honor them only when visibly CJK to avoid treating English attrs as translated.
        if not zh_name:
            v=td.get("name","")
            if has_cjk(v): zh_name=v
        if not zh_desc:
            v=td.get("description","")
            if has_cjk(v): zh_desc=v
        rows.append({
            "identifier":ident,
            "english_name":en_name,
            "english_description":en_desc,
            "chinese_name":zh_name,
            "chinese_description":zh_desc,
            "has_english_display":bool(en_name or en_desc),
            "missing_chinese_name":bool(en_name and not zh_name),
            "missing_chinese_description":bool(en_desc and not zh_desc),
        })
    return rows,{"target_parse_errors":target_errors,"patch_parse_errors":patch_errors}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("catalog")
    ap.add_argument("target_root")
    ap.add_argument("out_dir")
    ap.add_argument("--patch-root")
    ap.add_argument("--name",default="target")
    a=ap.parse_args()
    rows,meta=resolve(a.catalog,a.target_root,a.patch_root)
    out=Path(a.out_dir);out.mkdir(parents=True,exist_ok=True)
    fields=["identifier","english_name","english_description","chinese_name","chinese_description","has_english_display","missing_chinese_name","missing_chinese_description"]
    with (out/"ALL_CURRENT_ITEMS.csv").open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    missing=[r for r in rows if r["has_english_display"] and (r["missing_chinese_name"] or r["missing_chinese_description"])]
    with (out/"MISSING_VISIBLE_CN.csv").open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(missing)
    summary={
        "name":a.name,
        "current_items":len(rows),
        "items_with_english_display":sum(r["has_english_display"] for r in rows),
        "missing_visible_cn_items":len(missing),
        "missing_name_items":sum(r["missing_chinese_name"] for r in rows),
        "missing_description_items":sum(r["missing_chinese_description"] for r in rows),
        **meta
    }
    (out/"SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
