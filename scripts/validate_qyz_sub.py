#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import gzip
import json
import pathlib
import xml.etree.ElementTree as ET


def fail(errors: list[str], msg: str) -> None:
    errors.append(msg)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sub", required=True)
    ap.add_argument("--output")
    args = ap.parse_args()

    raw = pathlib.Path(args.sub).read_bytes()
    root = ET.fromstring(gzip.decompress(raw))
    errors: list[str] = []

    if root.tag != "Submarine":
        fail(errors, f"root tag is {root.tag!r}, expected Submarine")
    if root.attrib.get("tier") != "1":
        fail(errors, f"tier={root.attrib.get('tier')!r}, expected 1")
    if root.attrib.get("class") != "Attack":
        fail(errors, f"class={root.attrib.get('class')!r}, expected Attack")
    version = root.attrib.get("gameversion", "")
    parts = version.split(".")
    if len(parts) != 4 or any((not p.isdigit()) for p in parts):
        fail(errors, f"gameversion={version!r} is not a pure four-part System.Version")

    req = [x.strip() for x in root.attrib.get("requiredcontentpackages", "").split(",") if x.strip()]
    if any(x.lower() != "vanilla" for x in req):
        fail(errors, f"non-vanilla dependency in engineering prototype: {req}")

    entities = [e for e in root if "ID" in e.attrib]
    ids = [int(e.attrib["ID"]) for e in entities]
    dup = [i for i, n in collections.Counter(ids).items() if n > 1]
    if dup:
        fail(errors, f"duplicate entity IDs: {dup[:20]}")
    entity_ids = set(ids)

    items = [e for e in root if e.tag == "Item"]
    hulls = [e for e in root if e.tag == "Hull"]
    gaps = [e for e in root if e.tag == "Gap"]
    waypoints = [e for e in root if e.tag == "WayPoint"]
    structures = [e for e in root if e.tag == "Structure"]
    item_by_id = {int(e.attrib["ID"]): e for e in items}
    waypoint_ids = {int(e.attrib["ID"]) for e in waypoints}
    spawn_counts = collections.Counter(e.attrib.get("spawn", "Path") for e in waypoints)

    identifiers = collections.Counter(e.attrib.get("identifier", "") for e in items)
    required_counts = {
        "navterminal": 1,
        "reactor1": 1,
        "engine": 2,
        "oxygenerator": 1,
        "fabricator": 1,
        "deconstructor": 1,
        "medicalfabricator": 1,
        "battery": 2,
        "pump": 3,
        "smallpump": 4,
        "waterdetector": 4,
        "junctionbox": 3,
    }
    for ident, count in required_counts.items():
        if identifiers[ident] < count:
            fail(errors, f"{ident}: found {identifiers[ident]}, expected >= {count}")

    if not (18 <= len(hulls) <= 28):
        fail(errors, f"hulls={len(hulls)}, expected 18..28")
    if spawn_counts["Human"] < 1:
        fail(errors, "missing Human spawnpoint")
    if spawn_counts["Cargo"] < 1:
        fail(errors, "missing Cargo spawnpoint")
    if len(items) > 1100:
        fail(errors, f"items={len(items)} exceeds QYZ-I budget 1100")
    if len(structures) < 4:
        fail(errors, "outer shell structures missing")

    wire_refs: collections.Counter[int] = collections.Counter()
    for item in items:
        for link in item.findall("./ConnectionPanel/*/link"):
            try:
                wid = int(link.attrib["w"])
                end = int(link.attrib["i"])
            except Exception:
                fail(errors, f"malformed wire link on item {item.attrib.get('ID')}: {link.attrib}")
                continue
            wire_refs[wid] += 1
            target = item_by_id.get(wid)
            if target is None:
                fail(errors, f"wire link references missing item {wid}")
            elif target.find("Wire") is None:
                fail(errors, f"wire link {wid} references non-Wire item")
            if end not in (0, 1):
                fail(errors, f"wire {wid} invalid endpoint index {end}")

    wire_items = {iid for iid, item in item_by_id.items() if item.find("Wire") is not None}
    for wid in sorted(wire_items):
        refs = wire_refs[wid]
        if refs != 2:
            fail(errors, f"wire {wid} referenced {refs} times, expected exactly 2 endpoints")

    for wp in waypoints:
        for key, value in wp.attrib.items():
            if key.startswith("linkedto"):
                dest = int(value)
                if dest not in waypoint_ids:
                    fail(errors, f"waypoint {wp.attrib['ID']} -> missing waypoint {dest}")

    # Every power/signal-bearing core device in the prototype must have a
    # ConnectionPanel if the generator intends it to be wired.
    wired_core = {"navterminal", "reactor1", "engine", "oxygenerator", "fabricator",
                  "deconstructor", "medicalfabricator", "battery", "pump",
                  "smallpump", "junctionbox"}
    for item in items:
        if item.attrib.get("identifier") in wired_core and item.find("ConnectionPanel") is None:
            fail(errors, f"wired core item {item.attrib.get('identifier')}#{item.attrib.get('ID')} has no ConnectionPanel")

    report = {
        "schema": "qyz.sub-static-validation.v1",
        "sub": args.sub,
        "sha256_compressed": __import__("hashlib").sha256(raw).hexdigest(),
        "gameversion": root.attrib.get("gameversion"),
        "requiredcontentpackages": req,
        "counts": {
            "entities": len(entities),
            "items": len(items),
            "structures": len(structures),
            "hulls": len(hulls),
            "gaps": len(gaps),
            "waypoints": len(waypoints),
            "wires": len(wire_items),
            "spawnpoints": dict(spawn_counts),
        },
        "core_identifiers": {k: identifiers[k] for k in required_counts},
        "errors": errors,
        "status": "PASS" if not errors else "FAIL",
    }

    if args.output:
        out = pathlib.Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
