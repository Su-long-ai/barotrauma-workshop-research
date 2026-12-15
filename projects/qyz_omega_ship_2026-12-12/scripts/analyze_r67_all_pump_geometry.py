#!/usr/bin/env python3
from __future__ import annotations
import gzip,json,math,pathlib,re,sys
import xml.etree.ElementTree as ET

if len(sys.argv)<2:
    raise SystemExit("usage: analyze_r67_all_pump_geometry.py <r67.sub> [out.json]")
p=pathlib.Path(sys.argv[1])
outp=pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else pathlib.Path("R67_ALL_PUMP_GEOMETRY.json")
raw=p.read_bytes()
root=ET.fromstring(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw)

def r4(s): return list(map(float,s.split(",")))
def center(rect):
    x,y,w,h=r4(rect); return x+w/2.0,y-h/2.0
def contains(rect,pt,eps=0.01):
    x,y,w,h=r4(rect);px,py=pt
    return x-eps<=px<=x+w+eps and y-h-eps<=py<=y+eps
def links(e):
    pairs=[]
    for k,v in e.attrib.items():
        if k.startswith("linkedto"):
            try:n=int(k[8:])
            except:n=999999
            pairs.append((n,v))
    return [v for _,v in sorted(pairs)]

hulls=[h for h in root.iter() if h.tag.lower()=="hull" and h.attrib.get("rect") and re.match(r"^QYZ D[1-5] ",h.attrib.get("RoomName",""))]
paths=[w for w in root.iter("WayPoint") if w.attrib.get("spawn")=="Path" and w.attrib.get("x") and w.attrib.get("y") and w.attrib.get("ID")]
pathmap={w.attrib["ID"]:w for w in paths}
assert len(pathmap)==len(paths)

# Global Path graph is required to be one component.
adj={i:set() for i in pathmap}
for i,w in pathmap.items():
    for j in links(w):
        if j in pathmap:
            adj[i].add(j);adj[j].add(i)
seen=set();stack=[next(iter(pathmap))]
while stack:
    u=stack.pop()
    if u in seen: continue
    seen.add(u);stack.extend(adj[u]-seen)
assert len(seen)==len(pathmap),(len(seen),len(pathmap))

rows=[]
for it in root.iter("Item"):
    ident=it.attrib.get("identifier")
    if ident not in {"descendantsmallpump","descendantpump"} or not it.attrib.get("rect"): continue
    pt=center(it.attrib["rect"])
    hs=[h for h in hulls if contains(h.attrib["rect"],pt)]
    if not hs: continue
    # Prefer named deck hull if any overlap exists.
    hs.sort(key=lambda h:h.attrib.get("RoomName",""))
    h=hs[0]
    same=[]
    for w in paths:
        wp=(float(w.attrib["x"]),float(w.attrib["y"]))
        if contains(h.attrib["rect"],wp,eps=1.0):
            same.append((math.hypot(wp[0]-pt[0],wp[1]-pt[1]),w.attrib["ID"],wp))
    same.sort()
    assert same,(it.attrib.get("ID"),ident,h.attrib.get("RoomName"))
    d,wid,wp=same[0]
    rows.append({
        "pump_id":int(it.attrib["ID"]),
        "identifier":ident,
        "room":h.attrib.get("RoomName"),
        "center":[pt[0],pt[1]],
        "nearest_path_id":int(wid),
        "nearest_path":[wp[0],wp[1]],
        "distance":round(d,3),
        "within_186":d<=186.1445,
        "within_160":d<=160.0,
    })
rows.sort(key=lambda x:x["pump_id"])
small=[r for r in rows if r["identifier"]=="descendantsmallpump"]
large=[r for r in rows if r["identifier"]=="descendantpump"]
small_d1_d4=[r for r in small if re.match(r"^QYZ D[1-4] ",r["room"])]
small_d5=[r for r in small if r["room"].startswith("QYZ D5 ")]
assert len(small_d1_d4)==20,len(small_d1_d4)
assert len(small_d5)==2,len(small_d5)
assert len(large)==8,len(large)
report={
    "candidate":"R67-D5-MAINT-TOPOLOGY",
    "path_nodes":len(pathmap),
    "path_graph_connected":True,
    "pump_count":len(rows),
    "small_pumps":len(small),
    "small_pumps_d1_d4":len(small_d1_d4),
    "small_pumps_d5":len(small_d5),
    "large_pumps":len(large),
    "max_distance":max(r["distance"] for r in rows),
    "all_within_observed_repair_reach_186":all(r["within_186"] for r in rows),
    "all_within_conservative_160":all(r["within_160"] for r in rows),
    "outside_160":[r for r in rows if not r["within_160"]],
    "pumps":rows,
}
outp.parent.mkdir(parents=True,exist_ok=True)
outp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
