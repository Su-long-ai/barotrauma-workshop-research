#!/usr/bin/env python3
import argparse,datetime,json,pathlib,re,shutil,xml.etree.ElementTree as ET

ROOT_ID="3822006749"
TARGET_MODVERSION="3.5.4"
TARGET_GAMEVERSION="1.15.34.1"
PACKAGE_NAME="QYZ Kubek CN Full 3.5.4"

def tn(t): return str(t).split("}")[-1]

def resolve(md,s):
    s=(s or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return md/pathlib.PurePosixPath(s)

def leaf_map(path):
    tr=ET.parse(path); root=tr.getroot(); out={}
    for n in root.iter():
        if n is root or len(list(n))>0: continue
        key=n.attrib.get("identifier") or tn(n.tag)
        out[key]="".join(n.itertext()).strip()
    return out,root.attrib

def collect_english(root):
    fl=ET.parse(root/"filelist.xml").getroot(); out={}; sources=[]
    for e in fl.iter():
        if tn(e.tag).lower()!="text" or not e.attrib.get("file"): continue
        p=resolve(root,e.attrib["file"])
        if not p.exists(): continue
        try:m,a=leaf_map(p)
        except Exception: continue
        blob=(" ".join(str(x) for x in a.values())+" "+str(p)).lower()
        if "english" not in blob: continue
        out.update(m); sources.append(str(p.relative_to(root)).replace("\\","/"))
    return out,sources

def placeholders(s):
    out=[]
    for p in (r"\[[A-Za-z0-9_.-]+\]",r"\{[A-Za-z0-9_.:-]+\}",r"%[sdifq]"):
        out.extend(re.findall(p,s or ""))
    return sorted(out)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=pathlib.Path)
    ap.add_argument("previous",type=pathlib.Path)
    ap.add_argument("output",type=pathlib.Path)
    ap.add_argument("--report",type=pathlib.Path,required=True)
    a=ap.parse_args()
    root=a.root.resolve(); prev=a.previous.resolve(); out=a.output.resolve(); report=a.report.resolve()
    meta=ET.parse(root/"filelist.xml").getroot().attrib
    if meta.get("steamworkshopid") not in ("",ROOT_ID):
        raise SystemExit("wrong root: "+json.dumps(meta))
    en,sources=collect_english(root)
    prev_map,_=leaf_map(prev/"Texts"/"SimplifiedChinese.xml")
    missing=sorted(set(en)-set(prev_map)); retired=sorted(set(prev_map)-set(en))
    carried={k:prev_map[k] for k in en if k in prev_map}
    ph_errors=[]
    for k in sorted(carried):
        if placeholders(en[k])!=placeholders(carried[k]):
            ph_errors.append({"key":k,"english":placeholders(en[k]),"chinese":placeholders(carried[k])})
    rec={
      "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
      "root_modversion":meta.get("modversion",""),"root_gameversion":meta.get("gameversion",""),
      "root_keys":len(en),"previous_keys":len(prev_map),"carried_keys":len(carried),
      "english_sources":sources,"missing_keys":missing,"retired_keys":retired,
      "missing_english":{k:en[k] for k in missing},"placeholder_errors":ph_errors,
      "target_package":PACKAGE_NAME
    }
    rec["pass"]=(meta.get("modversion")==TARGET_MODVERSION and meta.get("gameversion")==TARGET_GAMEVERSION and not missing and not ph_errors and bool(en))
    if rec["pass"]:
        if out.exists(): shutil.rmtree(out)
        (out/"Texts").mkdir(parents=True)
        rr=ET.Element("infotexts",{"language":"Simplified Chinese","nowhitespace":"false","translatedname":"中文（简体）"})
        ov=ET.SubElement(rr,"Override")
        for k in sorted(en):
            el=ET.SubElement(ov,k);el.text=carried[k]
        ET.indent(rr,space="  ");ET.ElementTree(rr).write(out/"Texts"/"SimplifiedChinese.xml",encoding="utf-8",xml_declaration=True)
        fl=f'''<?xml version="1.0" encoding="utf-8"?>\n<contentpackage name="{PACKAGE_NAME}" modversion="1.0.0" corepackage="False" gameversion="{TARGET_GAMEVERSION}">\n  <Dependency identifier="kubekai" names="Advanced AI - Smarter Bots (AI Mining Order)" ids="{ROOT_ID}" SteamAppIds="" isoptional="False" order="Below" />\n  <Text file="%ModDir%/Texts/SimplifiedChinese.xml" />\n</contentpackage>\n'''
        (out/"filelist.xml").write_text(fl,encoding="utf-8")
        (out/"VALIDATION.json").write_text(json.dumps({**rec,"contains_code":False},ensure_ascii=False,indent=2),encoding="utf-8")
        (out/"README.md").write_text("# "+PACKAGE_NAME+"\n\nPure-text Simplified Chinese package rebound from the accepted 3.5.2 translation set after exact 3.5.4 key/placeholder validation. Contains no gameplay code.\n",encoding="utf-8")
    report.parent.mkdir(parents=True,exist_ok=True)
    report.write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(rec,ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__": raise SystemExit(main())
