#!/usr/bin/env python3
from __future__ import annotations
import gzip,json,math,pathlib,sys,xml.etree.ElementTree as ET

if len(sys.argv)<2:
    raise SystemExit("usage: inspect_r67_repairable_outliers.py <r67.sub> [out.json]")
p=pathlib.Path(sys.argv[1])
outp=pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else pathlib.Path("R67_REPAIRABLE_OUTLIERS.json")
raw=p.read_bytes()
root=ET.fromstring(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw)

TARGETS={"2298","2322","1514","1515","1466","1468","310","400"}

def r4(s): return tuple(map(float,s.split(",")))
def center(e):
    x,y,w,h=r4(e.attrib["rect"]);return (x+w/2,y-h/2)
def bounds(e):
    x,y,w,h=r4(e.attrib["rect"]);return (x,y-h,x+w,y)
def contains(e,pt,eps=0.01):
    x1,y1,x2,y2=bounds(e);x,y=pt
    return x1-eps<=x<=x2+eps and y1-eps<=y<=y2+eps
def dist(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])

items={e.attrib["ID"]:e for e in list(root) if e.tag=="Item" and e.attrib.get("ID")}
hulls={e.attrib["ID"]:e for e in list(root) if e.tag=="Hull" and e.attrib.get("ID")}
gaps={e.attrib["ID"]:e for e in list(root) if e.tag=="Gap" and e.attrib.get("ID")}
wps={e.attrib["ID"]:e for e in list(root) if e.tag=="WayPoint" and e.attrib.get("ID")}
structures={e.attrib["ID"]:e for e in list(root) if e.tag=="Structure" and e.attrib.get("ID")}

def room(h):return h.attrib.get("RoomName","") if h is not None else ""
def find_hulls(pt):
    xs=[h for h in hulls.values() if contains(h,pt)]
    xs.sort(key=lambda h:abs(r4(h.attrib["rect"])[2]*r4(h.attrib["rect"])[3]))
    return xs
def wp_point(w):return (float(w.attrib["x"]),float(w.attrib["y"]))
def path_wps():
    return [w for w in wps.values() if w.attrib.get("spawn")=="Path" and "x" in w.attrib and "y" in w.attrib]
paths=path_wps()

def wire_endpoints(wid):
    out=[]
    for iid,it in items.items():
        cp=it.find("ConnectionPanel")
        if cp is None:continue
        for port in list(cp):
            for lk in port.findall("link"):
                if lk.attrib.get("w")==wid:
                    out.append({"item_id":int(iid),"identifier":it.attrib.get("identifier"),
                                "port":port.attrib.get("name"),"i":lk.attrib.get("i")})
    return out

def item_wires(it):
    cp=it.find("ConnectionPanel")
    out=[]
    if cp is None:return out
    for port in list(cp):
        for lk in port.findall("link"):
            wid=lk.attrib.get("w")
            if wid:
                out.append({"port":port.attrib.get("name"),"wire_id":int(wid) if wid.isdigit() else wid,
                            "wire_endpoints":wire_endpoints(wid)})
    return out

def linked_ids(e):
    return [x.strip() for x in e.attrib.get("linked","").split(",") if x.strip()]

rows=[]
for tid in sorted(TARGETS,key=int):
    it=items[tid]
    pt=center(it)
    hs=find_hulls(pt)
    h=hs[0] if hs else None
    near=[]
    for w in paths:
        wp=wp_point(w)
        whs=find_hulls(wp)
        wh=whs[0] if whs else None
        near.append({
          "id":int(w.attrib["ID"]),"point":[wp[0],wp[1]],"distance":round(dist(pt,wp),3),
          "room":room(wh),"hull_id":int(wh.attrib["ID"]) if wh is not None else None,
          "links":[int(x) for k,x in w.attrib.items() if k.startswith("linkedto") and x.isdigit()]
        })
    near.sort(key=lambda x:x["distance"])

    nearby_gaps=[]
    for gid,g in gaps.items():
        if not g.attrib.get("rect"):continue
        gp=center(g)
        d=dist(pt,gp)
        if d<=450:
            nearby_gaps.append({
              "id":int(gid),"distance":round(d,3),"center":[gp[0],gp[1]],
              "rect":g.attrib["rect"],"horizontal":g.attrib.get("horizontal"),
              "linked":linked_ids(g)
            })
    nearby_gaps.sort(key=lambda x:x["distance"])

    linked=[]
    for lid in linked_ids(it):
        e=items.get(lid) or gaps.get(lid) or structures.get(lid) or hulls.get(lid) or wps.get(lid)
        linked.append({"id":int(lid) if lid.isdigit() else lid,
                       "tag":e.tag if e is not None else None,
                       "identifier":e.attrib.get("identifier") if e is not None else None,
                       "room":e.attrib.get("RoomName") if e is not None else None,
                       "rect":e.attrib.get("rect") if e is not None else None})

    rows.append({
      "id":int(tid),"identifier":it.attrib.get("identifier"),"rect":it.attrib.get("rect"),
      "center":[pt[0],pt[1]],"containing_hulls":[
        {"id":int(x.attrib["ID"]),"room":room(x),"rect":x.attrib.get("rect"),
         "IsWetRoom":x.attrib.get("IsWetRoom"),"AvoidStaying":x.attrib.get("AvoidStaying")}
        for x in hs
      ],
      "item_attrib":dict(it.attrib),
      "component_tags":[c.tag for c in list(it)],
      "repairable_attrib":[dict(x.attrib) for x in it.findall("Repairable")],
      "linked_entities":linked,
      "wires":item_wires(it),
      "nearest_paths":near[:12],
      "nearby_gaps":nearby_gaps[:12],
    })

# Special analysis for shoulder pump hulls: determine whether any Path waypoint is within
# normal interaction-scale distance across a hull boundary.
shoulder=[]
for row in rows:
    if row["id"] not in (2298,2322):continue
    same=[x for x in row["nearest_paths"] if row["containing_hulls"] and x["hull_id"]==row["containing_hulls"][0]["id"]]
    shoulder.append({
      "id":row["id"],"room":row["containing_hulls"][0]["room"] if row["containing_hulls"] else None,
      "same_hull_paths":same,
      "nearest_any_paths":row["nearest_paths"][:8],
      "nearest_gap":row["nearby_gaps"][0] if row["nearby_gaps"] else None,
    })

report={"candidate":"R67-D5-MAINT-TOPOLOGY","targets":rows,"shoulder_summary":shoulder}
outp.parent.mkdir(parents=True,exist_ok=True)
outp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
