#!/usr/bin/env python3
"""Extract build-oriented facts from an installed vanilla Barotrauma server.

No .sub binaries or complete decompressed XML are emitted. The output keeps
metadata, counts, prefab identifiers, component->prefab mappings and a few
small serialization samples required to build a new submarine from scratch.
"""
from __future__ import annotations

import argparse
import collections
import gzip
import hashlib
import json
import pathlib
import xml.etree.ElementTree as ET


SYSTEM_KEYWORDS = (
    "navigation", "steering", "sonar", "reactor", "engine", "pump",
    "oxygen", "junction", "battery", "supercapacitor", "docking",
    "fabricator", "deconstructor", "medical", "turret", "coilgun",
    "railgun", "flak", "pulse", "chaingun", "depthcharge", "door",
    "hatch", "waterdetector", "loader", "ammo", "periscope", "relay",
)
BUILD_COMPONENTS = {
    "Steering", "Sonar", "Reactor", "Engine", "Propulsion", "Pump",
    "OxygenGenerator", "PowerContainer", "PowerTransfer", "PowerDistributor",
    "DockingPort", "Door", "Ladder", "Turret", "Controller", "ItemContainer",
    "Fabricator", "Deconstructor", "MedicalFabricator", "ConnectionPanel",
    "Wire", "Vent", "WaterDetector", "OxygenDetector", "RelayComponent",
}
SAMPLE_COMPONENTS = {
    "Steering", "Sonar", "Reactor", "Engine", "Pump", "OxygenGenerator",
    "PowerContainer", "PowerTransfer", "DockingPort", "Door", "Ladder", "Turret",
    "ItemContainer", "Fabricator", "Deconstructor", "ConnectionPanel", "Wire",
}
DROP_ITEM_ATTRS = {
    "rect", "position", "pos", "rotation", "spritedepth", "spritecolor",
    "inventoryiconcolor", "condition", "conditionpercentage",
}


def _safe_attrs(attrs: dict[str, str], *, drop_layout: bool = True) -> dict[str, str]:
    result = {}
    for key, value in attrs.items():
        if drop_layout and key.lower() in DROP_ITEM_ATTRS:
            continue
        if len(value) > 300:
            result[key] = f"<omitted:{len(value)} chars>"
        else:
            result[key] = value
    return result


def _sample_item(item: ET.Element) -> dict:
    children = []
    for child in list(item):
        if child.tag not in SAMPLE_COMPONENTS:
            continue
        entry = {
            "tag": child.tag,
            "attributes": _safe_attrs(child.attrib, drop_layout=False),
        }
        if child.tag == "ConnectionPanel":
            entry["connections"] = [
                {
                    "tag": c.tag,
                    "attributes": _safe_attrs(c.attrib, drop_layout=False),
                    "links": [
                        {"tag": gc.tag, "attributes": _safe_attrs(gc.attrib, drop_layout=False)}
                        for gc in list(c)[:10]
                    ],
                }
                for c in list(child)[:30]
            ]
        elif child.tag == "Wire":
            entry["nodes"] = [
                {"tag": c.tag, "attributes": _safe_attrs(c.attrib, drop_layout=False)}
                for c in list(child)[:30]
            ]
        children.append(entry)
    return {
        "identifier": item.attrib.get("identifier", ""),
        "rect": item.attrib.get("rect"),
        "attributes_without_layout": _safe_attrs(item.attrib),
        "component_tags": [c.tag for c in list(item)],
        "selected_components": children,
    }


