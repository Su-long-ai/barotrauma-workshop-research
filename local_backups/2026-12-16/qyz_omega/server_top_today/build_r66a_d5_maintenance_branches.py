from __future__ import annotations
import gzip,hashlib,pathlib,xml.etree.ElementTree as ET

SRC=pathlib.Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R65C_RUNTIME\QYZ-OMEGA-RUNTIME_R65C.sub")
OUTDIR=pathlib.Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R66A_RUNTIME")
DST=OUTDIR/"QYZ-OMEGA-RUNTIME_R66A.sub"
EXPECTED="3559f0f128ffe1e2af71aba7fa0cf42cd30604d24d2d492e13d0bfd1861e4521"
raw=SRC.read_bytes();assert hashlib.sha256(raw).hexdigest()==EXPECTED
gz=raw[:2]==b"\x1f\x8b";root=ET.fromstring(gzip.decompress(raw) if gz else raw)
wps={e.attrib["ID"]:e for e in root.iter("WayPoint") if e.attrib.get("ID")}

def links(e):
 return [v for k,v in sorted(e.attrib.items(),key=lambda kv:(0,int(kv[0][8:])) if kv[0].startswith("linkedto") and kv[0][8:].isdigit() else (1,kv[0])) if k.startswith("linkedto")]
def setlinks(e,vals):
 for k in list(e.attrib):
  if k.startswith("linkedto"):del e.attrib[k]
 for i,v in enumerate(vals):e.set(f"linkedto{i}",v)

assert "1904" not in links(wps["1884"]) and "1884" not in links(wps["1904"])
assert "1906" not in links(wps["1885"]) and "1885" not in links(wps["1906"])
maxid=max(int(e.attrib["ID"]) for e in root.iter() if e.attrib.get("ID","").isdigit())
assert maxid==2547
specs=[
 ("2548","2394","-512","1884"),
 ("2549","3244","-512","1885"),
]
for nid,x,y,parent in specs:
 assert nid not in wps
 wp=ET.Element("WayPoint",{"ID":nid,"spawn":"Path","x":x,"y":y,"Layer":"","IsDisabled":"false","linkedto0":parent})
 root.append(wp)
 pl=links(wps[parent]);assert nid not in pl;pl.append(nid);setlinks(wps[parent],pl)

root.set("name","乾元·极 [R66A D5 MAINT BRANCH]")
root.set("description",root.attrib.get("description","")+" | R66A: preserve R63 D5 transit cuts and add only two dead-end maintenance Path branches near the isolated D5 Z3/Z4 descendant pumps (IDs 2548/2549 -> 1884/1885). No cross-zone D5 edge is restored; no items, hulls, gaps, wires, doors, or prefab values changed.")
out=ET.tostring(root,encoding="utf-8",xml_declaration=True)
OUTDIR.mkdir(parents=True,exist_ok=True);DST.write_bytes(gzip.compress(out,9) if gz else out)
(OUTDIR/"filelist.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n<contentpackage name="QYZ OMEGA R66A Runtime" corepackage="false" modversion="R66A" gameversion="1.15.38.1"><Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R66A.sub" /></contentpackage>\n',encoding="utf-8")

vr=ET.fromstring(gzip.decompress(DST.read_bytes()))
vw={e.attrib["ID"]:e for e in vr.iter("WayPoint") if e.attrib.get("ID")}
assert vw["2548"].attrib["linkedto0"]=="1884" and "2548" in links(vw["1884"])
assert vw["2549"].attrib["linkedto0"]=="1885" and "2549" in links(vw["1885"])
assert "1904" not in links(vw["1884"]) and "1884" not in links(vw["1904"])
assert "1906" not in links(vw["1885"]) and "1885" not in links(vw["1906"])
print("sha256",hashlib.sha256(DST.read_bytes()).hexdigest())
print("bytes",DST.stat().st_size)
print("new_waypoints",specs)
