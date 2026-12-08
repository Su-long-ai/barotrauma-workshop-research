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


def all_ntg_xml(moddir):
    values=defaultdict(list); files=[]
    for p in moddir.rglob("*.xml"):
        if p.name.lower()=="filelist.xml": continue
        tr=parse(p)
        if tr is None: continue
        count=0
        for node in tr.getroot().iter():
            if len(list(node))>0: continue
            key=node.attrib.get("identifier") or tag(node.tag)
            if not key or not str(key).lower().startswith("ntg."): continue
            val="".join(node.itertext()).strip()
            values[key].append({"file":str(p.relative_to(moddir)).replace("\\","/"),"value":val})
            count+=1
        if count: files.append({"path":str(p.relative_to(moddir)).replace("\\","/"),"ntg_entries":count})
    return values,files

def choose_source(entries):
    if not entries: return ""
    def score(e):
        v=e.get("value","")
        han=len(re.findall(r"[\u3400-\u4dbf\u4e00-\u9fff]",v))
        ascii_letters=len(re.findall(r"[A-Za-z]",v))
        return (han==0, ascii_letters, len(v))
    return max(entries,key=score).get("value","")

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

    root_ntg,root_ntg_files=all_ntg_xml(root)
    patch_ntg,patch_ntg_files=all_ntg_xml(patch)
    root_ntg_keys=set(root_ntg); patch_ntg_keys=set(patch_ntg)
    ntg_missing=sorted(root_ntg_keys-patch_ntg_keys)
    ntg_extra=sorted(patch_ntg_keys-root_ntg_keys)
    ntg_ph=[]
    for k in sorted(root_ntg_keys & patch_ntg_keys):
        src=choose_source(root_ntg[k])
        dst=choose_source(patch_ntg[k])
        if placeholders(src)!=placeholders(dst):
            ntg_ph.append({"key":k,"source":placeholders(src),"patch":placeholders(dst)})
    result={
      "root":{"workshop_id":"3689560523","meta":rmeta,"text_files":rf,"english_nonempty":len(en),"root_chinese_nonempty":len(rootzh),"ntg_xml_files":root_ntg_files,"ntg_unique_keys":len(root_ntg_keys)},
      "patch":{"workshop_id":"3723353679","meta":pmeta,"text_files":pf,"dependencies":pd,"chinese_nonempty":len(patchzh),"code_files":code_files,"ntg_xml_files":patch_ntg_files,"ntg_unique_keys":len(patch_ntg_keys)},
      "composition":{"covered":len(set(en)&set(composed)),"missing_count":len(missing),"coverage":round((len(en)-len(missing))/len(en),6) if en else 1.0,"missing_keys":missing,"placeholder_mismatches":ph,"patch_extra_keys":extra},
      "guide_pages":{"root_keys":len(root_ntg_keys),"patch_keys":len(patch_ntg_keys),"covered":len(root_ntg_keys & patch_ntg_keys),"missing_count":len(ntg_missing),"coverage":round((len(root_ntg_keys)-len(ntg_missing))/len(root_ntg_keys),6) if root_ntg_keys else None,"missing_keys":ntg_missing,"patch_extra_keys":ntg_extra,"placeholder_mismatches":ntg_ph}
    }
    result["pass"]=bool(en) and len(missing)==0 and len(ph)==0 and not code_files and len(root_ntg_keys)>100 and len(ntg_missing)==0 and len(ntg_ph)==0
    out=pathlib.Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({**result,"composition":{**result["composition"],"missing_keys":missing[:30],"patch_extra_keys":extra[:30]}},ensure_ascii=False,indent=2))
    if not result["pass"]: raise SystemExit(2)
if __name__=="__main__": main()
