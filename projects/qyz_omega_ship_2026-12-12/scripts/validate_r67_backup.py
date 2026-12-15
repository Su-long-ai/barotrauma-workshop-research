#!/usr/bin/env python3
from __future__ import annotations
import gzip, hashlib, json, math, pathlib, sys
from collections import Counter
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

def unique_by_id(root,tag):
    elems=[e for e in root.iter(tag) if e.attrib.get("ID")]
    out={e.attrib["ID"]:e for e in elems}
    assert len(out)==len(elems),(tag,len(elems),len(out))
    return out

def links(e):
    pairs=[]
    for k,v in e.attrib.items():
        if not k.startswith("linkedto"): continue
        try:n=int(k[8:])
        except ValueError:n=999999
        pairs.append((n,v))
    return [v for _,v in sorted(pairs)]

wp65=unique_by_id(r65,"WayPoint"); wp67=unique_by_id(r67,"WayPoint")
st65=unique_by_id(r65,"Structure"); st67=unique_by_id(r67,"Structure")

new_wp_ids={str(i) for i in range(2548,2564)}
assert set(wp67)-set(wp65)==new_wp_ids,sorted(set(wp67)-set(wp65))
assert not (set(wp65)-set(wp67)),sorted(set(wp65)-set(wp67))
assert set(st65)==set(st67)

allowed_original_wp={"1882","1903","1911","1884","1905","1885","1921","1886","1883"}
changed_wp={i for i in wp65 if dict(wp65[i].attrib)!=dict(wp67[i].attrib) or list(wp65[i])!=list(wp67[i])}
assert changed_wp==allowed_original_wp,(sorted(changed_wp),sorted(allowed_original_wp))

changed_struct={i for i in st65 if dict(st65[i].attrib)!=dict(st67[i].attrib) or ET.tostring(st65[i])!=ET.tostring(st67[i])}
assert changed_struct=={"1318","1320"},sorted(changed_struct)

wall_changes={}
for i in sorted(changed_struct):
    a0=dict(st65[i].attrib);a1=dict(st67[i].attrib)
    old=a0["rect"];new=a1["rect"]
    x0,y0,w0,h0=map(float,old.split(","))
    x1,y1,w1,h1=map(float,new.split(","))
    assert (x1,y1,w1,h1)==(x0-32,y0,w0,h0),(i,old,new)
    b0=dict(a0);b1=dict(a1);b0.pop("rect");b1.pop("rect")
    assert b0==b1,(i,b0,b1)
    # Structures have no semantic child change.
    c0=ET.fromstring(ET.tostring(st65[i])); c1=ET.fromstring(ET.tostring(st67[i]))
    c0.set("rect",new)
    assert ET.tostring(c0)==ET.tostring(c1),(i,ET.tostring(c0),ET.tostring(c1))
    wall_changes[i]={"before":old,"after":new}

for i in new_wp_ids:
    assert wp67[i].attrib.get("spawn")=="Path"
    assert wp67[i].attrib.get("IsDisabled")=="false"

wps={i:e for i,e in wp67.items() if e.attrib.get("spawn")=="Path"}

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

assert "1904" not in links(wps["1884"]) and "1884" not in links(wps["1904"])
assert "1906" not in links(wps["1885"]) and "1885" not in links(wps["1906"])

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

# Root metadata may change only in user-facing name/description.
a0=dict(r65.attrib);a1=dict(r67.attrib)
for k in ("name","description"):a0.pop(k,None);a1.pop(k,None)
assert a0==a1,(a0,a1)

# Compare every non-WayPoint/non-Structure element as a multiset of exact XML bytes.
# Nested inventory Item IDs are local/not globally unique, so an ID-keyed map is invalid here.
def untouched_multiset(root):
    rows=[]
    for e in root.iter():
        if e is root or e.tag in ("WayPoint","Structure"): continue
        rows.append((e.tag,ET.tostring(e,encoding="utf-8")))
    return Counter(rows)

u65=untouched_multiset(r65);u67=untouched_multiset(r67)
assert u65==u67,{"removed":list((u65-u67).items())[:8],"added":list((u67-u65).items())[:8]}

report={
    "candidate":"R67-D5-MAINT-TOPOLOGY",
    "source_sha256":EXPECTED65,
    "candidate_sha256":EXPECTED67,
    "new_waypoints":sorted(map(int,new_wp_ids)),
    "changed_original_waypoints":sorted(map(int,changed_wp)),
    "wall_changes":wall_changes,
    "chain_max_edges":chain_max,
    "r63_cuts_preserved":True,
    "path_nodes":len(wps),
    "path_graph_connected":True,
    "all_other_xml_elements_exact_multiset_match":True,
    "static_pass":True,
}
outp.parent.mkdir(parents=True,exist_ok=True)
outp.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
