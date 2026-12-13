#!/usr/bin/env python3
from __future__ import annotations

import gzip
import hashlib
from collections import Counter
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[1]
SRC = BASE / "runtime" / "QYZ_OMEGA_R41_RUNTIME" / "QYZ-OMEGA_RUNTIME_R41.sub"
OUTDIR = BASE / "runtime" / "QYZ_OMEGA_R51_CLOUD_RUNTIME"
DST = OUTDIR / "QYZ-OMEGA-RUNTIME-R51-CLOUD.sub"
EVID = BASE / "evidence" / "cloud" / "r51_cloud_hypothesis"
EVID.mkdir(parents=True, exist_ok=True)

raw = SRC.read_bytes()
was_gz = raw[:2] == b"\x1f\x8b"
xml = gzip.decompress(raw) if was_gz else raw
root = ET.fromstring(xml)
source_id_counts = Counter(e.attrib["ID"] for e in root.iter() if "ID" in e.attrib)
source_duplicate_ids = {k: v for k, v in source_id_counts.items() if v > 1}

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
    cur = [str(new) if x == str(old) else x for x in cur]
    dedup = []
    for x in cur:
        if x not in dedup:
            dedup.append(x)
    set_links(e, dedup)

# Exact geometry shared by the cloud R41 base and the later local R45-R50 investigation.
for ident, rect in {
    1211: "2344,640,800,256",
    1213: "3144,640,800,256",
    1840: "3126,616,36,208",
}.items():
    e = byid(ident)
    assert e is not None and e.attrib.get("rect") == rect, (ident, None if e is None else e.attrib)

gap = byid(1840)
assert gap is not None and gap.tag == "Gap"
assert gap.attrib.get("horizontal") == "true"

# R50 physical-clearance hypothesis: make the real divider opening exactly match gap1840 y=408..616.
s1293 = byid(1293)
s1294 = byid(1294)
assert s1293 is not None and s1293.attrib.get("rect") == "3120,640,48,72"
assert s1294 is not None and s1294.attrib.get("rect") == "3120,412,48,60"
s1293.set("rect", "3120,640,48,24")   # lower edge = 616
s1294.set("rect", "3120,408,48,56")   # upper edge = 408

# R51 path-density hypothesis. R41 already uses IDs 2461+, so allocate above the true global max.
used = []
for e in root.iter():
    try:
        used.append(int(e.attrib["ID"]))
    except (KeyError, ValueError):
        pass
start = max(used) + 1
new_ids = list(range(start, start + 8))
assert not any(byid(i) is not None for i in new_ids)

left_junction = wp(1864)
right_junction = wp(1865)
center = wp(1889)
assert left_junction.attrib.get("x") == "2744"
assert right_junction.attrib.get("x") == "3544"
assert center.attrib.get("x") == "3144"
assert center.attrib.get("gap") == "1840"

# Vanilla generator: D1 hull bottom=384, WayPointHeightFromFloor=110 -> y=494.
# Horizontal gap center: gap bottom=408 + 110 -> y=518.
center.set("y", "518")
positions = [
    (2794, 494), (2894, 494), (2994, 494), (3094, 494),
    (3194, 494), (3294, 494), (3394, 494), (3494, 494),
]
for ident, (x, y) in zip(new_ids, positions):
    ET.SubElement(root, "WayPoint", {
        "ID": str(ident),
        "x": str(x),
        "y": str(y),
        "spawn": "Path",
        "IsDisabled": "false",
        "Layer": "",
    })

replace_link(left_junction, 1889, new_ids[0])
replace_link(right_junction, 1889, new_ids[-1])

chain = [1864, *new_ids[:4], 1889, *new_ids[4:], 1865]
for a, b in zip(chain[1:-1], chain[2:]):
    pass

# Internal chain nodes get exactly their two neighbors. Junctions retain all non-target links.
for idx, ident in enumerate(chain[1:-1], start=1):
    set_links(wp(ident), [chain[idx - 1], chain[idx + 1]])

# Validate reciprocal links on every touched edge.
for a, b in zip(chain, chain[1:]):
    assert str(b) in links(wp(a)), (a, b, links(wp(a)))
    assert str(a) in links(wp(b)), (b, a, links(wp(b)))

# R41 legitimately contains a small set of pre-existing low-ID duplicates.
# The gate is therefore: R51 must introduce no additional collisions, and each
# freshly allocated waypoint ID must occur exactly once.
output_id_counts = Counter(e.attrib["ID"] for e in root.iter() if "ID" in e.attrib)
for ident, count in source_id_counts.items():
    assert output_id_counts[ident] == count, (ident, count, output_id_counts[ident])
for ident in new_ids:
    assert output_id_counts[str(ident)] == 1, (ident, output_id_counts[str(ident)])

def xy(ident):
    e = wp(ident)
    return float(e.attrib["x"]), float(e.attrib["y"])

edge_lengths = []
for a, b in zip(chain, chain[1:]):
    ax, ay = xy(a); bx, by = xy(b)
    edge_lengths.append({"a": a, "b": b, "distance": math.hypot(bx-ax, by-ay)})
assert max(x["distance"] for x in edge_lengths) <= 105.0, edge_lengths

root.set("name", "乾元·极 [R51 CLOUD HYPOTHESIS]")
root.set(
    "description",
    root.attrib.get("description", "") +
    " | R51-CLOUD: R50-equivalent 208px D1 Z3-Z4 divider clearance plus "
    "vanilla-like ~100px waypoint density around gap1840. Cloud hypothesis derived "
    "from R41; intentionally uses fresh IDs to avoid R41 equipment collisions."
)

out_xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
OUTDIR.mkdir(parents=True, exist_ok=True)
DST.write_bytes(gzip.compress(out_xml, 9) if was_gz else out_xml)
(OUTDIR / "filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R51 Cloud Runtime" corepackage="false" '
    'modversion="R51-CLOUD" gameversion="1.15.38.1">'
    '<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME-R51-CLOUD.sub" />'
    '</contentpackage>\n',
    encoding="utf-8",
)

report = {
    "candidate": "R51-CLOUD-HYPOTHESIS",
    "source": str(SRC.relative_to(BASE)).replace("\\", "/"),
    "source_sha256": hashlib.sha256(raw).hexdigest(),
    "output_sha256": hashlib.sha256(DST.read_bytes()).hexdigest(),
    "source_global_max_id": max(used),
    "new_waypoint_ids": new_ids,
    "gap1840_rect": gap.attrib["rect"],
    "structure1293_rect": s1293.attrib["rect"],
    "structure1294_rect": s1294.attrib["rect"],
    "physical_opening_px": 208,
    "human_main_capsule_extent_px_reference": 170,
    "clearance_margin_px": 38,
    "chain": chain,
    "edge_lengths": edge_lengths,
    "max_edge_length": max(x["distance"] for x in edge_lengths),
    "center": dict(center.attrib),
    "left_junction_links": links(left_junction),
    "right_junction_links": links(right_junction),
    "preexisting_duplicate_ids": source_duplicate_ids,
    "new_id_collision_free": True,
    "static_pass": True,
}
(EVID / "STATIC_RESULT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(report, ensure_ascii=True, indent=2))
