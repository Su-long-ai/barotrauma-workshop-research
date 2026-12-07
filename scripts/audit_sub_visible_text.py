#!/usr/bin/env python3
import argparse,gzip,json,pathlib,re,datetime,xml.etree.ElementTree as ET

VISIBLE_ATTRS={
    "text","label","description","displayname","customname",
    "custominteracttext","interacttext","tooltip","name"
}
ENGLISH_WORD=re.compile(r"(?<![A-Za-z])[A-Za-z]{3,}(?![A-Za-z])")
CJK=re.compile(r"[\u3400-\u9fff]")
TECHNICAL=re.compile(r"^(?:[A-Za-z0-9_.:/\\-]+)$")

def read_sub(path):
    b=path.read_bytes()
    if b[:2]==b"\x1f\x8b":
        b=gzip.decompress(b)
    return b

def likely_player_visible(tag,attr,value,root=False):
    a=attr.lower(); t=str(tag).split("}")[-1].lower()
    if a not in VISIBLE_ATTRS:return False
    if not value or len(value)>500:return False
    if root and a in {"name","description"}:return True
    if a in {"text","label","description","displayname","customname","custominteracttext","interacttext","tooltip"}:
        return True
    # name is noisy: retain only clearly custom/display-ish contexts, not every entity prefab.
    if a=="name" and t in {"submarine","textdisplay","custominterface","terminal","label","item"}:
        return True
    return False

def classify(value):
    en=bool(ENGLISH_WORD.search(value))
    cjk=bool(CJK.search(value))
    if en and not cjk:return "ENGLISH_ONLY"
    if en and cjk:return "MIXED"
    if cjk:return "CJK"
    return "NONLINGUISTIC"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("moddirs",nargs="+",type=pathlib.Path)
    ap.add_argument("--out",type=pathlib.Path,required=True)
    a=ap.parse_args()
    packages=[];all_hits=[]
    for moddir in a.moddirs:
        fl=moddir/"filelist.xml";meta={}
        if fl.exists():
            try:meta=dict(ET.parse(fl).getroot().attrib)
            except Exception:pass
        subfiles=list(moddir.rglob("*.sub"))
        pkg={"path":str(moddir),"meta":meta,"sub_files":len(subfiles),"parse_errors":[],"hits":[]}
        for p in subfiles:
            try:
                root=ET.fromstring(read_sub(p))
            except Exception as e:
                pkg["parse_errors"].append({"file":str(p.relative_to(moddir)),"error":repr(e)})
                continue
            rel=str(p.relative_to(moddir)).replace("\\","/")
            for idx,e in enumerate(root.iter()):
                isroot=(e is root)
                for attr,val in e.attrib.items():
                    val=(val or "").strip()
                    if not likely_player_visible(e.tag,attr,val,root=isroot):continue
                    cls=classify(val)
                    if cls not in {"ENGLISH_ONLY","MIXED"}:continue
                    hit={"package":meta.get("steamworkshopid") or meta.get("name") or moddir.name,
                         "file":rel,"tag":str(e.tag).split("}")[-1],"attribute":attr,
                         "value":val,"classification":cls}
                    pkg["hits"].append(hit);all_hits.append(hit)
        # exact duplicates are noise
        uniq=[];seen=set()
        for h in pkg["hits"]:
            k=(h["file"],h["tag"],h["attribute"],h["value"])
            if k not in seen:seen.add(k);uniq.append(h)
        pkg["hits"]=uniq
        pkg["english_only_count"]=sum(h["classification"]=="ENGLISH_ONLY" for h in uniq)
        pkg["mixed_count"]=sum(h["classification"]=="MIXED" for h in uniq)
        packages.append(pkg)
    report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "packages":packages,"total_hits":sum(len(x["hits"]) for x in packages)}
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"packages":[{"name":x["meta"].get("name"),"id":x["meta"].get("steamworkshopid"),
                                   "subs":x["sub_files"],"english_only":x["english_only_count"],
                                   "mixed":x["mixed_count"],"parse_errors":len(x["parse_errors"])}
                                  for x in packages]},ensure_ascii=False,indent=2))
if __name__=="__main__":main()
