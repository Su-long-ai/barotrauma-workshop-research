#!/usr/bin/env python3
from __future__ import annotations
import gzip, hashlib, json, math, pathlib, sys
import xml.etree.ElementTree as ET

if len(sys.argv) < 3:
    raise SystemExit("usage: validate_r67_backup.py <r65c.sub> <r67.sub> [out.json]")
p65=pathlib.Path(sys.argv[1]); p67=pathlib.Path(sys.argv[2])
outp=pathlib.Path(sys.argv[3]) if len(sys.argv)>3 else pathlib.Path("R67_BACKUP_STATIC_RESULT.json")

EXPECTED65="3559f0f128ffe1e2af71aba7fa0cf42cd30604d24d2d492e13d0bfd1861e4521"
EXPECTED67="8f12c5d3b5ccc85aca7ebf675fcc7d679967a8febcfd77475a33c0f258272264"

def readroot(p):
    raw=p.read_bytes()
    xml=gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw
    return raw,ET.fromstring(xml)

raw65,r65=readroot(p65); raw67,r67=readroot(p67)
assert hashlib.sha256(raw65).hexdigest()==EXPECTED65
assert hashlib.sha256(raw67).hexdigest()==EXPECTED67

def keymap(root,tag=None):
    out={}
    for e in root.iter():
        if e.attrib.get("ID") and (tag is None or e.tag==tag):
            k=(e.tag,e.attrib["ID"])
            assert k not in out,k
            out[k]=e
    return out
def attrs(e): return dict(e.attrib)
def links(e):
    a=[]
    for k,v in e.attrib.items():
        if k.startswith("linkedto"):
            try:n=int(k[8:])
            except:n=999999
            a.append((n,v))
    return [v for _,v in sorted(a)]

m65=keymap(r65); m67=keymap(r67)
keys65=set(m65);keys67=set(m67)
new_keys=keys67-keys65
removed_keys=keys65-keys67
assert not removed_keys,sorted(removed_keys)[:20]

new_wp_ids={str(i) for i in range(2548,2564)}
assert new_keys=={("WayPoint",i) for i in new_wp_ids},sorted(new_keys)

allowed_original_wp={"1882","1903","1911","1884","1905","1885","1921","1886","1883"}
allowed_struct={"1318","1320"}
unexpected=[]
for k in keys65:
    e0,e1=m65[k],m67[k]
    if ET.tostring(e0,encoding="utf-8")==ET.tostring(e1,encoding="utf-8"):
        continue
    tag,i=k
    if tag=="WayPoint" and i in allowed_original_wp: continue
    if tag=="Structure" and i in allowed_struct: continue
    unexpected.append(k)
assert not unexpected,unexpected[:30]

wall_changes={}
for i in sorted(allowed_struct):
    a0=attrs(m65[("Structure",i)]);a1=attrs(m67[("Structure",i)])
    old=a0["rect"];new=a1["rect"]
    x0,y0,w0,h0=map(float,old.split(","))
    x1,y1,w1,h1=map(float,new.split(","))
    assert (x1,y1,w1,h1)==(x0-32,y0,w0,h0),(i,old,new)
    b0=dict(a0);b1=dict(a1);b0.pop("rect");b1.pop("rect")
    assert b0==b1,(i,b0,b1)
    wall_changes[i]={"before":old,"after":new}

wps={e.attrib["ID"]:e for e in r67.iter("WayPoint") if e.attrib.get("ID") and e.attrib.get("spawn")=="Path"}
for i in new_wp_ids:
    assert i in wps and wps[i].attrib.get("IsDisabled")=="false"

# Exact local service chains created by R67.
chains=[
    ["1882","2548","2549","1911","1903"],
    ["1903","2561","2562","2563","1883"],
    ["1884","2550","2551","2552","1905","2553","2554","2555","1885"],
    ["1884","2556","2557","2558"],
    ["1921","2559","2560","1886"],
]
chain_max=[]
for chain in chains:
    ds=[]
    for a,b in zip(chain,chain[1:]):
        assert b in links(wps[a]) and a in links(wps[b]),(a,b,links(wps[a]),links(wps[b]))
        ax,ay=float(wps[a].attrib["x"]),float(wps[a].attrib["y"])
        bx,by=float(wps[b].attrib["x"]),float(wps[b].attrib["y"])
        ds.append(math.hypot(bx-ax,by-ay))
    assert max(ds)<=120.0001,(chain,ds)
    chain_max.append(max(ds))

# Preserve both intentional R63 no-transit cuts.
assert "1904" not in links(wps["1884"]) and "1884" not in links(wps["1904"])
assert "1906" not in links(wps["1885"]) and "1885" not in links(wps["1906"])

# Every Path link remains reciprocal and the path graph remains one component.
bad=[]
adj={i:set() for i in wps}
for i,e in wps.items():
    for j in links(e):
        if j in wps:
            adj[i].add(j)
            if i not in links(wps[j]): bad.append((i,j))
assert not bad,bad[:20]
seen=set();stack=[next(iter(wps))]
while stack:
    u=stack.pop()
    if u in seen:continue
    seen.add(u);stack.extend(adj[u]-seen)
assert len(seen)==len(wps),(len(seen),len(wps))

# Root metadata may change only in name/description.
a0=dict(r65.attrib);a1=dict(r67.attrib)
for k in ("name","description"):a0.pop(k,None);a1.pop(k,None)
assert a0==a1,(a0,a1)

# Explicit high-value invariants.
for tag in ("Item","Hull","Gap","Wire"):
    a={k:ET.tostring(v,encoding="utf-8") for k,v in m65.items() if k[0]==tag}
    b={k:ET.tostring(v,encoding="utf-8") for k,v in m67.items() if k[0]==tag}
    assert a==b,tag

report={
    "candidate":"R67-D5-MAINT-TOPOLOGY",
    "source_sha256":EXPECTED65,
    "candidate_sha256":EXPECTED67,
    "new_waypoints":sorted(map(int,new_wp_ids)),
    "changed_original_waypoints":sorted(map(int,allowed_original_wp)),
    "wall_changes":wall_changes,
    "chain_max_edges":chain_max,
    "r63_cuts_preserved":True,
    "path_nodes":len(wps),
    "path_graph_connected":True,
    "unexpected_entity_changes":unexpected,
    "items_hulls_gaps_wires_byte_identical":True,
    "static_pass":True,
}
outp.parent.mkdir(parents=True,exist_ok=True)
outp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
