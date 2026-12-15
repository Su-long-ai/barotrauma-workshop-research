#!/usr/bin/env python3
from __future__ import annotations
import gzip,json,math,pathlib,re,sys
import xml.etree.ElementTree as ET
from collections import Counter

if len(sys.argv)<2:
    raise SystemExit("usage: analyze_r67_repairable_geometry.py <r67.sub> [out.json]")
p=pathlib.Path(sys.argv[1])
outp=pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else pathlib.Path("R67_REPAIRABLE_GEOMETRY.json")
raw=p.read_bytes()
root=ET.fromstring(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw)

def r4(s): return list(map(float,s.split(",")))
def center(rect):
    x,y,w,h=r4(rect);return (x+w/2.0,y-h/2.0)
def contains(rect,pt,eps=0.01):
    x,y,w,h=r4(rect);px,py=pt
    return x-eps<=px<=x+w+eps and y-h-eps<=py<=y+eps

hulls=[h for h in list(root) if h.tag=="Hull" and h.attrib.get("rect")]
paths=[w for w in list(root) if w.tag=="WayPoint" and w.attrib.get("spawn")=="Path" and w.attrib.get("x") and w.attrib.get("y")]

rows=[]; no_hull=[]
for it in list(root):
    if it.tag!="Item" or it.find("Repairable") is None or not it.attrib.get("rect"):continue
    if it.attrib.get("Indestructible","false").lower()=="true" or it.attrib.get("InvulnerableToDamage","false").lower()=="true":
        continue
    pt=center(it.attrib["rect"])
    hs=[h for h in hulls if contains(h.attrib["rect"],pt)]
    if not hs:
        no_hull.append({"id":int(it.attrib["ID"]),"identifier":it.attrib.get("identifier"),"center":pt})
        continue
    # overlapping hulls: prefer smallest containing hull, matching practical current-hull selection.
    hs.sort(key=lambda h:abs(r4(h.attrib["rect"])[2]*r4(h.attrib["rect"])[3]))
    h=hs[0]
    cands=[]
    for w in paths:
        wp=(float(w.attrib["x"]),float(w.attrib["y"]))
        if contains(h.attrib["rect"],wp,eps=1.0):
            cands.append((math.hypot(wp[0]-pt[0],wp[1]-pt[1]),int(w.attrib["ID"]),wp))
    cands.sort()
    d,wid,wp=cands[0] if cands else (1e9,-1,(None,None))
    rows.append({
      "id":int(it.attrib["ID"]),
      "identifier":it.attrib.get("identifier"),
      "room":h.attrib.get("RoomName",""),
      "center":[round(pt[0],3),round(pt[1],3)],
      "nearest_path_id":wid,
      "nearest_path":[wp[0],wp[1]],
      "distance":round(d,3),
      "within_186":d<=186.1445,
      "within_220":d<=220.0,
    })

rows.sort(key=lambda x:x["distance"],reverse=True)
out186=[r for r in rows if not r["within_186"]]
out220=[r for r in rows if not r["within_220"]]
report={
  "candidate":"R67-D5-MAINT-TOPOLOGY",
  "repairable_items":len(rows),
  "repairables_without_hull":len(no_hull),
  "max_nearest_same_hull_path_distance":rows[0]["distance"] if rows else 0,
  "within_186_count":sum(r["within_186"] for r in rows),
  "outside_186_count":len(out186),
  "outside_220_count":len(out220),
  "outside_186_identifier_counts":dict(Counter(r["identifier"] for r in out186)),
  "outside_186":out186,
  "no_hull":no_hull,
  "worst_40":rows[:40],
}
outp.parent.mkdir(parents=True,exist_ok=True)
outp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
