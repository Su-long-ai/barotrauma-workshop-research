#!/usr/bin/env python3
import argparse,gzip,json,pathlib,re,datetime,xml.etree.ElementTree as ET

VISIBLE_ATTRS={
    "text","label","description","displayname","customname",
    "custominteracttext","interacttext","tooltip","name"
}
ENGLISH_WORD=re.compile(r"(?<![A-Za-z])[A-Za-z]{3,}(?![A-Za-z])")
CJK=re.compile(r"[\u3400-\u9fff]")

def read_sub(path):
    b=path.read_bytes()
    if b[:2]==b"\x1f\x8b": b=gzip.decompress(b)
    return b

def is_cn_lang(value):
    s=(value or "").lower().replace("_","").replace("-","").replace(" ","")
    return "simplifiedchinese" in s or s in {"chinese","schinese","zhcn","zhhans"}

def collect_cn_keys(roots):
    keys={}
    files=0
    for rootdir in roots:
        if not rootdir.exists(): continue
        for p in rootdir.rglob("*.xml"):
            low=str(p).lower()
            if p.name.lower()=="filelist.xml": continue
            # Avoid parsing arbitrary game content unless the path strongly suggests text/localization.
            path_hint=("text" in low or "local" in low or "chinese" in low)
            if not path_hint: continue
            try: root=ET.parse(p).getroot()
            except Exception: continue
            lang=(root.attrib.get("language") or root.attrib.get("Language") or "")
            if lang and not is_cn_lang(lang) and "chinese" not in low: continue
            if not lang and "chinese" not in low and "simplified" not in low: continue
            files+=1
            for e in root.iter():
                txt="".join(e.itertext()).strip()
                if not txt or not CJK.search(txt): continue
                candidates=[str(e.tag).split("}")[-1]]
                for a in ("tag","identifier","id","name"):
                    v=(e.attrib.get(a) or e.attrib.get(a.capitalize()) or "").strip()
                    if v: candidates.append(v)
                for key in candidates:
                    if key and key.lower() not in {"infotexts","texts","text","root"}:
                        keys.setdefault(key,{"sample":txt[:240],"file":str(p)})
    return keys,files

def likely_player_visible(tag,attr,value,root=False):
    a=attr.lower(); t=str(tag).split("}")[-1].lower()
    if a not in VISIBLE_ATTRS:return False
    if not value or len(value)>500:return False
    if root and a in {"name","description"}:return True
    if a in {"text","label","description","displayname","customname","custominteracttext","interacttext","tooltip"}:
        return True
    if a=="name" and t in {"submarine","textdisplay","custominterface","terminal","label","item"}:
        return True
    return False

def classify(value):
    en=bool(ENGLISH_WORD.search(value));cjk=bool(CJK.search(value))
    if en and not cjk:return "ENGLISH_ONLY"
    if en and cjk:return "MIXED"
    if cjk:return "CJK"
    return "NONLINGUISTIC"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("moddirs",nargs="+",type=pathlib.Path)
    ap.add_argument("--localization-root",action="append",default=[],type=pathlib.Path)
    ap.add_argument("--out",type=pathlib.Path,required=True)
    a=ap.parse_args()
    cn_keys,cn_files=collect_cn_keys(a.localization_root)
    packages=[];all_hits=[]
    for moddir in a.moddirs:
        fl=moddir/"filelist.xml";meta={}
        if fl.exists():
            try:meta=dict(ET.parse(fl).getroot().attrib)
            except Exception:pass
        subfiles=list(moddir.rglob("*.sub"))
        pkg={"path":str(moddir),"meta":meta,"sub_files":len(subfiles),"parse_errors":[],"hits":[]}
        for p in subfiles:
            try:root=ET.fromstring(read_sub(p))
            except Exception as e:
                pkg["parse_errors"].append({"file":str(p.relative_to(moddir)),"error":repr(e)});continue
            rel=str(p.relative_to(moddir)).replace("\\","/")
            for e in root.iter():
                isroot=(e is root);tag=str(e.tag).split("}")[-1]
                ignore_loc=str(e.attrib.get("IgnoreLocalization",e.attrib.get("ignorelocalization","false"))).lower()=="true"
                for attr,val in e.attrib.items():
                    val=(val or "").strip()
                    if not likely_player_visible(e.tag,attr,val,root=isroot):continue
                    cls=classify(val)
                    if cls not in {"ENGLISH_ONLY","MIXED"}:continue
                    resolved=False;resolution=None
                    # Current ItemLabel client code does TextManager.Get(value).Fallback(value)
                    # unless IgnoreLocalization=true. Resolve against actual Simplified-Chinese
                    # text keys from the installed game and downloaded packages.
                    if tag.lower()=="itemlabel" and attr.lower()=="text" and not ignore_loc and val in cn_keys:
                        resolved=True;resolution=cn_keys[val]
                    hit={"package_folder":moddir.name,
                         "declared_workshop_id":meta.get("steamworkshopid"),
                         "package":meta.get("steamworkshopid") or meta.get("name") or moddir.name,
                         "file":rel,"tag":tag,"attribute":attr,"value":val,
                         "classification":cls,"ignore_localization":ignore_loc,
                         "resolved_cn_key":resolved}
                    if resolution: hit["resolution"]=resolution
                    pkg["hits"].append(hit);all_hits.append(hit)
        uniq=[];seen=set()
        for h in pkg["hits"]:
            k=(h["file"],h["tag"],h["attribute"],h["value"],h["resolved_cn_key"])
            if k not in seen:seen.add(k);uniq.append(h)
        pkg["hits"]=uniq
        pkg["resolved_cn_key_count"]=sum(h["resolved_cn_key"] for h in uniq)
        pkg["english_fallback_count"]=sum(h["classification"]=="ENGLISH_ONLY" and not h["resolved_cn_key"] for h in uniq)
        pkg["mixed_fallback_count"]=sum(h["classification"]=="MIXED" and not h["resolved_cn_key"] for h in uniq)
        pkg["declared_id_mismatch"]=bool(meta.get("steamworkshopid") and meta.get("steamworkshopid")!=moddir.name)
        packages.append(pkg)
    report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "cn_localization_key_count":len(cn_keys),"cn_localization_files":cn_files,
            "packages":packages,"total_hits":sum(len(x["hits"]) for x in packages),
            "total_unresolved_english":sum(x["english_fallback_count"] for x in packages),
            "declared_id_mismatches":[{"folder":x["path"],"declared":x["meta"].get("steamworkshopid"),"name":x["meta"].get("name")}
                                      for x in packages if x["declared_id_mismatch"]]}
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"cn_keys":len(cn_keys),"cn_files":cn_files,
                      "packages":[{"name":x["meta"].get("name"),"folder":pathlib.Path(x["path"]).name,
                                   "declared_id":x["meta"].get("steamworkshopid"),"subs":x["sub_files"],
                                   "resolved_cn_keys":x["resolved_cn_key_count"],
                                   "english_fallback":x["english_fallback_count"],
                                   "mixed_fallback":x["mixed_fallback_count"],
                                   "declared_id_mismatch":x["declared_id_mismatch"],
                                   "parse_errors":len(x["parse_errors"])} for x in packages]},ensure_ascii=False,indent=2))
if __name__=="__main__":main()
