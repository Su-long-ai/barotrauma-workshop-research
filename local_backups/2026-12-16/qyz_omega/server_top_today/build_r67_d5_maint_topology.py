from __future__ import annotations
import gzip, hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

SRC=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R65C_RUNTIME\QYZ-OMEGA-RUNTIME_R65C.sub")
OUTDIR=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R67_RUNTIME")
DST=OUTDIR/"QYZ-OMEGA-RUNTIME_R67.sub"
EXPECTED="3559f0f128ffe1e2af71aba7fa0cf42cd30604d24d2d492e13d0bfd1861e4521"

raw=SRC.read_bytes(); assert hashlib.sha256(raw).hexdigest()==EXPECTED
gz=raw[:2]==b"\x1f\x8b"
root=ET.fromstring(gzip.decompress(raw) if gz else raw)
wps={e.attrib["ID"]:e for e in root.iter("WayPoint") if e.attrib.get("ID")}
structures={e.attrib["ID"]:e for e in root.iter("Structure") if e.attrib.get("ID")}

def links(e): return [v for k,v in sorted(e.attrib.items()) if k.startswith("linkedto")]
def set_links(e, ids):
    for k in list(e.attrib):
        if k.startswith("linkedto"): del e.attrib[k]
    for n,v in enumerate(ids): e.set(f"linkedto{n}",str(v))
def unlink(a,b):
    la=links(wps[a]); lb=links(wps[b])
    assert b in la and a in lb,(a,b,la,lb)
    set_links(wps[a],[x for x in la if x!=b])
    set_links(wps[b],[x for x in lb if x!=a])
def link(a,b):
    la=links(wps[a]); lb=links(wps[b])
    if b not in la: la.append(b); set_links(wps[a],la)
    if a not in lb: lb.append(a); set_links(wps[b],lb)

next_id=2548
created=[]
def new_wp(x,y):
    global next_id
    i=str(next_id); next_id+=1
    assert i not in wps
    e=ET.Element("WayPoint",{"ID":i,"x":str(int(x)),"y":str(int(y)),"spawn":"Path","IsDisabled":"false","Layer":""})
    root.append(e); wps[i]=e; created.append(i)
    return i
def chain(a,b,coords):
    unlink(a,b)
    prev=a
    for x,y in coords:
        n=new_wp(x,y); link(prev,n); prev=n
    link(prev,b)

# 1) Z1 local/service segment: replace the sparse 400 px cross-gap approach with
#    100 px hops using the existing service portal at 1911 (x=1444).
# Existing: 1882(x=1144) <-> 1903(gap x=1544), plus 1882 <-> 1911(x=1444).
# Rewire to 1882 -> 1244 -> 1344 -> 1911 -> 1903.
unlink("1882","1903")
unlink("1882","1911")
a=new_wp(1244,-512); b=new_wp(1344,-512)
link("1882",a); link(a,b); link(b,"1911"); link("1911","1903")

# 2) Z3<->Z4 is an allowed local maintenance pair. Densify both 400 px approaches
#    to gap waypoint 1905 without reconnecting either R63 isolation cut.
chain("1884","1905",[(2844,-512),(2944,-512),(3044,-512)])
chain("1905","1885",[(3244,-512),(3344,-512),(3444,-512)])

# 3) Z3 left pump sits near the intentionally isolated Z2/Z3 boundary.
#    Add a dead-end maintenance spur only; stop at x=2444, 100 px before cut waypoint 1904.
prev="1884"
for x in (2644,2544,2444):
    n=new_wp(x,-512); link(prev,n); prev=n

# 4) Z5 is intentionally isolated from Z4; densify only its local 320 px portal->interior leg.
chain("1921","1886",[(4104,-512),(4204,-512)])

# Complete the Z1-Z2 local pair on the right side too: the remaining 1903->1883
# edge is still 400 px and matches the sparse-edge failure R60B already proved.
chain("1903","1883",[(1644,-512),(1744,-512),(1844,-512)])

# 5) R65B/C fixed the upper three Z5 ladder clearances but missed the D4-D5 pair.
#    Shift exactly the two remaining collision segments 32 px left, matching R65B's proven fix.
wall_changes=[]
for sid in ("1318","1320"):
    e=structures[sid]
    assert e.attrib.get("identifier")=="dlcverticalinsidewall1"
    x,y,w,h=map(float,e.attrib["rect"].split(","))
    assert int(x)==3920 and int(w)==48,(sid,e.attrib["rect"])
    old=e.attrib["rect"]; x-=32
    e.attrib["rect"]=f"{int(x)},{int(y)},{int(w)},{int(h)}"
    wall_changes.append((sid,old,e.attrib["rect"]))

# Preserve the two R63 no-transit cuts.
assert "1884" not in links(wps["1904"]) and "1904" not in links(wps["1884"])
assert "1885" not in links(wps["1906"]) and "1906" not in links(wps["1885"])

# Reciprocal links and global single-component invariant.
path_ids={i for i,e in wps.items() if e.attrib.get("spawn")=="Path"}
bad=[]
for i in path_ids:
    for j in links(wps[i]):
        if j in path_ids and i not in links(wps[j]): bad.append((i,j))
assert not bad,bad[:20]
adj={i:set(j for j in links(wps[i]) if j in path_ids) for i in path_ids}
seen=set(); stack=[next(iter(path_ids))]
while stack:
    u=stack.pop()
    if u in seen: continue
    seen.add(u); stack.extend(adj[u]-seen)
assert len(seen)==len(path_ids),(len(seen),len(path_ids))

# No pump/device geometry or prefab values changed.
root.set("name","乾元·极 [R67 D5 MAINT TOPOLOGY]")
root.set("description",root.attrib.get("description","")+
" | R67: repair D5 maintenance access without restoring D5 as a cross-ship shortcut. "
"Densify only Z1/Z2 and Z3/Z4 local service paths, add a non-crossing Z3-left dead-end maintenance spur, "
"densify the isolated Z5 local service leg, and shift only the two previously missed Z5 D4-D5 collision wall segments 32px left. "
"R63 Z2-Z3 and Z4-Z5 transit cuts remain disconnected; pumps, prefabs, wiring, hulls, hatches and values are unchanged.")

out=ET.tostring(root,encoding="utf-8",xml_declaration=True)
OUTDIR.mkdir(parents=True,exist_ok=True)
DST.write_bytes(gzip.compress(out,9) if gz else out)
(OUTDIR/"filelist.xml").write_text(
'<?xml version="1.0" encoding="utf-8"?>\n'
'<contentpackage name="QYZ OMEGA R67 Runtime" corepackage="false" modversion="R67" gameversion="1.15.38.1">'
'<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R67.sub" />'
'</contentpackage>\n',encoding="utf-8")

vraw=DST.read_bytes(); vroot=ET.fromstring(gzip.decompress(vraw) if vraw[:2]==b"\x1f\x8b" else vraw)
assert vroot.attrib.get("name")=="乾元·极 [R67 D5 MAINT TOPOLOGY]"
print("READY_SCRIPT_RESULT",DST)
print("parent_sha256",hashlib.sha256(raw).hexdigest())
print("sha256",hashlib.sha256(vraw).hexdigest())
print("created_waypoints",created)
print("wall_changes",wall_changes)
print("path_count",len(path_ids))
