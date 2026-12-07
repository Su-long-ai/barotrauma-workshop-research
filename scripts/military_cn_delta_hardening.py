#!/usr/bin/env python3
import argparse, collections, json, pathlib, re, xml.etree.ElementTree as ET

ap=argparse.ArgumentParser()
ap.add_argument("--label",required=True)
ap.add_argument("--workshop-root",required=True,type=pathlib.Path)
ap.add_argument("--delta-root",required=True,type=pathlib.Path)
ap.add_argument("--expected-mod-version",required=True)
ap.add_argument("--expected-game-version",required=True)
ap.add_argument("--out",required=True,type=pathlib.Path)
a=ap.parse_args()

def find_filelist(root):
    direct=root/"filelist.xml"
    if direct.exists(): return direct
    xs=list(root.rglob("filelist.xml"))
    if len(xs)!=1: raise SystemExit(f"filelist count={len(xs)} under {root}")
    return xs[0]

src_fl=find_filelist(a.workshop_root)
src_root=ET.parse(src_fl).getroot()
modv=src_root.attrib.get("modversion","")
gamev=src_root.attrib.get("gameversion","")

delta_fl=find_filelist(a.delta_root)
delta_meta=ET.parse(delta_fl).getroot()
text_files=list(a.delta_root.rglob("*.xml"))
text_files=[p for p in text_files if p.name.lower()!="filelist.xml"]

keys=[]
empty=[]
color_balance=[]
parse_errors=[]
for p in text_files:
    try: root=ET.parse(p).getroot()
    except Exception as e:
        parse_errors.append({"path":p.relative_to(a.delta_root).as_posix(),"error":str(e)})
        continue
    for n in root.iter():
        if n is root or n.tag.split("}")[-1].lower()=="override": continue
        if list(n): continue
        k=n.tag.split("}")[-1]
        text=n.text or ""
        keys.append(k)
        if not text.strip(): empty.append(k)
        color_tokens=re.findall(r"‖color:([^‖]+)‖",text,flags=re.I)
        opens=sum(1 for x in color_tokens if x.strip().lower()!="end")
        closes=sum(1 for x in color_tokens if x.strip().lower()=="end") + len(re.findall(r"‖end‖",text,flags=re.I))
        if opens!=closes:
            color_balance.append({"key":k,"color_open_tokens":opens,"color_close_tokens":closes,"text":text})

dups=sorted(k for k,n in collections.Counter(keys).items() if n>1)
version_ok=(modv==a.expected_mod_version and gamev==a.expected_game_version)
result={
    "label":a.label,
    "source_filelist":str(src_fl),
    "current_mod_version":modv,
    "expected_mod_version":a.expected_mod_version,
    "current_game_version":gamev,
    "expected_game_version":a.expected_game_version,
    "version_ok":version_ok,
    "delta_name":delta_meta.attrib.get("name"),
    "delta_game_version":delta_meta.attrib.get("gameversion"),
    "text_key_count":len(keys),
    "duplicate_keys":dups,
    "empty_keys":sorted(set(empty)),
    "color_balance_errors":color_balance,
    "xml_parse_errors":parse_errors,
}
result["pass"]=version_ok and not dups and not empty and not color_balance and not parse_errors
a.out.parent.mkdir(parents=True,exist_ok=True)
a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=False,indent=2))
if not result["pass"]: raise SystemExit(2)
