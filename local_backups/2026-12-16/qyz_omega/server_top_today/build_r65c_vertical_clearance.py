from __future__ import annotations
import gzip,hashlib,pathlib,xml.etree.ElementTree as ET

SRC=pathlib.Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R64_RUNTIME\QYZ-OMEGA-RUNTIME_R64.sub")
OUT=pathlib.Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R65C_RUNTIME")
DST=OUT/"QYZ-OMEGA-RUNTIME_R65C.sub"
EXPECTED="c5f74448c0df56668badb62c50faae52815299770c80c5a338ba37a2652297e0"
raw=SRC.read_bytes(); assert hashlib.sha256(raw).hexdigest()==EXPECTED
gz=raw[:2]==b"\x1f\x8b"; root=ET.fromstring(gzip.decompress(raw) if gz else raw)

# R65A: remove exactly platform 2500.
targets=[e for e in list(root) if e.tag=="Structure" and e.attrib.get("ID")=="2500"]
assert len(targets)==1 and targets[0].attrib.get("identifier")=="platform"
root.remove(targets[0])

# R65B: shift only the six Z5 short wall segments 32 px left.
ids={"1309","1311","1312","1314","1315","1317"}
seen=set()
for e in root.iter("Structure"):
    if e.attrib.get("ID") in ids:
        x,y,w,h=map(float,e.attrib["rect"].split(","))
        assert int(x)==3920 and int(w)==48
        e.attrib["rect"]=f"{int(x-32)},{int(y)},{int(w)},{int(h)}"
        seen.add(e.attrib["ID"])
assert seen==ids

root.set("name","乾元·极 [R65C Z1+Z5 CLEARANCE]")
root.set("description",root.attrib.get("description","")+" | R65C composition candidate: combine only the causally isolated R65A Z1 platform-2500 removal and R65B six-segment Z5 32px clearance shift. No other items, paths, hatches, wiring or prefab values changed.")
out=ET.tostring(root,encoding="utf-8",xml_declaration=True)
OUT.mkdir(parents=True,exist_ok=True); DST.write_bytes(gzip.compress(out,9) if gz else out)
(OUT/"filelist.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n<contentpackage name="QYZ OMEGA R65C Runtime" corepackage="false" modversion="R65C" gameversion="1.15.38.1"><Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R65C.sub" /></contentpackage>\n',encoding="utf-8")
print("sha256",hashlib.sha256(DST.read_bytes()).hexdigest())
print("bytes",DST.stat().st_size)
print("changes",1+len(ids))
