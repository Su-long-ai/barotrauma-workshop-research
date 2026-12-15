from __future__ import annotations

import gzip, hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

SRC=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R59A_RUNTIME\QYZ-OMEGA-RUNTIME_R59A.sub")
OUTDIR=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R60B_RUNTIME")
DST=OUTDIR/"QYZ-OMEGA-RUNTIME_R60B.sub"
EXPECTED="b6c7f4311a718b670a62089d3d03bc1ef7fc1712a65c71cc46519dffb04ffef3"

raw=SRC.read_bytes(); assert hashlib.sha256(raw).hexdigest()==EXPECTED
gz=raw[:2]==b"\x1f\x8b"
root=ET.fromstring(gzip.decompress(raw) if gz else raw)
wps={e.attrib["ID"]:e for e in root.iter() if e.tag=="WayPoint" and e.attrib.get("ID")}
gaps={e.attrib["ID"]:e for e in root.iter() if e.tag=="Gap" and e.attrib.get("ID")}

def links(e): return [v for k,v in e.attrib.items() if k.startswith("linkedto")]
def set_links(e,ids):
    for k in list(e.attrib):
        if k.startswith("linkedto"): del e.attrib[k]
    for n,v in enumerate(ids): e.set(f"linkedto{n}",str(v))
def replace_link(e,old,new):
    cur=links(e); assert old in cur,(e.attrib.get("ID"),old,cur)
    out=[]
    for x in cur:
        y=new if x==old else x
        if y not in out: out.append(y)
    set_links(e,out)

next_id=2501
created=[]
def new_wp(x,y,linked,gap=None):
    global next_id
    ident=str(next_id); next_id+=1
    assert ident not in wps
    a={"ID":ident,"x":str(x),"y":str(y),"spawn":"Path","IsDisabled":"false","Layer":""}
    if gap is not None:a["gap"]=str(gap)
    e=ET.Element("WayPoint",a);set_links(e,linked);root.append(e);wps[ident]=e;created.append(ident)
    return ident

# Equipped true-R59A adjacent-edge evidence:
# PASS: 9/16 horizontal, including the R52-fixed D1 Z3-Z4.
# FAIL edges targeted here only:
# D1 Z1-Z2, Z2-Z3, Z4-Z5; D2 Z1-Z2; D3 Z1-Z2; D4 Z1-Z2, Z4-Z5.
# All already-PASS horizontal edges are intentionally untouched.

# D1: apply exactly the R52-proven ConnectedGap dense-row pattern to the 3 remaining failures.
for bx,gid,lc,ls,rs,rc in [
    (1544,"1830","1862","2457","2458","1863"),
    (2344,"1835","1863","2459","2460","1864"),
    (3944,"1845","1865","2463","2464","1866"),
]:
    assert gaps[gid].attrib.get("horizontal")=="true"
    wps[ls].set("x",str(bx-50)); wps[ls].set("y","494")
    wps[rs].set("x",str(bx+50)); wps[rs].set("y","494")
    l1=new_wp(bx-350,494,[]); l2=new_wp(bx-250,494,[]); l3=new_wp(bx-150,494,[])
    gw=new_wp(bx,518,[],gid)
    r1=new_wp(bx+150,494,[]); r2=new_wp(bx+250,494,[]); r3=new_wp(bx+350,494,[])
    replace_link(wps[lc],ls,l1); replace_link(wps[rc],rs,r3)
    set_links(wps[l1],[lc,l2]); set_links(wps[l2],[l1,l3]); set_links(wps[l3],[l2,ls])
    set_links(wps[ls],[l3,gw]); set_links(wps[gw],[ls,rs]); set_links(wps[rs],[gw,r1])
    set_links(wps[r1],[rs,r2]); set_links(wps[r2],[r1,r3]); set_links(wps[r3],[r2,rc])

# Existing-gap sparse failures: densify only these four 400px approaches.
for y,bx,gwp,gid,lc,rc in [
    (256,1544,"1891","1831","1867","1868"),  # D2 Z1-Z2
    (0,1544,"1895","1832","1872","1873"),    # D3 Z1-Z2
    (-256,1544,"1899","1833","1877","1878"), # D4 Z1-Z2
    (-256,3944,"1902","1848","1880","1881"), # D4 Z4-Z5
]:
    assert wps[gwp].attrib.get("gap")==gid
    assert int(float(wps[gwp].attrib["x"]))==bx
    l1=new_wp(bx-300,y,[]); l2=new_wp(bx-200,y,[]); l3=new_wp(bx-100,y,[])
    r1=new_wp(bx+100,y,[]); r2=new_wp(bx+200,y,[]); r3=new_wp(bx+300,y,[])
    replace_link(wps[lc],gwp,l1); replace_link(wps[rc],gwp,r3)
    set_links(wps[l1],[lc,l2]); set_links(wps[l2],[l1,l3]); set_links(wps[l3],[l2,gwp])
    extra=[x for x in links(wps[gwp]) if x not in {lc,rc}]
    set_links(wps[gwp],[l3,r1]+extra)
    set_links(wps[r1],[gwp,r2]); set_links(wps[r2],[r1,r3]); set_links(wps[r3],[r2,rc])

# R52 reference remains unchanged.
assert wps["1889"].attrib.get("gap")=="1840"
assert wps["1889"].attrib.get("x")=="3144" and wps["1889"].attrib.get("y")=="518"
for i in ["2465","2466","2467","2468","2469","2470"]: assert i in wps

# Reciprocal Path links and single-component invariant.
path_ids={i for i,e in wps.items() if e.attrib.get("spawn")=="Path"}
bad=[]
for i in path_ids:
    for j in links(wps[i]):
        if j in path_ids and i not in links(wps[j]): bad.append((i,j))
assert not bad,bad[:20]
adj={i:set(j for j in links(wps[i]) if j in path_ids) for i in path_ids}
seen=set();stack=[next(iter(path_ids))]
while stack:
    u=stack.pop()
    if u in seen: continue
    seen.add(u);stack.extend(adj[u]-seen)
assert len(seen)==len(path_ids),(len(seen),len(path_ids))

root.set("name","乾元·极 [R60B TARGETED H-FIX]")
root.set("description",root.attrib.get("description","")+" | R60B: targeted dense-path repair of only the seven horizontal D1-D4 adjacent edges that still failed with fully equipped/credentialed mechanics; preserves the nine equipped-PASS horizontal edges and all hull/door/equipment/prefab geometry.")

out=ET.tostring(root,encoding="utf-8",xml_declaration=True)
OUTDIR.mkdir(parents=True,exist_ok=True)
DST.write_bytes(gzip.compress(out,9) if gz else out)
(OUTDIR/"filelist.xml").write_text(
'<?xml version="1.0" encoding="utf-8"?>\n'
'<contentpackage name="QYZ OMEGA R60B Runtime" corepackage="false" modversion="R60B" gameversion="1.15.38.1">'
'<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R60B.sub" />'
'</contentpackage>\n',encoding="utf-8")
print("READY_SCRIPT_RESULT",DST)
print("source_sha256",hashlib.sha256(raw).hexdigest())
print("sha256",hashlib.sha256(DST.read_bytes()).hexdigest())
print("new_waypoints",len(created))
print("path_waypoints",len(path_ids))
