from __future__ import annotations

import copy
import gzip
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

SRC=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R61_RUNTIME\QYZ-OMEGA-RUNTIME_R61.sub")
OUTDIR=Path(r"D:\qyz_r25_server_iso\LocalMods\QYZ_OMEGA_R61J_RUNTIME")
DST=OUTDIR/"QYZ-OMEGA-RUNTIME_R61J.sub"
EXPECTED="07b0c617f1c20e30abb386a47d85e5f116f7bd7289adb5a5b43a45a1e5e3dc6a"

raw=SRC.read_bytes()
assert hashlib.sha256(raw).hexdigest()==EXPECTED
gz=raw[:2]==b"\x1f\x8b"
root=ET.fromstring(gzip.decompress(raw) if gz else raw)
items={e.attrib["ID"]:e for e in root.iter("Item") if e.attrib.get("ID")}
all_ids=[int(e.attrib["ID"]) for e in root.iter() if e.attrib.get("ID","").isdigit()]
new_id=str(max(all_ids)+1)
assert new_id not in items

source=items["1648"]   # D3 Z4 junction on independent 2116 bus
target=items["2217"]   # D5 Z4 downstream distributor whose only feed is via vulnerable 1647
template=items["2255"] # ordinary redwire

def port(item,tag,name):
    for cp in item.findall("ConnectionPanel"):
        for p in cp:
            if p.tag==tag and p.attrib.get("name")==name:
                return p
    raise RuntimeError((item.attrib.get("ID"),tag,name))

sp=port(source,"output","power")
tp=port(target,"input","power_in")
assert len(sp.findall("link"))==2
assert len(tp.findall("link"))==1

wire=copy.deepcopy(template)
wire.set("ID",new_id)
wire.set("rect","3479,8,42,16")
wc=wire.find("Wire")
assert wc is not None
wc.set("nodes","3500;0;3500;-620;3250;-620")
root.append(wire)
ET.SubElement(sp,"link",{"w":new_id,"i":"1"})
ET.SubElement(tp,"link",{"w":new_id,"i":"0"})

# Verify the new wire has exactly the intended two endpoints and no other references.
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
    ("2217","input","power_in","0"),
]),eps
assert int(new_id) > max(all_ids)

root.set("name","乾元·极 [R61J CROSSFEED TEST]")
root.set(
    "description",
    root.attrib.get("description","")
    + " | R61J test: add one redwire cross-feed from D3 Z4 junction 1648 (independent 2116 bus) to D5 Z4 distributor 2217, bypassing the single-point 1647 branch that drops navigation and four pumps under a single junction fault."
)

out=ET.tostring(root,encoding="utf-8",xml_declaration=True)
OUTDIR.mkdir(parents=True,exist_ok=True)
DST.write_bytes(gzip.compress(out,9) if gz else out)
(OUTDIR/"filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R61J Runtime" corepackage="false" modversion="R61J" gameversion="1.15.38.1">'
    '<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R61J.sub" />'
    '</contentpackage>\n',encoding="utf-8"
)
print("READY_SCRIPT_RESULT",DST)
print("parent_sha256",hashlib.sha256(raw).hexdigest())
print("sha256",hashlib.sha256(DST.read_bytes()).hexdigest())
print("new_wire_id",new_id)
print("endpoints",eps)