def parse_sub(path: pathlib.Path) -> dict | None:
    try:
        raw = path.read_bytes()
        root = ET.fromstring(gzip.decompress(raw))
    except Exception:
        return None
    if root.tag != "Submarine":
        return None

    by_id = {e.attrib.get("ID"): e for e in root if e.attrib.get("ID")}
    counts = collections.Counter(e.tag for e in root.iter())
    identifiers = collections.Counter(
        e.attrib["identifier"]
        for e in root.iter()
        if e.tag in {"Item", "Structure"} and e.attrib.get("identifier")
    )
    system_ids = sorted(
        i for i in identifiers
        if any(k in i.lower() for k in SYSTEM_KEYWORDS)
    )

    component_to_ids: dict[str, set[str]] = collections.defaultdict(set)
    structure_ids = collections.Counter()
    build_samples: dict[str, list[dict]] = collections.defaultdict(list)

    # Resolve saved wire IDs back to item/port endpoints so docking and other
    # control topologies can be learned without retaining full official layouts.
    wire_endpoints: dict[str, list[dict]] = collections.defaultdict(list)
    for item in root.findall("Item"):
        iid = item.attrib.get("ID")
        ident = item.attrib.get("identifier")
        panel = item.find("ConnectionPanel")
        if panel is None:
            continue
        for conn in list(panel):
            port = conn.attrib.get("name")
            if not port:
                continue
            for link in conn.findall("link"):
                wid = link.attrib.get("w")
                if wid:
                    wire_endpoints[wid].append({
                        "item_id": iid,
                        "identifier": ident,
                        "port": port,
                        "endpoint": link.attrib.get("i"),
                    })

    for elem in root:
        if elem.tag == "Structure" and elem.attrib.get("identifier"):
            structure_ids[elem.attrib["identifier"]] += 1
        if elem.tag != "Item":
            continue
        ident = elem.attrib.get("identifier", "")
        child_tags = {c.tag for c in list(elem)}
        for tag in child_tags & BUILD_COMPONENTS:
            if ident:
                component_to_ids[tag].add(ident)
            if tag in SAMPLE_COMPONENTS and len(build_samples[tag]) < 2:
                sample = _sample_item(elem)
                linked_ids = [x.strip() for x in elem.attrib.get("linked", "").split(",") if x.strip()]
                sample["linked_targets"] = [
                    {
                        "id": lid,
                        "tag": by_id[lid].tag if lid in by_id else None,
                        "identifier": by_id[lid].attrib.get("identifier") if lid in by_id else None,
                        "rect": by_id[lid].attrib.get("rect") if lid in by_id else None,
                        "horizontal": by_id[lid].attrib.get("horizontal") if lid in by_id else None,
                    }
                    for lid in linked_ids
                ]
                # For each saved connection-panel link, retain only the small
                # resolved peer endpoint tuple, not the official full wiring graph.
                peer_edges = []
                panel = elem.find("ConnectionPanel")
                if panel is not None:
                    for conn in list(panel):
                        port = conn.attrib.get("name")
                        if not port:
                            continue
                        for link in conn.findall("link"):
                            wid = link.attrib.get("w")
                            if not wid:
                                continue
                            peers = [
                                ep for ep in wire_endpoints.get(wid, [])
                                if ep["item_id"] != elem.attrib.get("ID")
                            ]
                            peer_edges.append({"port": port, "wire_id": wid, "peers": peers})
                sample["resolved_connection_peers"] = peer_edges
                build_samples[tag].append(sample)

    loader_inventory_samples = []
    for item in root.findall("Item"):
        if item.attrib.get("identifier") not in {"coilgunloader", "chaingunloader", "pulselaserloader", "railgunloadersmall"}:
            continue
        nested = []
        for child in item:
            if child.tag not in {"ItemContainer", "Inventory"}:
                continue
            entry = {"tag": child.tag, "attributes": _safe_attrs(child.attrib, drop_layout=False), "children": []}
            contained_ids = [x.strip() for x in child.attrib.get("contained", "").split(",") if x.strip()]
            entry["contained_targets"] = [
                {
                    "id": cid,
                    "tag": by_id[cid].tag if cid in by_id else None,
                    "identifier": by_id[cid].attrib.get("identifier") if cid in by_id else None,
                    "attributes": _safe_attrs(by_id[cid].attrib) if cid in by_id else None,
                }
                for cid in contained_ids[:20]
            ]
            for gc in list(child)[:20]:
                entry["children"].append({
                    "tag": gc.tag,
                    "identifier": gc.attrib.get("identifier"),
                    "attributes": _safe_attrs(gc.attrib, drop_layout=False),
                })
            nested.append(entry)
        loader_inventory_samples.append({
            "identifier": item.attrib.get("identifier"),
            "id": item.attrib.get("ID"),
            "nested": nested,
        })
        if len(loader_inventory_samples) >= 8:
            break

    waypoint_link_samples = []
    for wp in root.findall("WayPoint"):
        if wp.attrib.get("gap") or wp.attrib.get("ladders"):
            waypoint_link_samples.append({
                "attributes": dict(wp.attrib),
                "gap_target": (
                    {
                        "tag": by_id[wp.attrib["gap"]].tag,
                        "rect": by_id[wp.attrib["gap"]].attrib.get("rect"),
                        "horizontal": by_id[wp.attrib["gap"]].attrib.get("horizontal"),
                    }
                    if wp.attrib.get("gap") in by_id else None
                ),
                "ladder_target": (
                    {
                        "tag": by_id[wp.attrib["ladders"]].tag,
                        "identifier": by_id[wp.attrib["ladders"]].attrib.get("identifier"),
                        "rect": by_id[wp.attrib["ladders"]].attrib.get("rect"),
                    }
                    if wp.attrib.get("ladders") in by_id else None
                ),
            })
            if len(waypoint_link_samples) >= 12:
                break

    return {
        "path": path.as_posix(),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "name": root.attrib.get("name", path.stem),
        "type": root.attrib.get("type", ""),
        "class": root.attrib.get("class", ""),
        "tier": root.attrib.get("tier", ""),
        "gameversion": root.attrib.get("gameversion", ""),
        "dimensions": root.attrib.get("dimensions", ""),
        "crew_min": root.attrib.get("recommendedcrewsizemin", ""),
        "crew_max": root.attrib.get("recommendedcrewsizemax", ""),
        "required_content_packages": [
            x.strip()
            for x in root.attrib.get("requiredcontentpackages", "").split(",")
            if x.strip()
        ],
        "counts": dict(sorted(counts.items())),
        "system_identifiers": system_ids,
        "all_identifiers": sorted(identifiers),
        "structure_identifiers": dict(structure_ids.most_common()),
        "component_prefab_identifiers": {
            k: sorted(v) for k, v in sorted(component_to_ids.items())
        },
        "build_serialization_samples": dict(build_samples),
        "waypoint_link_samples": waypoint_link_samples,
        "loader_inventory_samples": loader_inventory_samples,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--install-dir", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    install = pathlib.Path(args.install_dir)
    sub_files = sorted(install.rglob("*.sub"))
    parsed = [x for p in sub_files if (x := parse_sub(p)) is not None]
    player = [x for x in parsed if x["type"].lower() == "player"]

    id_ship_count: collections.Counter[str] = collections.Counter()
    component_ship_count: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    structure_ship_count: collections.Counter[str] = collections.Counter()
    for s in player:
        id_ship_count.update(set(s["all_identifiers"]))
        structure_ship_count.update(set(s["structure_identifiers"]))
        for component, ids in s["component_prefab_identifiers"].items():
            component_ship_count[component].update(set(ids))

    common_systems = [
        {"identifier": ident, "player_ship_count": count}
        for ident, count in id_ship_count.most_common()
        if any(k in ident.lower() for k in SYSTEM_KEYWORDS)
    ]
    component_map = {
        component: [
            {"identifier": ident, "player_ship_count": count}
            for ident, count in counter.most_common()
        ]
        for component, counter in sorted(component_ship_count.items())
    }

    package_candidates = []
    for p in sorted(install.rglob("*.xml")):
        low = p.name.lower()
        if "vanilla" not in low and "contentpackage" not in p.as_posix().lower():
            continue
        try:
            root = ET.parse(p).getroot()
        except Exception:
            continue
        if root.tag.lower() == "contentpackage":
            package_candidates.append({
                "path": p.as_posix(),
                "attributes": dict(root.attrib),
            })

    payload = {
        "schema": "qyz.vanilla-server-reference.v2",
        "install_dir": install.as_posix(),
        "sub_files_seen": len(sub_files),
        "sub_files_parsed": len(parsed),
        "player_submarines": len(player),
        "observed_gameversions": sorted({x["gameversion"] for x in parsed if x["gameversion"]}),
        "content_packages": package_candidates[:20],
        "common_system_identifiers": common_systems,
        "component_prefab_identifiers": component_map,
        "common_structure_identifiers": [
            {"identifier": ident, "player_ship_count": count}
            for ident, count in structure_ship_count.most_common()
        ],
        "player_ship_summaries": [
            {k: v for k, v in x.items() if k != "all_identifiers"}
            for x in player
        ],
    }

    out = pathlib.Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "output": str(out),
        "sub_files": len(sub_files),
        "parsed": len(parsed),
        "player": len(player),
        "versions": payload["observed_gameversions"],
        "steering_prefabs": component_map.get("Steering", [])[:10],
        "sonar_prefabs": component_map.get("Sonar", [])[:10],
        "reactor_prefabs": component_map.get("Reactor", [])[:10],
        "engine_prefabs": component_map.get("Engine", [])[:10],
        "door_prefabs": component_map.get("Door", [])[:20],
        "ladder_prefabs": component_map.get("Ladder", [])[:20],
        "docking_prefabs": component_map.get("DockingPort", [])[:20],
        "container_prefabs": component_map.get("ItemContainer", [])[:40],
        "top_structures": payload["common_structure_identifiers"][:20],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
