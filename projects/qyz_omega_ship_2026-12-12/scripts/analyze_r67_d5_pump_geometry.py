#!/usr/bin/env python3
from __future__ import annotations
import gzip,json,math,pathlib,re,sys
import xml.etree.ElementTree as ET

if len(sys.argv)<2:
    raise SystemExit("usage: analyze_r67_d5_pump_geometry.py <r67.sub> [out.json]")
p=pathlib.Path(sys.argv[1])
outp=pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else pathlib.Path("R67_D5_PUMP_GEOMETRY.json")
raw=p.read_bytes()
root=ET.fromstring(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw)

def r4(s): return list(map(float,s.split(",")))
def center(rect):
    x,y,w,h=r4(rect)
    return (x+w/2.0,y-h/2.0)
def contains(rect,pt,eps=0.01):
    x,y,w,h=r4(rect);px,py=pt
    return x-eps<=px<=x+w+eps and y-h-eps<=py<=y+eps

hulls=[h for h in root.iter() if h.tag.lower()=="hull" and h.attrib.get("rect")]
d5=[h for h in hulls if re.match(r"^QYZ D5 Ballast / Service Z[1-5]$",h.attrib.get("RoomName",""))]
assert len(d5)==5,[(h.attrib.get("ID"),h.attrib.get("RoomName")) for h in d5]

paths=[w for w in root.iter("WayPoint") if w.attrib.get("spawn")=="Path" and w.attrib.get("x") and w.attrib.get("y")]
rows=[]
for it in root.iter("Item"):
    if it.attrib.get("identifier")!="descendantpump" or not it.attrib.get("rect"): continue
    pt=center(it.attrib["rect"])
    hs=[h for h in d5 if contains(h.attrib["rect"],pt)]
    if not hs: continue
    assert len(hs)==1,(it.attrib.get("ID"),pt,[(h.attrib.get("ID"),h.attrib.get("RoomName")) for h in hs])
    h=hs[0]
    candidates=[]
    for w in paths:
        wp=(float(w.attrib["x"]),float(w.attrib["y"]))
        if contains(h.attrib["rect"],wp,eps=1.0):
            d=math.hypot(wp[0]-pt[0],wp[1]-pt[1])
            candidates.append((d,w.attrib.get("ID"),wp))
    candidates.sort()
    assert candidates,(it.attrib.get("ID"),h.attrib.get("RoomName"))
    d,wid,wp=candidates[0]
    rows.append({
        "pump_id":int(it.attrib["ID"]),
        "room":h.attrib.get("RoomName"),
        "pump_center":[pt[0],pt[1]],
        "nearest_path_id":int(wid),
        "nearest_path":[wp[0],wp[1]],
        "nearest_path_distance":round(d,3),
        "within_observed_repair_reach_186":d<=186.1445,
        "within_conservative_160":d<=160.0,
        "five_nearest":[
            {"distance":round(x[0],3),"waypoint_id":int(x[1]),"point":[x[2][0],x[2][1]]}
            for x in candidates[:5]
        ],
    })

rows.sort(key=lambda x:x["pump_id"])
assert len(rows)==8,[(x.attrib.get("ID"),x.attrib.get("identifier")) for x in root.iter("Item") if x.attrib.get("identifier")=="descendantpump"]
maxd=max(r["nearest_path_distance"] for r in rows)
report={
    "candidate":"R67-D5-MAINT-TOPOLOGY",
    "pump_count":len(rows),
    "max_nearest_same_hull_path_distance":maxd,
    "all_within_observed_repair_reach_186":all(r["within_observed_repair_reach_186"] for r in rows),
    "all_within_conservative_160":all(r["within_conservative_160"] for r in rows),
    "pumps":rows,
}
outp.parent.mkdir(parents=True,exist_ok=True)
outp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
