#!/usr/bin/env python3
import argparse,csv,datetime,json,pathlib,re,xml.etree.ElementTree as ET

CJK=re.compile(r"[\u3400-\u9fff]")
LATIN=re.compile(r"[A-Za-z]{3,}")

def tn(tag): return str(tag).split("}")[-1]

def resolve_root(base,wid):
    raw=pathlib.Path(base)/wid
    if (raw/"filelist.xml").exists(): return raw
    fs=sorted(raw.rglob("filelist.xml"),key=lambda p:(len(p.parts),str(p).lower()))
    if not fs: raise FileNotFoundError(f"{wid}: no filelist.xml under {raw}")
    return fs[0].parent

def meta(root):
    r=ET.parse(root/"filelist.xml").getroot()
    return dict(r.attrib)

def text_entries(root, mode):
    out={}; sources=[]; errors=[]
    for p in pathlib.Path(root).rglob("*.xml"):
        try:r=ET.parse(p).getroot()
        except Exception as e:
            errors.append({"file":str(p.relative_to(root)),"error":repr(e)});continue
        rel=str(p.relative_to(root)).replace("\\","/")
        lang=(r.attrib.get("language") or r.attrib.get("Language") or "").lower()
        low=rel.lower()
        is_en=("english" in low or lang=="english" or lang.startswith("en"))
        is_cn=("chinese" in low or "simplified" in low or "schinese" in low or "中文" in lang)
        if (mode=="en" and not is_en) or (mode=="cn" and not is_cn): continue
        count=0
        for e in r.iter():
            if e is r or tn(e.tag).lower() in {"override","infotexts","texts","text"}: continue
            value="".join(e.itertext()).strip()
            if not value: continue
            key=tn(e.tag)
            out[key.lower()]={"key":key,"value":value,"file":rel}
            count+=1
        if count:sources.append({"file":rel,"entries":count,"language":lang})
    return out,sources,errors

def inline_items(root):
    items={};errors=[]
    for p in pathlib.Path(root).rglob("*.xml"):
        if p.name.lower()=="filelist.xml":continue
        try:r=ET.parse(p).getroot()
        except Exception as e:
            errors.append({"file":str(p.relative_to(root)),"error":repr(e)});continue
        rel=str(p.relative_to(root)).replace("\\","/")
        for e in r.iter():
            if tn(e.tag).lower()!="item":continue
            ident=(e.attrib.get("identifier") or "").strip()
            if not ident:continue
            rec=items.setdefault(ident.lower(),{"identifier":ident,"files":[],"name":"","description":""})
            rec["files"].append(rel)
            if e.attrib.get("name"):rec["name"]=e.attrib["name"].strip()
            if e.attrib.get("description"):rec["description"]=e.attrib["description"].strip()
    return items,errors

def inline_cn(root):
    items,_=inline_items(root);names=set();descs=set()
    for ident,r in items.items():
        if CJK.search(r.get("name","")):names.add(ident)
        if CJK.search(r.get("description","")):descs.add(ident)
    return names,descs

def baseline_ids(path):
    if not path:return set()
    p=pathlib.Path(path)
    if not p.exists():return set()
    with p.open(encoding="utf-8-sig",newline="") as f:
        return {str(r.get("identifier","")).lower() for r in csv.DictReader(f) if r.get("identifier")}

def kubek_report(root,support):
    en,ensrc,enerr=text_entries(root,"en")
    cn,cnsrc,cnerr=text_entries(support,"cn")
    ek=set(en);ck=set(cn)
    missing=sorted(ek-ck)
    retired=sorted(ck-ek)
    return {
      "meta":meta(root),"english_key_count":len(ek),"support_key_count":len(ck),
      "missing_keys":[{"key":en[k]["key"],"english":en[k]["value"],"source":en[k]["file"]} for k in missing],
      "retired_support_keys":[cn[k]["key"] for k in retired],
      "english_sources":ensrc,"support_sources":cnsrc,
      "parse_errors":enerr+cnerr,
      "pass":not missing and not enerr and not cnerr
    }

