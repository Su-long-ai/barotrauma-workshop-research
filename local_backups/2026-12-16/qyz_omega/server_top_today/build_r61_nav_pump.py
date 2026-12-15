from __future__ import annotations

import gzip
import hashlib
import re
from pathlib import Path
import xml.etree.ElementTree as ET

SRC=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R60B_RUNTIME\QYZ-OMEGA-RUNTIME_R60B.sub")
OUTDIR=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R61_RUNTIME")
DST=OUTDIR/"QYZ-OMEGA-RUNTIME_R61.sub"
EXPECTED_PARENT="c8edbce7b3590a7bbc1adb162456183d4b523ea808d529f111b0dccf19883c32"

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
changes=[]
for item in root.iter("Item"):
    if item.attrib.get("identifier")!="descendantsmallpump":
        continue
    pt=center(item.attrib["rect"])
    hs=[h for h in hulls if contains(h.attrib["rect"],pt)]
    if not hs:
        continue
    # Prefer the named D1-D4 hull if overlaps exist.
    hs=sorted(hs,key=lambda h:(0 if re.match(r"^QYZ D[1-4] ",h.attrib.get("RoomName","")) else 1))
    hull=hs[0]
    room=hull.attrib.get("RoomName","")
    if not re.match(r"^QYZ D[1-4] ",room):
        continue

    x,y,w,h=r4(item.attrib["rect"])
    if room=="QYZ D3 Engineering / Power Z4":
        dx,dy=-200.0,-120.0
    elif room.startswith("QYZ D4 "):
        dx,dy=0.0,-120.0
    else:
        dx,dy=0.0,-90.0

    old=item.attrib["rect"]
    item.attrib["rect"]=",".join(map(fmt,[x+dx,y+dy,w,h]))
    newpt=center(item.attrib["rect"])
    assert contains(hull.attrib["rect"],newpt), (room,old,item.attrib["rect"],hull.attrib["rect"])
    changes.append({
        "id":item.attrib.get("ID"),"room":room,
        "old_rect":old,"new_rect":item.attrib["rect"],"dx":dx,"dy":dy
    })

assert len(changes)==20, len(changes)
assert sum(1 for c in changes if c["dy"]==-90)==14
assert sum(1 for c in changes if c["dy"]==-120 and c["dx"]==0)==5
assert sum(1 for c in changes if c["room"]=="QYZ D3 Engineering / Power Z4" and c["dx"]==-200 and c["dy"]==-120)==1

root.set("name","乾元·极 [R61 NAV+PUMP]")
root.set(
    "description",
    root.attrib.get("description","")
    + " | R61: retain R60B targeted horizontal AI navigation repairs and correct D1-D4 descendant small-pump maintenance geometry. "
      "Fourteen pumps move 90px inward, the five D4 pumps move 120px inward, and the D3 Z4 pump moves 120px inward plus 200px left to reach its existing legal Path waypoint. "
      "No prefab values, wiring, hulls, doors, structures, or pump functionality changed."
)

out=ET.tostring(root,encoding="utf-8",xml_declaration=True)
OUTDIR.mkdir(parents=True,exist_ok=True)
DST.write_bytes(gzip.compress(out,9) if gz else out)
(OUTDIR/"filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R61 Runtime" corepackage="false" modversion="R61" gameversion="1.15.38.1">'
    '<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R61.sub" />'
    '</contentpackage>\n',
    encoding="utf-8"
)

vraw=DST.read_bytes()
vroot=ET.fromstring(gzip.decompress(vraw) if vraw[:2]==b"\x1f\x8b" else vraw)
assert vroot.attrib.get("name")=="乾元·极 [R61 NAV+PUMP]"
print("READY_SCRIPT_RESULT",DST)
print("parent_sha256",hashlib.sha256(raw).hexdigest())
print("sha256",hashlib.sha256(DST.read_bytes()).hexdigest())
print("changes",len(changes))
for c in changes:
    print(c)
