#!/usr/bin/env python3
from __future__ import annotations
import gzip,json,math,pathlib,sys,xml.etree.ElementTree as ET
from collections import Counter,defaultdict

if len(sys.argv)<2:
    raise SystemExit("usage: validate_r67_structural_integrity.py <r67.sub> [out.json]")
p=pathlib.Path(sys.argv[1])
outp=pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else pathlib.Path("R67_STRUCTURAL_INTEGRITY.json")
raw=p.read_bytes()
root=ET.fromstring(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw)
errors=[];warnings=[]

if root.tag!="Submarine": errors.append(f"root={root.tag}")

# Scope top-level saved entities only; nested inventory Items have local IDs.
elements=[e for e in list(root) if e.tag!="LinkedSubmarine"]
id_elems=[(int(e.attrib["ID"]),e) for e in elements if e.attrib.get("ID","").isdigit()]
counts=Counter(i for i,_ in id_elems)
dups=sorted(i for i,n in counts.items() if n>1)
if dups: errors.append(f"duplicate top-level IDs: {dups[:20]}")
ids=set(counts)
by_id={str(i):e for i,e in id_elems}
item_ids={str(i) for i,e in id_elems if e.tag=="Item"}

# Root attribute references.
missing=[]
for e in elements:
    for key in ("linked","contained","gap","ladders","linkedto"):
        for q in e.attrib.get(key,"").split(","):
            q=q.strip()
            if q.isdigit() and int(q) not in ids: missing.append((e.tag,e.attrib.get("ID"),key,q))
    for k,v in e.attrib.items():
        if k.lower().startswith("linkedto") and v.isdigit() and int(v) not in ids:
            missing.append((e.tag,e.attrib.get("ID"),k,v))
if missing: errors.append(f"missing top-level refs: {missing[:20]}")

# Saved container ownership.
contained_owners=defaultdict(list);bad_contained=[]
for e in elements:
    if e.tag!="Item": continue
    iid=e.attrib.get("ID","")
    for idx,ic in enumerate(e.findall("ItemContainer")):
        rawc=ic.attrib.get("contained","").replace(";",",")
        for q in rawc.split(","):
            q=q.strip()
            if not q:continue
            if q not in item_ids:bad_contained.append((iid,idx,q))
            contained_owners[q].append((iid,idx))
if bad_contained:errors.append(f"bad contained refs: {bad_contained[:20]}")
multi=[(q,owners) for q,owners in contained_owners.items() if len(owners)>1]
if multi:errors.append(f"multiply-contained items: {multi[:20]}")

# Wire endpoint integrity.
wire_by_id={str(i):e for i,e in id_elems if e.tag=="Item" and e.find("Wire") is not None}
wire_refs=defaultdict(list);invalid_wire_targets=[]
for e in elements:
    if e.tag!="Item":continue
    cp=e.find("ConnectionPanel")
    if cp is None:continue
    iid=e.attrib.get("ID","")
    for port in list(cp):
        for lk in port.findall("link"):
            wid=lk.attrib.get("w","")
            if not wid:continue
            if wid not in wire_by_id:
                if wid in by_id:invalid_wire_targets.append((iid,port.attrib.get("name",""),wid,by_id[wid].tag))
                continue
            wire_refs[wid].append((iid,port.tag,port.attrib.get("name",""),lk.attrib.get("i","")))
if invalid_wire_targets:errors.append(f"ConnectionPanel links to non-Wire: {invalid_wire_targets[:20]}")
dangling=[];malformed=[]
for wid,w in wire_by_id.items():
    refs=wire_refs.get(wid,[])
    if not refs:continue
    if len(refs)!=2:
        dangling.append((wid,len(refs),refs));continue
    explicit_i=[x[3] for x in refs if x[3] not in ("",None)]
    if any(x not in ("0","1") for x in explicit_i) or len(explicit_i)!=len(set(explicit_i)) or len({(x[0],x[2]) for x in refs})!=2:
        malformed.append((wid,refs))
    wn=w.find("Wire")
    vals=[x for x in (wn.attrib.get("nodes","") if wn is not None else "").split(";") if x!=""]
    if vals:
        try:
            nums=[float(x) for x in vals]
            ok=len(nums)>=4 and len(nums)%2==0
        except Exception:ok=False
        if not ok:malformed.append((wid,"invalid_nodes"))
if dangling:errors.append(f"one/multi-ended referenced wires: {dangling[:20]}")
if malformed:errors.append(f"malformed wires: {malformed[:20]}")

# Waypoint reciprocity + connected Path graph.
wps={str(i):e for i,e in id_elems if e.tag=="WayPoint"}
asym=[]
def wp_links(w):
    return [v for k,v in w.attrib.items() if k.lower().startswith("linkedto") and v.isdigit()]
for wid,w in wps.items():
    for t in wp_links(w):
        if t in wps and wid not in set(wp_links(wps[t])):asym.append((wid,t))
if asym:errors.append(f"asymmetric waypoints: {asym[:20]}")
path={wid:w for wid,w in wps.items() if w.attrib.get("spawn","Path").lower()=="path"}
adj={wid:set() for wid in path}
for wid,w in path.items():
    for t in wp_links(w):
        if t in path:adj[wid].add(t);adj[t].add(wid)
seen=set()
if path:
    stack=[next(iter(path))]
    while stack:
        u=stack.pop()
        if u in seen:continue
        seen.add(u);stack.extend(adj[u]-seen)
if len(seen)!=len(path):errors.append(f"Path graph disconnected: {len(seen)}/{len(path)}")

# Water sanity and Gap.FindHulls-style geometry.
def rect(e):
    return tuple(map(float,e.attrib.get("rect","0,0,0,0").split(",")))
