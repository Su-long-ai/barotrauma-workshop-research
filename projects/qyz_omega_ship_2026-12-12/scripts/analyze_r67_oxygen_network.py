#!/usr/bin/env python3
from __future__ import annotations
import gzip,json,pathlib,sys,xml.etree.ElementTree as ET
from collections import defaultdict,Counter

if len(sys.argv)<2:
    raise SystemExit("usage: analyze_r67_oxygen_network.py <r67.sub> [out.json]")
p=pathlib.Path(sys.argv[1])
outp=pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else pathlib.Path("R67_OXYGEN_NETWORK.json")
raw=p.read_bytes()
root=ET.fromstring(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw)

items=[e for e in list(root) if e.tag=="Item" and e.attrib.get("ID")]
byid={e.attrib["ID"]:e for e in items}
assert len(byid)==len(items)

gens={i:e for i,e in byid.items() if e.find("OxygenGenerator") is not None}
vents={i:e for i,e in byid.items() if e.find("Vent") is not None}
assert len(gens)==4,len(gens)
assert len(vents)==70,len(vents)

def linked(e):
    return [x.strip() for x in e.attrib.get("linked","").split(",") if x.strip()]

def port_links(e,name):
    cp=e.find("ConnectionPanel")
    if cp is None:return []
    p=next((x for x in list(cp) if x.attrib.get("name")==name),None)
    if p is None:return []
    return [lk.attrib.get("w") for lk in p.findall("link") if lk.attrib.get("w")]

covered=defaultdict(list)
gen_rows=[]
for gid,g in sorted(gens.items(),key=lambda kv:int(kv[0])):
    ids=linked(g)
    ventids=[x for x in ids if x in vents]
    other=[x for x in ids if x not in vents]
    for v in ventids:covered[v].append(gid)
    gen_rows.append({
      "generator_id":int(gid),
      "identifier":g.attrib.get("identifier"),
      "linked_count":len(ids),
      "linked_vents":list(map(int,ventids)),
      "linked_nonvents":other,
      "power_in_wires":port_links(g,"power_in"),
    })

orphans=[]
covered_rows=[]
for vid,v in sorted(vents.items(),key=lambda kv:int(kv[0])):
    row={
      "vent_id":int(vid),
      "identifier":v.attrib.get("identifier"),
      "name":v.attrib.get("name"),
      "tags":v.attrib.get("Tags",v.attrib.get("tags","")),
      "generators":list(map(int,covered.get(vid,[]))),
    }
    if vid in covered: covered_rows.append(row)
    else:orphans.append(row)

auto_link_identifiers={"descendantdivingsuitlocker","descendantoxygentankshelf"}
manual_orphans=[r for r in orphans if r["identifier"] not in auto_link_identifiers]
linked_nonvent_rows=[r for r in gen_rows if r["linked_nonvents"]]
semantic_pass=(
    not manual_orphans
    and not linked_nonvent_rows
    and all(bool(r["power_in_wires"]) for r in gen_rows)
)

report={
  "candidate":"R67-D5-MAINT-TOPOLOGY",
  "semantic_pass":semantic_pass,
  "oxygen_generators":len(gens),
  "vent_components":len(vents),
  "directly_linked_vents":len(covered),
  "orphan_vent_components":len(orphans),
  "orphan_identifier_counts":dict(Counter(r["identifier"] for r in orphans)),
  "allowed_auto_link_identifiers":sorted(auto_link_identifiers),
  "manual_vent_orphans":manual_orphans,
  "generators":gen_rows,
  "orphans":orphans,
  "multiply_linked_vents":[
      {"vent_id":int(v),"generators":list(map(int,gs))}
      for v,gs in covered.items() if len(gs)>1
  ],
  "all_generators_power_wired":all(bool(r["power_in_wires"]) for r in gen_rows),
}
outp.parent.mkdir(parents=True,exist_ok=True)
outp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
raise SystemExit(0 if semantic_pass else 2)
