#!/usr/bin/env python3
import gzip
import hashlib
import pathlib
import xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).resolve().parents[1]
SRC = BASE / "runtime" / "QYZ_OMEGA_R33_RUNTIME" / "QYZ-OMEGA_RUNTIME_R33.sub"
OUTDIR = BASE / "runtime" / "QYZ_OMEGA_R34_RUNTIME"
OUT = OUTDIR / "QYZ-OMEGA_RUNTIME_R34.sub"

root = ET.fromstring(gzip.open(SRC, "rb").read())
root.set("name", "乾元·极 [R34 RUNTIME]")
desc = root.attrib.get("description", "")
note = "R34: cold-start UPS rewiring for coolant makeup pump and three singularity stabilizers."
if note not in desc:
    root.set("description", (desc + " | " + note).strip(" |"))

items = {e.attrib.get("ID"): e for e in root.iter("Item") if e.attrib.get("ID")}

def conn(item_id, kind, name):
    cp = items[item_id].find("ConnectionPanel")
    if cp is None:
        raise RuntimeError(f"item {item_id} has no ConnectionPanel")
    for c in cp:
        if c.tag == kind and c.attrib.get("name") == name:
            return c
    raise RuntimeError(f"connection not found: {item_id} {kind} {name}")

def move_source(wire_id, old_item, old_output, new_item):
    old = conn(old_item, "output", old_output)
    found = False
    for link in list(old.findall("link")):
        if link.attrib.get("w") == wire_id:
            old.remove(link)
            found = True
    if not found:
        raise RuntimeError(f"old source for wire {wire_id} not found")
    new = conn(new_item, "output", "power_out")
    ET.SubElement(new, "link", {"w": wire_id, "i": "0"})

# 240-flow coolant makeup pump: conventional-domain precharged supercapacitor UPS.
move_source("874", "429", "power", "1463")
# Three singularity stabilizers: one precharged singularity-domain supercapacitor each.
move_source("2256", "2254", "power_out_0", "1465")
move_source("2257", "2254", "power_out_1", "1466")
move_source("2258", "2254", "power_out_2", "1467")

OUTDIR.mkdir(parents=True, exist_ok=True)
xml = ET.tostring(root, encoding="utf-8", xml_declaration=False)
with OUT.open("wb") as f:
    with gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as gz:
        gz.write(xml)

(OUTDIR / "filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R34 Runtime" modversion="1.0.0" corepackage="False" gameversion="1.15.38.1">\n'
    '  <Submarine file="%ModDir%/QYZ-OMEGA_RUNTIME_R34.sub" />\n'
    '</contentpackage>\n',
    encoding="utf-8",
)

print("R34_SHA256=" + hashlib.sha256(OUT.read_bytes()).hexdigest())
