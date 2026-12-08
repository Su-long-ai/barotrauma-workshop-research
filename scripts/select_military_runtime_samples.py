#!/usr/bin/env python3
import argparse,json,pathlib,re,xml.etree.ElementTree as ET

RULES={
 "2764968387":["weapon","rifle","pistol","gun","cannon","ammo","shell","magazine","grenade","armor","suit"],
 "2976013863":["weapon","rifle","pistol","gun","cannon","ammo","shell","magazine","grenade","fuel","fire"],
 "3516482057":["tide","weapon","rifle","pistol","gun","cannon","turret","ammo","shell","magazine","armor","suit"],
 "3341377109":["safs","weapon","suit","armor","tool","gun","ammo"],
 "2964069479":["armor","armour","helmet","plate","vest","suit"],
 "2895083880":["gun","turret","cannon","ammo","shell","magazine","coil","rail","depth","charge"],
 "3732248096":["ammo","storage","rack","locker","container","crate","box"],
 "3159849099":["weapon","rifle","pistol","gun","ammo","shell","magazine","grenade","armor","suit","tool"],
 "3847821021":["weapon","rifle","pistol","gun","ammo","shell","magazine","grenade","armor","suit","tool"],
 "2995424153":["armor","weapon","rifle","pistol","gun","ammo","magazine","suit","helmet"],
 "3000949045":["gun","turret","cannon","ammo","shell","magazine","coil","rail","laser"],
 "3008781099":["tool","utility","container","storage","device","equipment","battery","component"],
 "3012187347":["turret","gun","cannon","ammo","ship","submarine","engine","reactor","container"]
}
NAMES={
 "2764968387":"Enhanced Armaments",
 "2976013863":"Enhanced Armaments Fuel for the Fire Expansion",
 "3516482057":"Tidebreaker Arsenals",
 "3341377109":"S.A.F.S",
 "2964069479":"先进装甲AdvancedArmor",
 "2895083880":"Ssparky's Gunnery",
 "3732248096":"Ammo Storage",
 "3159849099":"Deep-Diving-Armory",
 "3847821021":"Deep-Diving-Armory Supporter Pack",
 "2995424153":"EK Armory Remastered",
 "3000949045":"EK Gunnery Remastered",
 "3008781099":"EK Utilities Remastered",
 "3012187347":"EK Dockyard Remastered"
}
BAD=("placeholder","dummy","test","deprecated","legacy","template","example")

def scan(root):
    out=[]
    for p in pathlib.Path(root).rglob("*.xml"):
        try: tree=ET.parse(p)
        except Exception: continue
        for e in tree.iter():
            if e.tag.split("}")[-1].lower()!="item": continue
            ident=(e.attrib.get("identifier") or "").strip()
            if not ident: continue
            low=ident.lower()
            if any(x in low for x in BAD): continue
            hay=" ".join([ident,e.attrib.get("name",""),e.attrib.get("tags",""),p.name]).lower()
            out.append({
              "identifier":ident,
              "name":e.attrib.get("name",""),
              "tags":e.attrib.get("tags",""),
              "source":str(p),
              "hay":hay
            })
    uniq={}
    for x in out: uniq.setdefault(x["identifier"].lower(),x)
    return list(uniq.values())

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("roots_json")
    ap.add_argument("out")
    args=ap.parse_args()
    roots=json.loads(pathlib.Path(args.roots_json).read_text(encoding="utf-8"))
    result={"packages":[]}
    for wid in roots:
        if wid not in RULES:
            raise SystemExit(f"no sampling rule for {wid}")
        root=pathlib.Path(roots[wid])
        items=scan(root)
        keys=RULES[wid]
        for x in items:
            x["score"]=sum(10-i for i,k in enumerate(keys) if k in x["hay"])
            x["source"]=str(pathlib.Path(x["source"]).relative_to(root))
            x.pop("hay",None)
        items.sort(key=lambda x:(-x["score"],x["identifier"].lower()))
        scored=[x for x in items if x["score"]>0]
        chosen=(scored[:5] if len(scored)>=3 else items[:5])
        if len(chosen)<1: raise SystemExit(f"{wid} produced no Item prefab candidates")
        result["packages"].append({
          "workshop_id":wid,"name":NAMES[wid],"item_prefab_count":len(items),"samples":chosen
        })
    pathlib.Path(args.out).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=True,indent=2))

if __name__=="__main__":main()
