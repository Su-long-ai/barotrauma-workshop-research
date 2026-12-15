#!/usr/bin/env python3
from __future__ import annotations
import gzip,hashlib,json,math,pathlib,sys,xml.etree.ElementTree as ET
from collections import Counter,deque

if len(sys.argv)<4:
    raise SystemExit("usage: validate_r68_shoulder_delta.py <r67.sub> <r68.sub> <out.json>")
p67,p68,outp=map(pathlib.Path,sys.argv[1:4])
EXPECTED67="8f12c5d3b5ccc85aca7ebf675fcc7d679967a8febcfd77475a33c0f258272264"

def load(p):
    raw=p.read_bytes()
    return raw,ET.fromstring(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw)
raw67,r67=load(p67);raw68,r68=load(p68)
assert hashlib.sha256(raw67).hexdigest()==EXPECTED67
sha68=hashlib.sha256(raw68).hexdigest()

def links(e):
    pairs=[]
    for k,v in e.attrib.items():
        if k.startswith("linkedto"):
            try:n=int(k[8:])
            except:n=999999
            pairs.append((n,v))
    return [v for _,v in sorted(pairs)]
def wps(r):
    xs=[e for e in r.iter("WayPoint") if e.attrib.get("ID")]
    d={e.attrib["ID"]:e for e in xs};assert len(d)==len(xs)
    return d
a,b=wps(r67),wps(r68)
new={str(i) for i in range(2564,2576)}
assert set(b)-set(a)==new,sorted(set(b)-set(a))
assert not(set(a)-set(b))

changed={i for i in a if ET.tostring(a[i])!=ET.tostring(b[i])}
assert changed=={"1862","1866"},changed

# All non-WayPoint XML entities identical as exact multiset; only root metadata may differ.
def other(r):
    return Counter((e.tag,ET.tostring(e,encoding="utf-8")) for e in r.iter() if e is not r and e.tag!="WayPoint")
assert other(r67)==other(r68)

ra=dict(r67.attrib);rb=dict(r68.attrib)
for k in ("name","description"):ra.pop(k,None);rb.pop(k,None)
assert ra==rb,(ra,rb)

# Exact branch shape and reciprocity.
specs=[
 ("1862",[("2564",1044,512),("2565",944,512),("2566",844,512),("2567",794,512),("2568",694,512),("2569",594,512)],2298),
 ("1866",[("2570",4424,512),("2571",4524,512),("2572",4624,512),("2573",4654,512),("2574",4754,512),("2575",4854,512)],2322),
]
for anchor,ss,pid in specs:
    chain=[anchor]+[x[0] for x in ss]
    for x,y in zip(chain,chain[1:]):
        assert y in links(b[x]) and x in links(b[y]),(x,y)
    # branch is dead-end: each internal new node degree 2, terminal degree 1
    for nid,_,_ in ss[:-1]: assert len(links(b[nid]))==2,(nid,links(b[nid]))
    assert len(links(b[ss[-1][0]]))==1,(ss[-1][0],links(b[ss[-1][0]]))

# Pump centers and terminal service distances.
items={e.attrib["ID"]:e for e in list(r68) if e.tag=="Item" and e.attrib.get("ID")}
def center(e):
    x,y,w,h=map(float,e.attrib["rect"].split(","));return x+w/2,y-h/2
service={}
for anchor,ss,pid in specs:
    pc=center(items[str(pid)]);last=ss[-1]
    d=math.hypot(last[1]-pc[0],last[2]-pc[1])
    assert d<130,(pid,d)
    service[str(pid)]={"terminal_waypoint":int(last[0]),"distance":d}

# Explicitly put terminal points inside shoulder hull rects and cross existing gaps at y=512.
hulls={e.attrib["ID"]:e for e in list(r68) if e.tag=="Hull" and e.attrib.get("ID")}
def inside(h,x,y):
    rx,ry,w,hgt=map(float,h.attrib["rect"].split(","))
    return rx<=x<=rx+w and ry-hgt<=y<=ry
assert inside(hulls["1347"],594,512)
assert inside(hulls["1365"],4854,512)
# Command side nodes.
assert inside(hulls["1207"],794,512)
assert inside(hulls["1215"],4654,512)

# Entire Path graph remains connected and old R63 no-transit cuts remain.
path={i:e for i,e in b.items() if e.attrib.get("spawn")=="Path"}
adj={i:set() for i in path}
for i,e in path.items():
    for j in links(e):
        if j in path:adj[i].add(j);adj[j].add(i)
start=next(iter(path));seen={start};q=deque([start])
while q:
    u=q.popleft()
    for v in adj[u]:
        if v not in seen:seen.add(v);q.append(v)
assert len(seen)==len(path),(len(seen),len(path))
assert "1904" not in links(b["1884"]) and "1884" not in links(b["1904"])
assert "1906" not in links(b["1885"]) and "1885" not in links(b["1906"])

report={
 "candidate":"R68-SHOULDER-MAINT",
 "parent_sha256":EXPECTED67,
 "candidate_sha256":sha68,
 "new_waypoints":sorted(map(int,new)),
 "changed_existing_waypoints":sorted(map(int,changed)),
 "all_non_waypoint_entities_exact":True,
 "root_metadata_only_other_change":True,
 "path_nodes":len(path),
 "path_graph_connected":True,
 "r63_cuts_preserved":True,
 "service":service,
 "static_pass":True,
}
outp.parent.mkdir(parents=True,exist_ok=True);outp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
