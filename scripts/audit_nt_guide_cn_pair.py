#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, pathlib, re, xml.etree.ElementTree as ET
from collections import defaultdict

PLACEHOLDER=re.compile(
    r"(?:"
    r"\{(?:[A-Za-z_][A-Za-z0-9_.:-]*|\d+)(?::[^{}\n]+)?\}"
    r"|\[[A-Za-z_][A-Za-z0-9_.:-]*\]"
    r"|%(?:\d+\$)?[-+#0-9.]*[sdif](?![A-Za-z])"
    r"|%\([A-Za-z_][A-Za-z0-9_.:-]*\)[sdif](?![A-Za-z])"
    r"|\$\{?[_A-Za-z]\w*\}?"
    r"|~[_A-Za-z][^~\n]*~"
    r")"
)
RUNTIME_BRACKET_NAMES={"amount","attacker","character","choices","container","count","crewmember","current","displayname","dist","identifier","item","limb","location","location1","location2","name","n","number","order","page","patient","percentage","place","player","range","reward","room","side","species","submarine","target","time","value","victim"}

def tag(t): return t.split("}")[-1]
def parse(path):
    try: return ET.parse(path)
    except Exception: return None
def lang(root):
    blob=" ".join(str(v) for k,v in root.attrib.items() if k.lower() in {"language","translatedname","name"}).lower()
    if any(x in blob for x in ("simplified chinese","simplifiedchinese","schinese","简体")): return "zh-Hans"
    if "english" in blob: return "en"
    if "chinese" in blob: return "zh"
    return "unknown"
def resolve(moddir,value):
    s=(value or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return moddir/pathlib.PurePosixPath(s)
def placeholders(value):
    out=[]
    for token in PLACEHOLDER.findall(value or ""):
        if token.startswith("[") and token.endswith("]"):
            low=token[1:-1].lower()
            if low not in RUNTIME_BRACKET_NAMES and not re.fullmatch(r"location\d+",low): continue
        out.append(token)
    return sorted(set(out))
def text_maps(moddir):
    fl=parse(moddir/"filelist.xml")
    langs=defaultdict(dict); files=[]; deps=[]
    if fl is None: return langs,files,deps,{}
    root=fl.getroot()
    meta={k.lower():v for k,v in root.attrib.items()}
    for el in root.iter():
        if tag(el.tag).lower()=="dependency":
            deps.append(dict(el.attrib))
        if tag(el.tag).lower()!="text" or not el.attrib.get("file"): continue
        p=resolve(moddir,el.attrib["file"]); tr=parse(p)
        if tr is None:
            files.append({"path":str(p.relative_to(moddir)),"language":"PARSE_ERROR","entries":0}); continue
        rr=tr.getroot(); lg=lang(rr); n=0
        for node in rr.iter():
            if node is rr or len(list(node))>0: continue
            key=node.attrib.get("identifier") or tag(node.tag)
            val="".join(node.itertext()).strip()
            if key: langs[lg][key]=val; n+=1
        files.append({"path":str(p.relative_to(moddir)).replace("\\","/"),"language":lg,"entries":n})
    return langs,files,deps,meta

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--steamlib",required=True);ap.add_argument("--out",required=True);a=ap.parse_args()
    root=pathlib.Path(a.steamlib)/"steamapps/workshop/content/602960/3689560523"
    patch=pathlib.Path(a.steamlib)/"steamapps/workshop/content/602960/3723353679"
    rm,rf,rd,rmeta=text_maps(root); pm,pf,pd,pmeta=text_maps(patch)
    en={k:v for k,v in rm.get("en",{}).items() if (v or "").strip()}
    rootzh={}
    for lg in ("zh-Hans","zh"): rootzh.update({k:v for k,v in rm.get(lg,{}).items() if (v or "").strip()})
    patchzh={}
    for lg in ("zh-Hans","zh"): patchzh.update({k:v for k,v in pm.get(lg,{}).items() if (v or "").strip()})
    composed=dict(rootzh);composed.update(patchzh)
    missing=sorted(set(en)-set(composed))
    ph=[]
    for k in sorted(set(en)&set(composed)):
        if placeholders(en[k])!=placeholders(composed[k]):
            ph.append({"key":k,"english":placeholders(en[k]),"chinese":placeholders(composed[k])})
    code_files=[]
    for p in patch.rglob("*"):
        if p.is_file() and p.suffix.lower() in {".lua",".cs",".dll"}:
            code_files.append(str(p.relative_to(patch)).replace("\\","/"))
    extra=sorted(set(patchzh)-set(en))
    result={
      "root":{"workshop_id":"3689560523","meta":rmeta,"text_files":rf,"english_nonempty":len(en),"root_chinese_nonempty":len(rootzh)},
      "patch":{"workshop_id":"3723353679","meta":pmeta,"text_files":pf,"dependencies":pd,"chinese_nonempty":len(patchzh),"code_files":code_files},
      "composition":{"covered":len(set(en)&set(composed)),"missing_count":len(missing),"coverage":round((len(en)-len(missing))/len(en),6) if en else 1.0,"missing_keys":missing,"placeholder_mismatches":ph,"patch_extra_keys":extra},
    }
    result["pass"]=bool(en) and len(missing)==0 and len(ph)==0 and not code_files
    out=pathlib.Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({**result,"composition":{**result["composition"],"missing_keys":missing[:30],"patch_extra_keys":extra[:30]}},ensure_ascii=False,indent=2))
    if not result["pass"]: raise SystemExit(2)
if __name__=="__main__": main()
