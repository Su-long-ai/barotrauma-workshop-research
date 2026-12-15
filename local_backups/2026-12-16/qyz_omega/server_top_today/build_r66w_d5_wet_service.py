from __future__ import annotations
import gzip,hashlib,pathlib,xml.etree.ElementTree as ET,re

SRC=pathlib.Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R65C_RUNTIME\QYZ-OMEGA-RUNTIME_R65C.sub")
OUTDIR=pathlib.Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R66W_RUNTIME")
DST=OUTDIR/"QYZ-OMEGA-RUNTIME_R66W.sub"
EXPECTED="3559f0f128ffe1e2af71aba7fa0cf42cd30604d24d2d492e13d0bfd1861e4521"
raw=SRC.read_bytes();assert hashlib.sha256(raw).hexdigest()==EXPECTED
gz=raw[:2]==b"\x1f\x8b";root=ET.fromstring(gzip.decompress(raw) if gz else raw)
changed=[]
for h in root.iter():
    if h.tag.lower()=="hull" and re.match(r"^QYZ D5 Ballast / Service Z[1-5]$",h.attrib.get("RoomName","")):
        old=h.attrib.get("IsWetRoom")
        h.set("IsWetRoom","true")
        changed.append((h.attrib.get("ID"),h.attrib.get("RoomName"),old,"true"))
assert len(changed)==5,changed
root.set("name","乾元·极 [R66W D5 WET SERVICE]")
root.set("description",root.attrib.get("description","")+" | R66W causal candidate: mark only the five D5 Ballast / Service hulls as IsWetRoom=true so native AI keeps diving gear while servicing the intentionally semi-flooded ballast/service deck. All R65C geometry, D5 transit cuts, pumps, paths, wiring and prefab values unchanged.")
out=ET.tostring(root,encoding="utf-8",xml_declaration=True)
OUTDIR.mkdir(parents=True,exist_ok=True);DST.write_bytes(gzip.compress(out,9) if gz else out)
(OUTDIR/"filelist.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n<contentpackage name="QYZ OMEGA R66W Runtime" corepackage="false" modversion="R66W" gameversion="1.15.38.1"><Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R66W.sub" /></contentpackage>\n',encoding="utf-8")
vr=ET.fromstring(gzip.decompress(DST.read_bytes()))
wet=[h for h in vr.iter() if h.tag.lower()=="hull" and h.attrib.get("RoomName","").startswith("QYZ D5 Ballast / Service")]
assert len(wet)==5 and all(h.attrib.get("IsWetRoom")=="true" for h in wet)
print("sha256",hashlib.sha256(DST.read_bytes()).hexdigest())
print("bytes",DST.stat().st_size)
print("changed",changed)
