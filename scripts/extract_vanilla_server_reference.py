#!/usr/bin/env python3
"""Extract build-oriented facts from an installed vanilla Barotrauma server.

No .sub binaries or full decompressed XML are emitted. The output is limited to
metadata, entity counts, prefab identifiers and selected system references.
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


def parse_sub(path: pathlib.Path) -> dict | None:
    try:
        raw = path.read_bytes()
        root = ET.fromstring(gzip.decompress(raw))
    except Exception:
        return None
    if root.tag != "Submarine":
        return None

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
    for s in player:
        id_ship_count.update(set(s["all_identifiers"]))

    common_systems = [
        {"identifier": ident, "player_ship_count": count}
        for ident, count in id_ship_count.most_common()
        if any(k in ident.lower() for k in SYSTEM_KEYWORDS)
    ]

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
        "schema": "qyz.vanilla-server-reference.v1",
        "install_dir": install.as_posix(),
        "sub_files_seen": len(sub_files),
        "sub_files_parsed": len(parsed),
        "player_submarines": len(player),
        "observed_gameversions": sorted({x["gameversion"] for x in parsed if x["gameversion"]}),
        "content_packages": package_candidates[:20],
        "common_system_identifiers": common_systems,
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
        "top_system_ids": common_systems[:25],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
