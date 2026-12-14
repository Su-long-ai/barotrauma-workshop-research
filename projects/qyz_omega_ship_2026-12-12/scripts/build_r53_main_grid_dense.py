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
OUTDIR = BASE / "runtime" / "QYZ_OMEGA_R53_MAIN_GRID_DENSE_RUNTIME"
DST = OUTDIR / "QYZ-OMEGA-RUNTIME-R53-MAIN-GRID-DENSE.sub"
EVID = BASE / "evidence" / "cloud" / "r53_main_grid_dense"
EVID.mkdir(parents=True, exist_ok=True)

raw = SRC.read_bytes()
was_gz = raw[:2] == b"\x1f\x8b"
root = ET.fromstring(gzip.decompress(raw) if was_gz else raw)
orig = ET.fromstring(gzip.decompress(raw) if was_gz else raw)

def byid(r, ident):
    return next((e for e in r.iter() if e.attrib.get("ID") == str(ident)), None)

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

hulls = []
for h in root.iter("Hull"):
    x, y, w, hh = map(float, h.attrib["rect"].split(","))
    hulls.append((h, x, y, w, hh))

def hull_at(x, y):
    for h, hx, hy, hw, hh in hulls:
        if hx <= x <= hx + hw and hy - hh <= y <= hy:
            return h
    return None

used = {int(e.attrib["ID"]) for e in root.iter() if e.attrib.get("ID", "").isdigit()}
next_id = max(used) + 1
report = {
    "candidate": "R53-MAIN-GRID-DENSE",
    "source_sha256": hashlib.sha256(raw).hexdigest(),
    "gaps": [],
    "added_waypoints": [],
    "changed_existing": set(),
}

for gap_id in range(1830, 1850):
    gap = byid(root, gap_id)
    assert gap is not None and gap.tag == "Gap" and gap.attrib.get("horizontal") == "true"
    gap_wps = [
        e for e in root.iter("WayPoint")
        if e.attrib.get("gap") == str(gap_id) and e.attrib.get("spawn") == "Path"
    ]
    assert len(gap_wps) == 1, (gap_id, len(gap_wps))
    center = gap_wps[0]
    cx = float(center.attrib["x"])
    side_ids = links(center)
    assert len(side_ids) == 2, (gap_id, side_ids)
    sides = [byid(root, i) for i in side_ids]
    assert all(s is not None and s.tag == "WayPoint" for s in sides)
    left = min(sides, key=lambda e: float(e.attrib["x"]))
    right = max(sides, key=lambda e: float(e.attrib["x"]))
    assert float(left.attrib["x"]) < cx < float(right.attrib["x"])

    left_hull = hull_at(float(left.attrib["x"]), float(left.attrib["y"]))
    right_hull = hull_at(float(right.attrib["x"]), float(right.attrib["y"]))
    assert left_hull is not None and right_hull is not None
    _, ly, _, lhh = map(float, left_hull.attrib["rect"].split(","))
    _, ry, _, rhh = map(float, right_hull.attrib["rect"].split(","))
    row_y = ly - lhh + 110
    assert abs(row_y - (ry - rhh + 110)) < 0.1

    _, gy, _, gh = map(float, gap.attrib["rect"].split(","))
    gap_y = gy - gh + 110

    new_nodes = []
    for x in (cx - 350, cx - 250, cx - 150, cx - 50,
              cx + 50, cx + 150, cx + 250, cx + 350):
        ident = next_id
        next_id += 1
        node = ET.SubElement(root, "WayPoint", {
            "ID": str(ident),
            "x": str(int(x)),
            "y": str(int(row_y)),
            "spawn": "Path",
            "IsDisabled": "false",
            "Layer": "",
        })
        new_nodes.append(node)
        report["added_waypoints"].append(ident)

    center.set("y", str(int(gap_y)))
    report["changed_existing"].add(int(center.attrib["ID"]))
    replace_link(left, center.attrib["ID"], new_nodes[0].attrib["ID"])
    replace_link(right, center.attrib["ID"], new_nodes[-1].attrib["ID"])
    report["changed_existing"].update((int(left.attrib["ID"]), int(right.attrib["ID"])))

    chain = [left, *new_nodes[:4], center, *new_nodes[4:], right]
    for idx, node in enumerate(chain[1:-1], start=1):
        set_links(node, [chain[idx - 1].attrib["ID"], chain[idx + 1].attrib["ID"]])

    edge_lengths = []
    for a, b in zip(chain, chain[1:]):
        ax, ay = float(a.attrib["x"]), float(a.attrib["y"])
        bx, by = float(b.attrib["x"]), float(b.attrib["y"])
        dist = math.hypot(bx - ax, by - ay)
        edge_lengths.append(dist)
        assert b.attrib["ID"] in links(a)
        assert a.attrib["ID"] in links(b)
    assert max(edge_lengths) <= 105.0

    report["gaps"].append({
        "gap": gap_id,
        "gap_waypoint": int(center.attrib["ID"]),
        "left": int(left.attrib["ID"]),
        "right": int(right.attrib["ID"]),
        "row_y": row_y,
        "gap_y": gap_y,
        "new_ids": [int(e.attrib["ID"]) for e in new_nodes],
        "max_edge": max(edge_lengths),
    })

