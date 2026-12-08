#!/usr/bin/env python3
import argparse,json,pathlib,re,xml.etree.ElementTree as ET

ap=argparse.ArgumentParser()
ap.add_argument("mod_root",type=pathlib.Path)
ap.add_argument("--report",type=pathlib.Path,required=True)
a=ap.parse_args()
root=a.mod_root
fl=ET.parse(root/"filelist.xml").getroot()

def lname(tag):
    return str(tag).split("}")[-1]

def resolve(v):
    v=re.sub(r"^%ModDir%[\\/]?","",v,flags=re.I).replace("\\","/")
    return root/pathlib.PurePosixPath(v)

species={}
xmls=[]
for e in fl.iter():
    fp=e.attrib.get("file")
    if not fp or not fp.lower().endswith(".xml"): continue
    p=resolve(fp)
    if p.exists(): xmls.append((lname(e.tag),p))
    if lname(e.tag).lower()=="character" and p.exists():
        try: cr=ET.parse(p).getroot()
        except Exception: continue
        attrs={str(k).lower():str(v) for k,v in cr.attrib.items()}
        sp=attrs.get("speciesname","").strip()
        if sp:
            species[sp]={
                "file":p.relative_to(root).as_posix(),
                "root_tag":lname(cr.tag),
                "identifier":attrs.get("identifier",""),
                "name":attrs.get("name","")
            }

needle_map={sp:re.compile(re.escape(sp),re.I) for sp in species}
raw_refs={sp:[] for sp in species}
event_nodes=[]
tag_counts={}
for filelist_tag,p in xmls:
    if filelist_tag.lower()=="character": continue
    raw=p.read_text(encoding="utf-8",errors="replace")
    rel=p.relative_to(root).as_posix()
    for sp,rx in needle_map.items():
        matches=list(rx.finditer(raw))
        if matches:
            raw_refs[sp].append({"file":rel,"matches":len(matches)})
    try: xr=ET.fromstring(raw)
    except Exception: continue
    for node in xr.iter():
        tag=lname(node.tag)
        tag_counts[tag]=tag_counts.get(tag,0)+1
        attrs={str(k):str(v) for k,v in node.attrib.items()}
        joined=" ".join([tag]+list(attrs.keys())+list(attrs.values())+[node.text or ""])
        species_hits=sorted(sp for sp,rx in needle_map.items() if rx.search(joined))
        interesting=bool(species_hits) or any(
            key in joined.lower() for key in
            ["character","spawn","eventset","monster","species","creature","mission","biome","difficulty"]
        )
        if interesting:
            event_nodes.append({
                "file":rel,
                "tag":tag,
                "attrs":attrs,
                "species_hits":species_hits,
                "text":(node.text or "").strip()[:300]
            })


# Resolve exact authored MonsterEvent routes through their parent EventSet chain.
# This is the decisive static evidence for interpreting natural-generation misses:
# EventSet eligibility is inherited through nested sets and cannot be inferred from
# MonsterEvent rows in isolation.
monster_event_routes=[]
EVENT_KEYS={
    "identifier","commonness","additive","selectalways","leveltype","biome",
    "biomeidentifier","locationtype","minmapposition","maxmapposition",
    "mindistancetraveled","minmissiontime","minintensity","maxintensity",
    "allowatstart","ignorecooldown","ignoreintensity","onceperlevel",
    "chooserandom","eventcount","setcount","campaign","disableinhuntinggrounds"
}
def compact_attrs(node):
    return {str(k).lower():str(v) for k,v in node.attrib.items()
            if str(k).lower() in EVENT_KEYS}

def walk_event_tree(node, rel, chain):
    tag=lname(node.tag)
    next_chain=chain
    if tag.lower()=="eventset":
        next_chain=chain+[{"tag":tag,"attrs":compact_attrs(node)}]
    if tag.lower()=="monsterevent":
        attrs={str(k).lower():str(v) for k,v in node.attrib.items()}
        rawval=attrs.get("speciesname","") or attrs.get("characterfile","")
        species_hit=next((sp for sp in species if sp.lower()==rawval.lower()),None)
        if species_hit:
            monster_event_routes.append({
                "file":rel,
                "species":species_hit,
                "monster_attrs":attrs,
                "eventset_chain":next_chain,
            })
    for child in list(node):
        walk_event_tree(child,rel,next_chain)

for filelist_tag,p in xmls:
    if filelist_tag.lower()=="character": continue
    try:
        xr=ET.parse(p).getroot()
    except Exception:
        continue
    walk_event_tree(xr,p.relative_to(root).as_posix(),[])

report={
    "schema":"qyz.world.astrobiology.event-structure.v1",
    "workshop_id":"3745737955",
    "species":species,
    "raw_species_references":raw_refs,
    "species_with_raw_event_reference":sorted(sp for sp,rows in raw_refs.items() if rows),
    "tag_counts":dict(sorted(tag_counts.items())),
    "interesting_event_nodes":event_nodes,
    "monster_event_routes":monster_event_routes,
}
a.report.parent.mkdir(parents=True,exist_ok=True)
a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({
    "species":list(species),
    "species_with_raw_event_reference":report["species_with_raw_event_reference"],
    "event_node_count":len(event_nodes),
    "interesting_event_nodes":event_nodes[:120],
    "monster_event_routes":monster_event_routes[:120],
},ensure_ascii=True,indent=2))
if not species:
    raise SystemExit("no species")
if not event_nodes:
    raise SystemExit("no event structure found")