hulls=[e for e in elements if e.tag=="Hull"]
overfilled=[];initially_wet=[]
for h in hulls:
    try:
        x,y,w,hh=rect(h);cap=abs(w*hh);water=float(h.attrib.get("water","0") or 0)
    except Exception:continue
    max_water=cap*1.05
    if water>max_water+max(1.0,max_water*0.001):overfilled.append((h.attrib.get("ID"),water,max_water))
    elif water>0.001:initially_wet.append((h.attrib.get("ID"),round(water,2),h.attrib.get("RoomName","")))
if overfilled:errors.append(f"overfilled hulls: {overfilled[:20]}")
if initially_wet:warnings.append(f"initially wet hulls for review: {initially_wet[:20]}")
def hb(h):
    x,y,w,hh=rect(h);return x,y-hh,x+w,y
def find_hull(px,py):
    hits=[]
    for h in hulls:
        x1,y1,x2,y2=hb(h)
        if x1<=px<=x2 and y1<=py<=y2:hits.append((abs((x2-x1)*(y2-y1)),h))
    return min(hits,key=lambda q:q[0])[1] if hits else None
zero=[];same=[]
for g in [e for e in elements if e.tag=="Gap"]:
    x,y,w,hh=rect(g);horizontal=g.attrib.get("horizontal","false").lower()=="true"
    probes=((x-1,y-hh/2),(x+w+1,y-hh/2)) if horizontal else ((x+w/2,y+1),(x+w/2,y-hh-1))
    hs=[find_hull(*q) for q in probes]
    if hs[0] is None and hs[1] is None:zero.append(g.attrib.get("ID"))
    if hs[0] is not None and hs[0] is hs[1]:same.append(g.attrib.get("ID"))
if zero:errors.append(f"gaps resolve to no hull: {zero[:20]}")
if same:errors.append(f"gaps resolve to same hull both sides: {same[:20]}")

# Saved drive-control closure, independent of prefab database.
root_items=[e for e in elements if e.tag=="Item"]
def tags(e):
    return {x.strip().lower() for x in e.attrib.get("Tags",e.attrib.get("tags","")).split(",") if x.strip()}
nav=[e for e in root_items if "primarynavterminal" in tags(e) and e.find("Steering") is not None]
drive={}
if len(nav)!=1:
    errors.append(f"primarynavterminal Steering count={len(nav)}")
else:
    endpoints=defaultdict(list)
    for e in root_items:
        cp=e.find("ConnectionPanel")
        if cp is None:continue
        for conn in list(cp):
            cname=conn.attrib.get("name","")
            for lk in conn.findall("link"):
                wid=lk.attrib.get("w","")
                if wid:endpoints[wid].append((e,cname))
    def follow(src,srcconn,target_component,target_conn):
        found=set();visited=set()
        def walk(item,cname):
            key=(item.attrib.get("ID",""),cname)
            if key in visited:return
            visited.add(key)
            cp=item.find("ConnectionPanel")
            if cp is None:return
            c=next((x for x in list(cp) if x.attrib.get("name")==cname),None)
            if c is None:return
            for lk in c.findall("link"):
                for other,oc in endpoints.get(lk.attrib.get("w",""),[]):
                    if other is item and oc==cname:continue
                    if oc==target_conn and other.find(target_component) is not None:
                        found.add(other.attrib.get("ID",""));continue
                    relay=other.find("RelayComponent")
                    if relay is not None and oc.startswith("signal_in") and relay.attrib.get("IsOn","True").lower()=="true":
                        walk(other,"signal_out"+oc[len("signal_in"):]);continue
                    if other.attrib.get("identifier","").lower()=="circuitbox" and oc.startswith("signal_in"):
                        ocp=other.find("ConnectionPanel")
                        if ocp is not None:
                            for out in list(ocp):
                                n=out.attrib.get("name","")
                                if n.startswith("signal_out"):walk(other,n)
        walk(src,srcconn);return found
    engines={e.attrib.get("ID","") for e in root_items if e.find("Engine") is not None and e.find("ConnectionPanel") is not None and any(c.attrib.get("name")=="set_force" for c in list(e.find("ConnectionPanel")))}
    ballast={e.attrib.get("ID","") for e in root_items if e.find("Pump") is not None and "ballast" in tags(e) and e.find("ConnectionPanel") is not None and any(c.attrib.get("name")=="set_targetlevel" for c in list(e.find("ConnectionPanel")))}
    re=follow(nav[0],"velocity_x_out","Engine","set_force")
    rb=follow(nav[0],"velocity_y_out","Pump","set_targetlevel")
    me=sorted(engines-re,key=lambda x:int(x));mb=sorted(ballast-rb,key=lambda x:int(x))
    drive={"nav_id":int(nav[0].attrib["ID"]),"expected_engines":sorted(map(int,engines)),"reachable_engines":sorted(map(int,re)),"expected_ballast":sorted(map(int,ballast)),"reachable_ballast":sorted(map(int,rb))}
    if me:errors.append(f"helm cannot reach engines {me}")
    if mb:errors.append(f"helm cannot reach ballast {mb}")

report={
 "candidate":"R67-D5-MAINT-TOPOLOGY",
 "pass":not errors,
 "errors":errors,
 "warnings":warnings,
 "counts":{
   "top_level_entities":len(elements),"items":sum(e.tag=="Item" for e in elements),
   "structures":sum(e.tag=="Structure" for e in elements),"hulls":len(hulls),
   "gaps":sum(e.tag=="Gap" for e in elements),"waypoints":len(wps),"path_waypoints":len(path),
   "wire_items":len(wire_by_id),
 },
 "path_connected":len(seen)==len(path),
 "drive_control":drive,
}
outp.parent.mkdir(parents=True,exist_ok=True)
outp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
raise SystemExit(0 if not errors else 2)
