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
    gap_by_id = {int(e.attrib["ID"]): e for e in gaps}
    waypoint_by_id = {int(e.attrib["ID"]): e for e in waypoints}
    waypoint_ids = set(waypoint_by_id)
    spawn_counts = collections.Counter(e.attrib.get("spawn", "Path") for e in waypoints)

    identifiers = collections.Counter(e.attrib.get("identifier", "") for e in items)
    required_counts = {
        "navterminal": 1,
        "reactor1": 1,
        "engine": 2,
        "oxygenerator": 1,
        "vent": 12,
        "loosevent": 1,
        "divingsuitlocker": 4,
        "oxygentankshelf2": 2,
        "suppliescabinet": 3,
        "medcabinet": 2,
        "mediumsteelcabinet": 4,
        "coilgunammoshelf": 6,
        "fabricator": 1,
        "deconstructor": 1,
        "medicalfabricator": 1,
        "battery": 2,
        "pump": 3,
        "smallpump": 6,
        "waterdetector": 6,
        "junctionbox": 4,
        "supercapacitor": 3,
        "coilgun": 6,
        "coilgunloader": 6,
        "coilgunammobox": 6,
        "periscope": 6,
        "doorwbuttons": 15,
        "hatchwbuttons": 7,
        "hatch": 1,
        "dockinghatch": 1,
        "ladder": 8,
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

    oxygen_outlet_ids = {
        int(e.attrib["ID"])
        for e in items
        if e.attrib.get("identifier") in {"vent", "loosevent"}
    }
    loose_vents = [e for e in items if e.attrib.get("identifier") == "loosevent"]
    if not any("hidden" in {x.strip().lower() for x in e.attrib.get("tags", "").split(",") if x.strip()} for e in loose_vents):
        fail(errors, "loosevent exists but no loosevent carries required hidden tag")
    oxygen_items = [e for e in items if e.attrib.get("identifier") == "oxygenerator"]
    for oxygen in oxygen_items:
        linked = [x.strip() for x in oxygen.attrib.get("linked", "").split(",") if x.strip()]
        if len(linked) < 10:
            fail(errors, f"oxygenerator#{oxygen.attrib.get('ID')} links only {len(linked)} oxygen outlets; expected distributed life support")
        resolved = []
        for target in linked:
            if not target.isdigit():
                fail(errors, f"oxygenerator#{oxygen.attrib.get('ID')} has non-integer linked target {target!r}")
                continue
            tid = int(target)
            resolved.append(tid)
            if tid not in oxygen_outlet_ids:
                fail(errors, f"oxygenerator#{oxygen.attrib.get('ID')} links non-vent or missing entity {tid}")
        if len(resolved) != len(set(resolved)):
            fail(errors, f"oxygenerator#{oxygen.attrib.get('ID')} contains duplicate oxygen outlet links")
    if oxygen_items and set().union(*[
        {int(x) for x in oxygen.attrib.get("linked", "").split(",") if x.strip().isdigit()}
        for oxygen in oxygen_items
    ]) != oxygen_outlet_ids:
        fail(errors, "not every QYZ-I vent/loosevent is linked to an oxygen generator")

    wire_refs: collections.Counter[int] = collections.Counter()
    wire_endpoint_ports: dict[int, list[tuple[int, str, str]]] = collections.defaultdict(list)
    for item in items:
        iid = int(item.attrib["ID"])
        ident = item.attrib.get("identifier", "")
        for conn in item.findall("./ConnectionPanel/*"):
            port = conn.attrib.get("name", "")
            for link in conn.findall("link"):
                try:
                    wid = int(link.attrib["w"])
                    end = int(link.attrib["i"])
                except Exception:
                    fail(errors, f"malformed wire link on item {item.attrib.get('ID')}: {link.attrib}")
                    continue
                wire_refs[wid] += 1
                wire_endpoint_ports[wid].append((iid, ident, port))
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

    for item in items:
        ident = item.attrib.get("identifier")
        if ident not in {"doorwbuttons", "hatchwbuttons", "hatch"}:
            continue
        linked = [x.strip() for x in item.attrib.get("linked", "").split(",") if x.strip()]
        if len(linked) != 1:
            fail(errors, f"{ident}#{item.attrib.get('ID')} must link exactly one Gap, got {linked}")
            continue
        try:
            gap_id = int(linked[0])
        except ValueError:
            fail(errors, f"{ident}#{item.attrib.get('ID')} has non-integer linked target {linked[0]!r}")
            continue
        gap = gap_by_id.get(gap_id)
        if gap is None:
            fail(errors, f"{ident}#{item.attrib.get('ID')} links missing Gap {gap_id}")
            continue
        horizontal = gap.attrib.get("horizontal", "").lower()
        expected = "true" if ident == "doorwbuttons" else "false"
        if horizontal != expected:
            fail(errors, f"{ident}#{item.attrib.get('ID')} linked Gap {gap_id} horizontal={horizontal}, expected {expected}")

    # Primary docking topology must match the official wiring contract:
    # nav toggle -> docking toggle, one junction power edge, docking state -> seal hatch.
    def has_wire_edge(a_ident: str, a_port: str, b_ident: str, b_port: str) -> bool:
        for endpoints in wire_endpoint_ports.values():
            aset = {(ident, port) for _, ident, port in endpoints}
            if (a_ident, a_port) in aset and (b_ident, b_port) in aset:
                return True
        return False

    if not has_wire_edge("navterminal", "toggle_docking", "dockinghatch", "toggle"):
        fail(errors, "missing navterminal.toggle_docking -> dockinghatch.toggle wire")
    if not has_wire_edge("junctionbox", "power", "dockinghatch", "power"):
        fail(errors, "missing junctionbox.power <-> dockinghatch.power wire")
    if not has_wire_edge("dockinghatch", "state_out", "hatch", "set_state"):
        fail(errors, "missing dockinghatch.state_out -> docking seal hatch.set_state wire")

    dock_items = [e for e in items if e.attrib.get("identifier") == "dockinghatch"]
    seal_items = [e for e in items if e.attrib.get("identifier") == "hatch"]
    if len(dock_items) != 1 or len(seal_items) != 1:
        fail(errors, f"expected exactly one primary dockinghatch and one plain seal hatch, got {len(dock_items)} / {len(seal_items)}")

    # Every installed coilgun must have one real loader link. Each loader
    # must start with one distinct real coilgun ammo box using the same root
    # Item + ItemContainer.contained relationship observed on official boats.
    loader_ids = {int(e.attrib["ID"]) for e in items if e.attrib.get("identifier") == "coilgunloader"}
    ammo_ids = {int(e.attrib["ID"]) for e in items if e.attrib.get("identifier") == "coilgunammobox"}
    for item in items:
        if item.attrib.get("identifier") != "coilgun":
            continue
        linked = [x.strip() for x in item.attrib.get("linked", "").split(",") if x.strip()]
        if len(linked) != 1 or not linked[0].isdigit() or int(linked[0]) not in loader_ids:
            fail(errors, f"coilgun#{item.attrib.get('ID')} must link exactly one coilgunloader, got {linked}")

    contained_ammo = []
    for loader_id in sorted(loader_ids):
        loader = item_by_id[loader_id]
        containers = loader.findall("ItemContainer")
        if len(containers) != 1:
            fail(errors, f"coilgunloader#{loader_id} must have exactly one ItemContainer override, got {len(containers)}")
            continue
        contained = [x.strip() for x in containers[0].attrib.get("contained", "").split(",") if x.strip()]
        if len(contained) != 1 or not contained[0].isdigit():
            fail(errors, f"coilgunloader#{loader_id} must contain exactly one ammo item, got {contained}")
            continue
        ammo_id = int(contained[0])
        contained_ammo.append(ammo_id)
        ammo = item_by_id.get(ammo_id)
        if ammo_id not in ammo_ids or ammo is None or ammo.attrib.get("identifier") != "coilgunammobox":
            fail(errors, f"coilgunloader#{loader_id} contained target {ammo_id} is not a root coilgunammobox")
    if len(set(contained_ammo)) != len(contained_ammo):
        fail(errors, f"coilgun loaders share ammo entity IDs: {contained_ammo}")

    ladder_ids = {int(e.attrib["ID"]) for e in items if e.attrib.get("identifier") == "ladder"}
    for wp in waypoints:
        for key, value in wp.attrib.items():
            if key.startswith("linkedto"):
                dest = int(value)
                if dest not in waypoint_ids:
                    fail(errors, f"waypoint {wp.attrib['ID']} -> missing waypoint {dest}")
        if "gap" in wp.attrib and int(wp.attrib["gap"]) not in gap_by_id:
            fail(errors, f"waypoint {wp.attrib['ID']} references missing Gap {wp.attrib['gap']}")
        if "ladders" in wp.attrib and int(wp.attrib["ladders"]) not in ladder_ids:
            fail(errors, f"waypoint {wp.attrib['ID']} references missing ladder {wp.attrib['ladders']}")

    # Path graph must be a single connected traversable network. This catches
    # accidental direct links through walls as well as isolated ladder shafts.
    graph = {wid: set() for wid in waypoint_ids}
    for wp in waypoints:
        wid = int(wp.attrib["ID"])
        for key, value in wp.attrib.items():
            if key.startswith("linkedto"):
                graph[wid].add(int(value))
    start_wp = next((int(w.attrib["ID"]) for w in waypoints if w.attrib.get("spawn") == "Human"), None)
    if start_wp is not None:
        seen = {start_wp}
        stack = [start_wp]
        while stack:
            cur = stack.pop()
            for nxt in graph.get(cur, ()):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        path_ids = {int(w.attrib["ID"]) for w in waypoints if w.attrib.get("spawn", "Path") in {"Path", "Human", "Cargo"}}
        missing = sorted(path_ids - seen)
        if missing:
            fail(errors, f"AI waypoint graph disconnected; unreachable waypoint IDs: {missing[:30]}")

    # Every power/signal-bearing core device in the prototype must have a
    # ConnectionPanel if the generator intends it to be wired.
    wired_core = {"navterminal", "reactor1", "engine", "oxygenerator", "fabricator",
                  "deconstructor", "medicalfabricator", "battery", "pump",
                  "smallpump", "junctionbox", "divingsuitlocker", "oxygentankshelf2",
                  "dockinghatch"}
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