def ea_report(root,community_cn,delta,baseline,game_root=None):
    items,itemerr=inline_items(root)
    en,ensrc,enerr=text_entries(root,"en")
    c0,c0src,c0err=text_entries(game_root,"cn") if game_root else ({},[],[])
    c1,c1src,c1err=text_entries(community_cn,"cn")
    c2,c2src,c2err=text_entries(delta,"cn")
    cn={**c0,**c1,**c2}
    inline_name=set();inline_desc=set()
    for rr in (community_cn,delta):
        n,d=inline_cn(rr);inline_name|=n;inline_desc|=d
    visible={}
    for ident,rec in items.items():
        name_key=("entityname."+ident).lower();desc_key=("entitydescription."+ident).lower()
        name=(en.get(name_key,{}).get("value") or rec.get("name") or "").strip()
        desc=(en.get(desc_key,{}).get("value") or rec.get("description") or "").strip()
        # Only require translation for fields that contain natural-language Latin text.
        # Pure IDs/paths/numerics/helper entries stay outside the visible-English gate.
        needs_name=bool(LATIN.search(name))
        needs_desc=bool(LATIN.search(desc))
        if needs_name or needs_desc:
            visible[ident]={"identifier":rec["identifier"],"english_name":name,"english_description":desc,
                            "needs_name":needs_name,"needs_description":needs_desc,"files":sorted(set(rec["files"]))}
    missing=[]
    for ident,rec in visible.items():
        has_name=(("entityname."+ident).lower() in cn) or ident in inline_name
        has_desc=(("entitydescription."+ident).lower() in cn) or ident in inline_desc
        miss_name=rec["needs_name"] and not has_name
        miss_desc=rec["needs_description"] and not has_desc
        if miss_name or miss_desc:
            missing.append({**rec,"missing_name":miss_name,"missing_description":miss_desc})
    base=baseline_ids(baseline)
    current=set(items)
    return {
      "meta":meta(root),"current_item_count":len(current),"visible_english_item_count":len(visible),
      "baseline_item_count":len(base),"added_item_ids":sorted(current-base),"removed_item_ids":sorted(base-current),
      "game_cn_sources":c0src,"community_cn_sources":c1src,"delta_sources":c2src,"english_sources":ensrc,
      "missing_visible_items":missing,"missing_visible_item_count":len(missing),
      "parse_errors":itemerr+enerr+c0err+c1err+c2err,
      "pass":not missing and not (itemerr+enerr+c0err+c1err+c2err)
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--steam-content",required=True)
    ap.add_argument("--kubek-support",required=True)
    ap.add_argument("--ea-community-id",default="3736991687")
    ap.add_argument("--ea-delta",required=True)
    ap.add_argument("--ea-baseline-catalog")
    ap.add_argument("--game-root")
    ap.add_argument("--out",required=True)
    a=ap.parse_args()
    base=pathlib.Path(a.steam_content)
    kr=resolve_root(base,"3822006749")
    er=resolve_root(base,"2764968387")
    ecn=resolve_root(base,a.ea_community_id)
    report={
      "schema":1,"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
      "kubek":kubek_report(kr,pathlib.Path(a.kubek_support)),
      "enhanced_armaments":ea_report(er,ecn,pathlib.Path(a.ea_delta),a.ea_baseline_catalog,pathlib.Path(a.game_root) if a.game_root else None)
    }
    report["pass"]=report["kubek"]["pass"] and report["enhanced_armaments"]["pass"]
    out=pathlib.Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
      "pass":report["pass"],
      "kubek":{"meta":report["kubek"]["meta"],"english_keys":report["kubek"]["english_key_count"],"missing":len(report["kubek"]["missing_keys"]),"retired":len(report["kubek"]["retired_support_keys"])},
      "ea":{"meta":report["enhanced_armaments"]["meta"],"items":report["enhanced_armaments"]["current_item_count"],"visible":report["enhanced_armaments"]["visible_english_item_count"],"missing":report["enhanced_armaments"]["missing_visible_item_count"],"added":len(report["enhanced_armaments"]["added_item_ids"]),"removed":len(report["enhanced_armaments"]["removed_item_ids"])}
    },ensure_ascii=False,indent=2))

if __name__=="__main__":main()
