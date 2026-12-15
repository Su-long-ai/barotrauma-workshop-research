from __future__ import annotations
import gzip,hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
SRC=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R64_RUNTIME\QYZ-OMEGA-RUNTIME_R64.sub")
OUT=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R65A_RUNTIME\QYZ-OMEGA-RUNTIME_R65A.sub")
EXPECTED="c5f74448c0df56668badb62c50faae52815299770c80c5a338ba37a2652297e0"
raw=SRC.read_bytes(); assert hashlib.sha256(raw).hexdigest()==EXPECTED
gz=raw[:2]==b"\x1f\x8b"; root=ET.fromstring(gzip.decompress(raw) if gz else raw)
platform=next(e for e in root.iter("Structure") if e.attrib.get("ID")=="2500")
assert platform.attrib.get("identifier")=="platform" and platform.attrib.get("rect")=="1380,408,128,27"
root.remove(platform)
root.set("name","乾元·极 [R65A Z1 CLEARANCE]")
root.set("description",root.attrib.get("description","")+" | R65A causal candidate: remove only collision platform 2500 that exactly spans the Z1 D1-D2 ladder gap. No other geometry, hatch, path, item, wiring or values changed.")
out=ET.tostring(root,encoding="utf-8",xml_declaration=True); OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_bytes(gzip.compress(out,9) if gz else out)
(OUT.parent/"filelist.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n<contentpackage name="QYZ OMEGA R65A Runtime" corepackage="false" modversion="R65A" gameversion="1.15.38.1"><Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R65A.sub" /></contentpackage>\n',encoding="utf-8")
vr=ET.fromstring(gzip.decompress(OUT.read_bytes())); assert all(e.attrib.get("ID")!="2500" for e in vr.iter("Structure"))
print("READY",OUT);print("sha256",hashlib.sha256(OUT.read_bytes()).hexdigest())
