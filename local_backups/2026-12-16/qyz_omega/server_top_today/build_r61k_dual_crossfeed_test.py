from __future__ import annotations
import copy,gzip,hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

SRC=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R61J_RUNTIME\QYZ-OMEGA-RUNTIME_R61J.sub")
OUTDIR=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R61K_RUNTIME")
DST=OUTDIR/"QYZ-OMEGA-RUNTIME_R61K.sub"
EXPECTED="3403e80585aaa8de994ac74f2a6db76decdabb081ce07c0d644056c64033df2f"
raw=SRC.read_bytes(); assert hashlib.sha256(raw).hexdigest()==EXPECTED
gz=raw[:2]==b"\x1f\x8b"
root=ET.fromstring(gzip.decompress(raw) if gz else raw)
items={e.attrib["ID"]:e for e in root.iter("Item") if e.attrib.get("ID")}
all_ids=[int(e.attrib["ID"]) for e in root.iter() if e.attrib.get("ID","").isdigit()]
new_id=str(max(all_ids)+1)

source=items["1648"]    # independent D3 Z4 junction
target=items["2201"]    # D4 Z4 downstream distributor behind vulnerable 1645
template=items["2255"]

def port(item,tag,name):
    for cp in item.findall("ConnectionPanel"):
        for p in cp:
            if p.tag==tag and p.attrib.get("name")==name:return p
    raise RuntimeError((item.attrib.get("ID"),tag,name))

sp=port(source,"output","power")
tp=port(target,"input","power_in")
assert any(l.attrib.get("w")=="2546" for l in sp.findall("link"))
assert len(tp.findall("link"))==1 and tp.find("link").attrib.get("w")=="2202"

wire=copy.deepcopy(template)
wire.set("ID",new_id)
wire.set("rect","3479,8,42,16")
wc=wire.find("Wire"); assert wc is not None
wc.set("nodes","3500;0;3500;-340;3650;-340")
root.append(wire)
ET.SubElement(sp,"link",{"w":new_id,"i":"1"})
ET.SubElement(tp,"link",{"w":new_id,"i":"0"})

eps=[]
for item in root.iter("Item"):
    iid=item.attrib.get("ID")
    for cp in item.findall("ConnectionPanel"):
        for p in cp:
            for l in p.findall("link"):
                if l.attrib.get("w")==new_id:
                    eps.append((iid,p.tag,p.attrib.get("name"),l.attrib.get("i")))
assert sorted(eps)==sorted([
    ("1648","output","power","1"),
    ("2201","input","power_in","0")
]),eps
assert int(new_id)>max(all_ids)

root.set("name","乾元·极 [R61K DUAL CROSSFEED TEST]")
root.set("description",root.attrib.get("description","")+" | R61K test: retain R61J nav/pump cross-feed and add one second redwire from junction 1648 power to D4 Z4 distributor 2201 power_in, bypassing junction 1645 single-point engine branch.")

out=ET.tostring(root,encoding="utf-8",xml_declaration=True)
OUTDIR.mkdir(parents=True,exist_ok=True)
DST.write_bytes(gzip.compress(out,9) if gz else out)
(OUTDIR/"filelist.xml").write_text(
'<?xml version="1.0" encoding="utf-8"?>\n'
'<contentpackage name="QYZ OMEGA R61K Runtime" corepackage="false" modversion="R61K" gameversion="1.15.38.1">'
'<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R61K.sub" />'
'</contentpackage>\n',encoding="utf-8")
print("READY_SCRIPT_RESULT",DST)
print("parent_sha256",hashlib.sha256(raw).hexdigest())
print("sha256",hashlib.sha256(DST.read_bytes()).hexdigest())
print("new_wire_id",new_id)
print("endpoints",eps)
