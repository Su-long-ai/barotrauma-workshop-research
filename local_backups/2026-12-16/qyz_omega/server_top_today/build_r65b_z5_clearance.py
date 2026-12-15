from __future__ import annotations
import gzip,hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
SRC=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R64_RUNTIME\QYZ-OMEGA-RUNTIME_R64.sub")
OUT=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R65B_RUNTIME\QYZ-OMEGA-RUNTIME_R65B.sub")
EXPECTED="c5f74448c0df56668badb62c50faae52815299770c80c5a338ba37a2652297e0"
raw=SRC.read_bytes(); assert hashlib.sha256(raw).hexdigest()==EXPECTED
gz=raw[:2]==b"\x1f\x8b"; root=ET.fromstring(gzip.decompress(raw) if gz else raw)
ids={"1309","1311","1312","1314","1315","1317"}
changes=[]
for e in root.iter("Structure"):
    if e.attrib.get("ID") not in ids: continue
    assert e.attrib.get("identifier")=="dlcverticalinsidewall1"
    x,y,w,h=map(float,e.attrib["rect"].split(","))
    old=e.attrib["rect"]
    # Existing body covers x=3920..3968 and intrudes 28px into Z5 gap x=3940..4068.
    # Shift only these six short wall segments 32px left, leaving a 124px clear gap.
    x-=32
    e.attrib["rect"]=",".join(str(int(v)) if v.is_integer() else str(v) for v in (x,y,w,h))
    changes.append((e.attrib["ID"],old,e.attrib["rect"]))
assert len(changes)==6,changes
root.set("name","乾元·极 [R65B Z5 CLEARANCE]")
root.set("description",root.attrib.get("description","")+" | R65B causal candidate: shift only six short Z5 left-side collision wall segments 32px left so they no longer intrude into the three 128px ladder gaps. No hatches, gaps, ladders, paths, devices, wiring or prefab values changed.")
out=ET.tostring(root,encoding="utf-8",xml_declaration=True); OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_bytes(gzip.compress(out,9) if gz else out)
(OUT.parent/"filelist.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n<contentpackage name="QYZ OMEGA R65B Runtime" corepackage="false" modversion="R65B" gameversion="1.15.38.1"><Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R65B.sub" /></contentpackage>\n',encoding="utf-8")
print("READY",OUT);print("sha256",hashlib.sha256(OUT.read_bytes()).hexdigest());print("changes",changes)
