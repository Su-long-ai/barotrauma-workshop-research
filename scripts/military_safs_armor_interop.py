#!/usr/bin/env python3
import argparse, collections, json, pathlib, re, xml.etree.ElementTree as ET

ap=argparse.ArgumentParser()
ap.add_argument("--safs",required=True,type=pathlib.Path)
ap.add_argument("--armor",required=True,type=pathlib.Path)
ap.add_argument("--out",required=True,type=pathlib.Path)
a=ap.parse_args()

def tag(n): return n.tag.split("}")[-1] if isinstance(n.tag,str) else str(n.tag)
def toks(s):
    if not s:return []
    return [x.strip() for x in re.split(r"[,;]",s) if x.strip()]

def parse_items(root):
    items={}
    errors=[]
    for p in root.rglob("*.xml"):
        try: tr=ET.parse(p)
        except Exception as e:
            errors.append({"path":p.relative_to(root).as_posix(),"error":str(e)}); continue
        for n in tr.iter():
            if tag(n).lower()!="item": continue
            ident=n.attrib.get("identifier") or n.attrib.get("Identifier")
            if not ident or not list(n): continue
            rows=[]
            for d in n.iter():
                tl=tag(d).lower()
                if tl in {"itemcontainer","containable","wearable","repairable","upgrade","holdable"}:
                    rows.append({"tag":tag(d),"attrs":dict(d.attrib)})
            items[ident]={
                "path":p.relative_to(root).as_posix(),
                "tags":toks(n.attrib.get("tags","")),
                "category":n.attrib.get("category",""),
                "baseprice":n.attrib.get("baseprice"),
                "components":rows,
            }
    return items,errors

safs,se=parse_items(a.safs)
armor,ae=parse_items(a.armor)
armor_ids=set(armor)
armor_tags=collections.defaultdict(set)
for ident,r in armor.items():
    for t in r["tags"]: armor_tags[t].add(ident)

suit_ids=[i for i in safs if i.lower().startswith("safs") and any(c["tag"].lower()=="wearable" for c in safs[i]["components"])]
suit_details=[]
for ident in suit_ids:
    r=safs[ident]
    accepted=set(); rules=[]
    wearable=[]
    repair=[]
    for c in r["components"]:
        tl=c["tag"].lower()
        if tl=="wearable": wearable.append(c["attrs"])
        if tl=="repairable": repair.append(c["attrs"])
        if tl in {"itemcontainer","containable"}:
            vals=[]
            for k,v in c["attrs"].items():
                if k.lower() in {"items","item","identifiers","identifier","itemidentifier","tags","itemtags","containableitems","containabletags"}:
                    vals += toks(v)
            resolved=set()
            for v in vals:
                if v in armor_ids: resolved.add(v)
                resolved |= armor_tags.get(v,set())
            if vals:
                rules.append({"tag":c["tag"],"tokens":vals,"advancedarmor_resolved":sorted(resolved)})
                accepted |= resolved
    suit_details.append({
        "identifier":ident,"path":r["path"],"baseprice":r["baseprice"],
        "wearable":wearable,"repairable":repair,
        "container_rules":rules,"accepted_advancedarmor_items":sorted(accepted)
    })

# Any textual knowledge of SAFS/deepdiving/exosuit in AdvancedArmor payload.
needles=[b"safs",b"deepdiving",b"exosuit",b"advancedarmorplate"]
binary_hits=[]
for p in a.armor.rglob("*.dll"):
    data=p.read_bytes()
    low=data.lower()
    hits=[]
    for n in needles:
        ascii_hit=n in low
        utf16=b"".join(bytes((b,0)) for b in n) in low
        if ascii_hit or utf16: hits.append(n.decode())
    if hits:
        binary_hits.append({"path":p.relative_to(a.armor).as_posix(),"needles":hits})

xml_hits=[]
for p in a.armor.rglob("*.xml"):
    try: txt=p.read_text(encoding="utf-8",errors="ignore").lower()
    except Exception: continue
    hs=[n.decode() for n in needles if n.decode() in txt]
    if hs: xml_hits.append({"path":p.relative_to(a.armor).as_posix(),"needles":hs})

result={
 "safs_item_count":len(safs),"armor_item_count":len(armor),
 "safs_parse_errors":se,"armor_parse_errors":ae,
 "safs_wearable_suit_ids":suit_ids,
 "safs_suit_details":suit_details,
 "safs_suits_accepting_advancedarmor_items":[x["identifier"] for x in suit_details if x["accepted_advancedarmor_items"]],
 "advancedarmor_xml_keyword_hits":xml_hits,
 "advancedarmor_dll_keyword_hits":binary_hits,
 "interpretation":{
   "explicit_container_interop":any(x["accepted_advancedarmor_items"] for x in suit_details),
   "advancedarmor_mentions_safs":any("safs" in x["needles"] for x in xml_hits+binary_hits),
   "advancedarmor_mentions_exosuit":any("exosuit" in x["needles"] for x in xml_hits+binary_hits)
 }
}
a.out.parent.mkdir(parents=True,exist_ok=True)
a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result["interpretation"],ensure_ascii=False,indent=2))
