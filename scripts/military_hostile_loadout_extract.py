#!/usr/bin/env python3
import argparse, collections, json, pathlib, xml.etree.ElementTree as ET

ap=argparse.ArgumentParser()
ap.add_argument("--root",required=True,type=pathlib.Path)
ap.add_argument("--out",required=True,type=pathlib.Path)
a=ap.parse_args()

interesting_paths=("npcprefabs","characters","missions","events")
rows=[]
parse_errors=[]

def walk(node, path, ancestors):
    tag=node.tag.split("}")[-1] if isinstance(node.tag,str) else str(node.tag)
    attrs=dict(node.attrib)
    ident=attrs.get("identifier") or attrs.get("Identifier")
    if tag.lower() in {"item","spawnitem"} and ident:
        chain=[]
        for atag,aattrs in ancestors[-8:]:
            keep={}
            for k in ("identifier","Identifier","name","job","commonness","tags","faction","type"):
                if k in aattrs: keep[k]=aattrs[k]
            chain.append({"tag":atag,"attrs":keep})
        npc_set=None
        npc_id=None
        for atag,aattrs in ancestors:
            aid=aattrs.get("identifier") or aattrs.get("Identifier")
            if not aid: continue
            low=atag.lower()
            if low=="npcset":
                npc_set=aid
            elif low in {"npc","human","humanprefab","characterprefab"}:
                npc_id=aid
        rows.append({
            "path":path,
            "tag":tag,
            "identifier":ident,
            "attributes":attrs,
            "npc_set_identifier":npc_set,
            "npc_identifier":npc_id,
            "ancestor_chain":chain,
        })
    for child in list(node):
        ctag=child.tag.split("}")[-1] if isinstance(child.tag,str) else str(child.tag)
        walk(child,path,ancestors+[(tag,attrs)])

for p in a.root.rglob("*.xml"):
    rel=p.relative_to(a.root).as_posix()
    if not any(x in rel.lower() for x in interesting_paths):
        continue
    try:
        root=ET.parse(p).getroot()
        walk(root,rel,[])
    except Exception as e:
        parse_errors.append({"path":rel,"error":str(e)})

counts=collections.Counter(x["identifier"] for x in rows)
path_counts=collections.Counter(x["path"] for x in rows)
weaponish_tokens=("gun","rifle","smg","revolver","shotgun","cannon","grenade","spear","axe","knife","harpoon","pistol","ammo","magazine","round","shell")
weaponish={k:v for k,v in counts.items() if any(t in k.lower() for t in weaponish_tokens)}

# Capture likely independently overrideable loadout containers without reproducing source XML.
contexts=collections.Counter()
context_samples={}
for x in rows:
    chosen=None
    preferred={"npc","human","character","npcset","characterprefab","humanprefab"}
    for anc in reversed(x["ancestor_chain"]):
        attrs=anc["attrs"]
        ident=attrs.get("identifier") or attrs.get("Identifier")
        if ident and anc["tag"].lower() in preferred:
            chosen=(anc["tag"],ident)
            break
    if chosen is None:
        for anc in reversed(x["ancestor_chain"]):
            attrs=anc["attrs"]
            ident=attrs.get("identifier") or attrs.get("Identifier")
            if ident and anc["tag"].lower() not in {"item","spawnitem","itemset","inventory"}:
                chosen=(anc["tag"],ident)
                break
    if chosen:
        key=f"{chosen[0]}::{chosen[1]}"
        contexts[key]+=1
        context_samples.setdefault(key,[])
        if len(context_samples[key])<30:
            context_samples[key].append({"item":x["identifier"],"path":x["path"],"npc_set_identifier":x.get("npc_set_identifier"),"npc_identifier":x.get("npc_identifier"),"attributes":x["attributes"]})

context_summaries=[]
for key,n in contexts.most_common():
    sample=context_samples.get(key,[])
    all_items=[x for x in rows if any(
        ((anc["tag"]+"::"+str(anc["attrs"].get("identifier") or anc["attrs"].get("Identifier") or ""))==key)
        for anc in x["ancestor_chain"]
    )]
    counts_by_id=collections.Counter(x["identifier"] for x in all_items)
    weaponish_context={k:v for k,v in counts_by_id.items() if any(t in k.lower() for t in weaponish_tokens)}
    armorish_context={k:v for k,v in counts_by_id.items() if any(t in k.lower() for t in ("armor","helmet","suit","vest"))}
    context_summaries.append({
        "context":key,
        "item_rows":n,
        "weaponish":sorted(weaponish_context.items(),key=lambda kv:(-kv[1],kv[0])),
        "armorish":sorted(armorish_context.items(),key=lambda kv:(-kv[1],kv[0])),
        "sample":sample,
    })

npc_contexts=collections.defaultdict(lambda: collections.Counter())
for x in rows:
    if x.get("npc_set_identifier") and x.get("npc_identifier"):
        npc_contexts[(x["npc_set_identifier"],x["npc_identifier"])][x["identifier"]]+=1
npc_context_summary=[
    {
        "npc_set_identifier":set_id,
        "npc_identifier":npc_id,
        "items":counts.most_common(),
    }
    for (set_id,npc_id),counts in sorted(npc_contexts.items())
]

result={
    "package_root":str(a.root),
    "xml_parse_errors":parse_errors,
    "item_reference_rows":len(rows),
    "unique_item_identifiers":len(counts),
    "top_items":counts.most_common(200),
    "weaponish_items":sorted(weaponish.items(),key=lambda kv:(-kv[1],kv[0])),
    "path_counts":path_counts.most_common(),
    "identified_loadout_contexts":context_summaries,
    "npc_set_loadouts":npc_context_summary,
}
a.out.parent.mkdir(parents=True,exist_ok=True)
a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({
    "rows":result["item_reference_rows"],
    "unique":result["unique_item_identifiers"],
    "weaponish":len(result["weaponish_items"]),
    "identified_contexts":len(result["identified_loadout_contexts"]),
    "parse_errors":len(parse_errors),
},ensure_ascii=False,indent=2))
