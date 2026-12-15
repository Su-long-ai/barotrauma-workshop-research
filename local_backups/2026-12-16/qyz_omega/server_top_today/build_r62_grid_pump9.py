from __future__ import annotations

import gzip
import hashlib
import re
from pathlib import Path
import xml.etree.ElementTree as ET

SRC=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R61K_RUNTIME\QYZ-OMEGA-RUNTIME_R61K.sub")
OUTDIR=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R62_RUNTIME")
DST=OUTDIR/"QYZ-OMEGA-RUNTIME_R62.sub"
EXPECTED_PARENT="a8333fdce47eb8a8bd5b3c93c2e02d9347c6f0e14540928a6d9a0c3dd2bd7a01"

raw=SRC.read_bytes()
assert hashlib.sha256(raw).hexdigest()==EXPECTED_PARENT
gz=raw[:2]==b"\x1f\x8b"
root=ET.fromstring(gzip.decompress(raw) if gz else raw)

def r4(s):
    return list(map(float,s.split(",")))

def center(s):
    x,y,w,h=r4(s)
    return x+w/2.0,y-h/2.0

def contains(rect,pt):
    x,y,w,h=r4(rect); px,py=pt
    return x<=px<=x+w and y-h<=py<=y

def fmt(v):
    return str(int(v)) if float(v).is_integer() else str(v)

hulls=[e for e in root.iter() if e.tag.lower()=="hull" and e.attrib.get("rect")]
pumps=[]
for item in root.iter("Item"):
    if item.attrib.get("identifier")!="descendantsmallpump":
        continue
    pt=center(item.attrib["rect"])
    hs=[h for h in hulls if contains(h.attrib["rect"],pt)]
    if not hs:
        continue
    hs=sorted(hs,key=lambda h:(0 if re.match(r"^QYZ D[1-4] ",h.attrib.get("RoomName","")) else 1))
    room=hs[0].attrib.get("RoomName","")
    if re.match(r"^QYZ D[1-4] ",room):
        pumps.append((int(item.attrib["ID"]),item,hs[0],room))
pumps.sort(key=lambda x:x[0])
assert len(pumps)==20, len(pumps)

matches=[p for p in pumps if p[3]=="QYZ D1 Command / Medical Z3"]
assert len(matches)==1, [(p[0],p[3]) for p in matches]
pid,item,hull,room=matches[0]
x,y,w,h=r4(item.attrib["rect"])
old=item.attrib["rect"]
item.attrib["rect"]=",".join(map(fmt,[x+80.0,y,w,h]))
assert contains(hull.attrib["rect"],center(item.attrib["rect"]))

root.set("name","乾元·极 [R62 NAV+PUMP+GRID]")
root.set(
    "description",
    root.attrib.get("description","")
    + " | R62: retain R61K dual power cross-feeds proven by single-junction fault A/B, and move only D1 Z3 small-pump ID 2127 +80px horizontally. "
      "This is the smallest zero-background-bot repairability fix for the sole R61 fresh-round pump failure; all other R61 pump positions remain unchanged."
)

out=ET.tostring(root,encoding="utf-8",xml_declaration=True)
OUTDIR.mkdir(parents=True,exist_ok=True)
DST.write_bytes(gzip.compress(out,9) if gz else out)
(OUTDIR/"filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R62 Runtime" corepackage="false" modversion="R62" gameversion="1.15.38.1">'
    '<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R62.sub" />'
    '</contentpackage>\n',
    encoding="utf-8"
)

vraw=DST.read_bytes()
vroot=ET.fromstring(gzip.decompress(vraw) if vraw[:2]==b"\x1f\x8b" else vraw)
assert vroot.attrib.get("name")=="乾元·极 [R62 NAV+PUMP+GRID]"
vhulls=[e for e in vroot.iter() if e.tag.lower()=="hull" and e.attrib.get("rect")]
vmatches=[]
for vp in vroot.iter("Item"):
    if vp.attrib.get("identifier")!="descendantsmallpump":
        continue
    vpt=center(vp.attrib["rect"])
    vhs=[h for h in vhulls if contains(h.attrib["rect"],vpt)]
    if not vhs:
        continue
    vhs=sorted(vhs,key=lambda h:(0 if re.match(r"^QYZ D[1-4] ",h.attrib.get("RoomName","")) else 1))
    if vhs[0].attrib.get("RoomName")=="QYZ D1 Command / Medical Z3":
        vmatches.append(vp)
assert len(vmatches)==1
assert vmatches[0].attrib["rect"]==item.attrib["rect"]
print("READY_SCRIPT_RESULT",DST)
print("parent_sha256",hashlib.sha256(raw).hexdigest())
print("sha256",hashlib.sha256(DST.read_bytes()).hexdigest())
print("pump_saved_id",pid)
print("room",room)
print("old_rect",old)
print("new_rect",item.attrib["rect"])