def non_waypoint_signature(r):
    return {
        e.attrib["ID"]: (e.tag, tuple(sorted(e.attrib.items())))
        for e in r.iter()
        if e.attrib.get("ID") and e.tag != "WayPoint"
    }

before_nonwp = non_waypoint_signature(orig)
after_nonwp = non_waypoint_signature(root)
report["non_waypoint_count"] = len(before_nonwp)
report["non_waypoint_diff_ids"] = sorted(
    set(before_nonwp).symmetric_difference(after_nonwp)
    | {i for i in before_nonwp.keys() & after_nonwp.keys() if before_nonwp[i] != after_nonwp[i]}
)
assert not report["non_waypoint_diff_ids"]

def component_sizes(r):
    waypoints = {
        e.attrib["ID"]: e
        for e in r.iter("WayPoint")
        if e.attrib.get("spawn") == "Path"
    }
    adj = {i: set() for i in waypoints}
    for i, e in waypoints.items():
        for j in links(e):
            if j in waypoints:
                adj[i].add(j)
                adj[j].add(i)
    seen = set()
    sizes = []
    for i in adj:
        if i in seen:
            continue
        stack = [i]
        seen.add(i)
        n = 0
        while stack:
            cur = stack.pop()
            n += 1
            for nxt in adj[cur]:
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        sizes.append(n)
    return sorted(sizes, reverse=True)

report["components_before"] = component_sizes(orig)
report["components_after"] = component_sizes(root)
assert len(report["components_before"]) == len(report["components_after"])

report["changed_existing"] = sorted(report["changed_existing"])
report["added_count"] = len(report["added_waypoints"])
report["changed_existing_count"] = len(report["changed_existing"])
report["max_dense_edge"] = max(g["max_edge"] for g in report["gaps"])
report["static_pass"] = True

root.set("name", "乾元·极 [R53 MAIN GRID DENSE]")
root.set(
    "description",
    root.attrib.get("description", "")
    + " | R53-MAIN-GRID-DENSE: vanilla-like dense waypoint corridors across all 20 main-grid inter-zone gaps; geometry unchanged."
)

out_xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
OUTDIR.mkdir(parents=True, exist_ok=True)
DST.write_bytes(gzip.compress(out_xml, 9) if was_gz else out_xml)
(OUTDIR / "filelist.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<contentpackage name="QYZ OMEGA R53 Main Grid Dense Runtime" corepackage="false" '
    'modversion="R53-MAIN-GRID-DENSE" gameversion="1.15.38.1">'
    '<Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME-R53-MAIN-GRID-DENSE.sub" />'
    '</contentpackage>\n',
    encoding="utf-8",
)
report["output_sha256"] = hashlib.sha256(DST.read_bytes()).hexdigest()
(EVID / "STATIC_RESULT.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
print(json.dumps(report, ensure_ascii=True, indent=2))
