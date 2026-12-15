#!/usr/bin/env python3
from __future__ import annotations
import gzip,json,math,pathlib,sys,xml.etree.ElementTree as ET

if len(sys.argv)<2: raise SystemExit("usage: inspect_r67_shoulder_topology.py <r67.sub> [out]")
p=pathlib.Path(sys.argv[1]);outp=pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else pathlib.Path("SHOULDER_TOPOLOGY.json")
raw=p.read_bytes();root=ET.fromstring(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw)

def r4(s): return tuple(map(float,s.split(",")))
def bounds(e):
    x,y,w,h=r4(e.attrib["rect"]);return x,y-h,x+w,y
def center(e):
    x1,y1,x2,y2=bounds(e);return (x1+x2)/2,(y1+y2)/2
def contains(e,p,eps=.01):
    x1,y1,x2,y2=bounds(e);x,y=p
    return x1-eps<=x<=x2+eps and y1-eps<=y<=y2+eps
def point_wp(e):return float(e.attrib["x"]),float(e.attrib["y"])
def links(e):return [v for k,v in e.attrib.items() if k.startswith("linkedto") and v.isdigit()]

hulls={e.attrib["ID"]:e for e in list(root) if e.tag=="Hull" and e.attrib.get("ID")}
gaps={e.attrib["ID"]:e for e in list(root) if e.tag=="Gap" and e.attrib.get("ID")}
wps={e.attrib["ID"]:e for e in list(root) if e.tag=="WayPoint" and e.attrib.get("ID") and e.attrib.get("spawn")=="Path"}
items={e.attrib["ID"]:e for e in list(root) if e.tag=="Item" and e.attrib.get("ID")}
structures={e.attrib["ID"]:e for e in list(root) if e.tag=="Structure" and e.attrib.get("ID")}

def hull_at(p):
    hs=[h for h in hulls.values() if contains(h,p)]
    hs.sort(key=lambda h:abs(r4(h.attrib["rect"])[2]*r4(h.attrib["rect"])[3]))
    return hs[0] if hs else None

def gap_sides(g):
    x,y,w,h=r4(g.attrib["rect"])
    horizontal=g.attrib.get("horizontal","false").lower()=="true"
    if horizontal:
        ps=[(x-2,y-h/2),(x+w+2,y-h/2)]
    else:
        ps=[(x+w/2,y+2),(x+w/2,y-h-2)]
    hs=[hull_at(q) for q in ps]
    return [{"probe":q,"hull_id":int(h.attrib["ID"]) if h else None,"room":h.attrib.get("RoomName","") if h else None} for q,h in zip(ps,hs)]

cases=[
 ("left","2298","1347","1207","2086","1862"),
 ("right","2322","1365","1215","2091","1866")
]
out=[]
for side,pid,shid,chid,gid,anchorid in cases:
    pump=items[pid];sh=hulls[shid];ch=hulls[chid];g=gaps[gid];anchor=wps[anchorid]
    pc=center(pump);ac=point_wp(anchor);gc=center(g)
    nearby_struct=[]
    for sid,st in structures.items():
        if not st.attrib.get("rect"):continue
        d=math.dist(pc,center(st))
        if d<400:
            nearby_struct.append({"id":int(sid),"identifier":st.attrib.get("identifier"),"rect":st.attrib["rect"],"distance":round(d,2)})
    nearby_struct.sort(key=lambda x:x["distance"])
    # Candidate service chain runs horizontally at y=512: anchor -> 100px steps -> shoulder service point.
    if side=="left":
        xs=[1044,944,844,744,694,594]
    else:
        xs=[4424,4524,4624,4704,4754,4854]
    chain=[ac]+[(float(x),512.0) for x in xs]
    chain_rows=[]
    for a,b in zip(chain,chain[1:]):
        mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        mh=hull_at(mid)
        chain_rows.append({"a":a,"b":b,"length":round(math.dist(a,b),3),"mid_hull_id":int(mh.attrib["ID"]) if mh else None,"mid_room":mh.attrib.get("RoomName","") if mh else None})
    service=chain[-1]
    out.append({
      "side":side,"pump_id":int(pid),"pump_center":pc,
      "shoulder_hull":{"id":int(shid),"room":sh.attrib.get("RoomName"),"rect":sh.attrib.get("rect")},
      "command_hull":{"id":int(chid),"room":ch.attrib.get("RoomName"),"rect":ch.attrib.get("rect")},
      "shared_gap":{"id":int(gid),"rect":g.attrib.get("rect"),"center":gc,"horizontal":g.attrib.get("horizontal"),"sides":gap_sides(g)},
      "anchor_path":{"id":int(anchorid),"point":ac,"links":list(map(int,links(anchor)))},
      "proposed_chain_points":chain[1:],
      "proposed_segments":chain_rows,
      "service_to_pump_distance":round(math.dist(service,pc),3),
      "service_inside_shoulder":contains(sh,service,eps=1.0),
      "nearby_structures":nearby_struct[:20],
    })
report={"candidate":"R67-D5-MAINT-TOPOLOGY","cases":out}
outp.parent.mkdir(parents=True,exist_ok=True);outp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
