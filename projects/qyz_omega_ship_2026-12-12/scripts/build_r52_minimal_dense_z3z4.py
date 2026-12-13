#!/usr/bin/env python3
from __future__ import annotations

import gzip
import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[1]
SRC = BASE / "runtime" / "QYZ_OMEGA_R41_RUNTIME" / "QYZ-OMEGA_RUNTIME_R41.sub"
OUTDIR = BASE / "runtime" / "QYZ_OMEGA_R52_MINIMAL_DENSE_RUNTIME"
DST = OUTDIR / "QYZ-OMEGA-RUNTIME-R52-MINIMAL-DENSE.sub"
EVID = BASE / "evidence" / "cloud" / "r51_dense_causal"
EVID.mkdir(parents=True, exist_ok=True)

raw = SRC.read_bytes()
was_gz = raw[:2] == b"\x1f\x8b"
root = ET.fromstring(gzip.decompress(raw) if was_gz else raw)

def byid(ident: int | str):
    s = str(ident)
    return next((e for e in root.iter() if e.attrib.get("ID") == s), None)

def wp(ident: int | str):
    e = byid(ident)
    assert e is not None and e.tag.lower() == "waypoint", (ident, None if e is None else e.tag)
    return e

def links(e):
    return [v for k, v in e.attrib.items() if k.startswith("linkedto")]

def set_links(e, values):
    for k in list(e.attrib):
        if k.startswith("linkedto"):
            del e.attrib[k]
    for i, value in enumerate(values):
        e.set(f"linkedto{i}", str(value))

def replace_link(e, old, new):
    cur = links(e)
    assert str(old) in cur, (e.attrib.get("ID"), old, cur)
    set_links(e, [str(new) if x == str(old) else x for x in cur])

for ident, rect in {
    1211: "2344,640,800,256",
    1213: "3144,640,800,256",
    1840: "3126,616,36,208",
    1293: "3120,640,48,72",
    1294: "3120,412,48,60",
}.items():
    e = byid(ident)
    assert e is not None and e.attrib.get("rect") == rect, (ident, None if e is None else e.attrib)

# Causal A/B testing proved that divider widening is unnecessary.
# Keep structures 1293/1294 untouched and change only the path graph.
left = wp(1864)
center = wp(1889)
right = wp(1865)
assert left.attrib.get("x") == "2744"
assert center.attrib.get("x") == "3144" and center.attrib.get("gap") == "1840"
assert right.attrib.get("x") == "3544"

used = {int(e.attrib["ID"]) for e in root.iter() if e.attrib.get("ID", "").isdigit()}
new_ids = list(range(max(used) + 1, max(used) + 9))
assert len(new_ids) == 8 and not any(byid(i) is not None for i in new_ids)
positions = [
    (2794, 494), (2894, 494), (2994, 494), (3094, 494),
    (3194, 494), (3294, 494), (3394, 494), (3494, 494),
]
for ident, (x, y) in zip(new_ids, positions):
    ET.SubElement(root, "WayPoint", {
        "ID": str(ident), "x": str(x), "y": str(y), "spawn": "Path",
        "IsDisabled": "false", "Layer": "",
    })

center.set("y", "518")
replace_link(left, 1889, new_ids[0])
replace_link(right, 1889, new_ids[-1])
chain = [1864, *new_ids[:4], 1889, *new_ids[4:], 1865]
for idx, ident in enumerate(chain[1:-1], start=1):
    set_links(wp(ident), [chain[idx - 1], chain[idx + 1]])

for a, b in zip(chain, chain[1:]):
    assert str(b) in links(wp(a)), (a, b, links(wp(a)))
    assert str(a) in links(wp(b)), (b, a, links(wp(b)))

def xy(ident):
    e = wp(ident)
    return float(e.attrib["x"]), float(e.attrib["y"])

edge_lengths = []
for a, b in zip(chain, chain[1:]):
    ax, ay = xy(a); bx, by = xy(b)
    edge_lengths.append({"a": a, "b": b, "distance": math.hypot(bx - ax, by - ay)})
assert max(x["distance"] for x in edge_lengths) <= 105.0

assert byid(1293).attrib.get("rect") == "3120,640,48,72"
assert byid(1294).attrib.get("rect") == "3120,412,48,60"

root.set("name", "乾元·极 [R52 MINIMAL DENSE]")
root.set("description", root.attrib.get("description", "") +
         " | R52-MINIMAL-DENSE: Z3-Z4 path density only; original divider geometry retained after causal A/B isolation.")

out_xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
OUTDIR.mkdir(parents=True, exist_ok=True)
DST.write_bytes(gzip.compress(out_xml, 9) if was_gz else out_xml)
(OUTDIR / "filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R52 Minimal Dense Runtime" corepackage="false" '
    'modversion="R52-MINIMAL-DENSE" gameversion="1.15.38.1">'
    '<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME-R52-MINIMAL-DENSE.sub" />'
    '</contentpackage>\n', encoding="utf-8")

report = {
    "candidate": "R52-MINIMAL-DENSE",
    "source_sha256": hashlib.sha256(raw).hexdigest(),
    "output_sha256": hashlib.sha256(DST.read_bytes()).hexdigest(),
    "new_waypoint_ids": new_ids,
    "chain": chain,
    "edge_lengths": edge_lengths,
    "max_edge_length": max(x["distance"] for x in edge_lengths),
    "structure1293_rect": byid(1293).attrib["rect"],
    "structure1294_rect": byid(1294).attrib["rect"],
    "divider_geometry_unchanged": True,
    "static_pass": True,
}
(EVID / "MINIMAL_DENSE_STATIC_RESULT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(report, ensure_ascii=True, indent=2))
