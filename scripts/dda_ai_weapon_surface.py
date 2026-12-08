#!/usr/bin/env python3
"""Extract DDA human-AI-compatible weapon/ammunition links from the actual Workshop XML."""
import argparse
import csv
import json
import pathlib
import xml.etree.ElementTree as ET
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
STATIC = ROOT / "projects/latest_unrestricted_cn_2026-12-07/military_industrial/workshop_static_v1/DDA"

def rows(path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def local(tag):
    return tag.rsplit("}", 1)[-1]

def walk(node, stack=()):
    here = stack + (local(node.tag),)
    yield node, here
    for child in list(node):
        yield from walk(child, here)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--package", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    package = pathlib.Path(args.package)
    catalog = rows(STATIC / "ITEM_CATALOG.csv")
    weapons = [r for r in rows(STATIC / "WEAPON_LIKE.csv")
               if "provocativetohumanai" in (r.get("tags") or "").lower().split(";")]

    tag_map = defaultdict(list)
    id_map = {}
    for item in catalog:
        ident = item.get("identifier", "")
        if not ident:
            continue
        id_map[ident.lower()] = item
        for tag in (item.get("tags") or "").split(";"):
            if tag:
                tag_map[tag.lower()].append(ident)

    results = []
    missing_files = []
    for weapon in weapons:
        rel = pathlib.PurePosixPath(weapon["path"])
        xml_path = package.joinpath(*rel.parts)
        if not xml_path.is_file():
            missing_files.append(str(rel))
            results.append({"identifier": weapon["identifier"], "path": str(rel), "xml_found": False})
            continue
        try:
            root = ET.parse(xml_path).getroot()
        except Exception as exc:
            results.append({"identifier": weapon["identifier"], "path": str(rel),
                            "xml_found": True, "xml_error": str(exc)})
            continue

        own = next((n for n in root.iter()
                    if local(n.tag).lower() == "item"
                    and n.attrib.get("identifier", "").lower() == weapon["identifier"].lower()), None)
        if own is None:
            # Some shared XML files have Item roots and some use a different root wrapper.
            own = root

        required = []
        containers = []
        ranged = []
        projectiles = []
        for node, context in walk(own):
            tag = local(node.tag).lower()
            if tag == "requireditem":
                attrs = dict(node.attrib)
                match_key = (attrs.get("tag") or attrs.get("identifier") or "").lower()
                required.append({
                    "context": "/".join(context),
                    "attributes": attrs,
                    "tag_matches": tag_map.get(match_key, [])[:60] if match_key else []
                })
            elif tag == "itemcontainer":
                containers.append({
                    "context": "/".join(context),
                    "attributes": dict(node.attrib),
                    "children": [{"tag": local(x.tag), "attributes": dict(x.attrib)}
                                 for x in list(node)]
                })
            elif tag == "rangedweapon":
                ranged.append({"context": "/".join(context), "attributes": dict(node.attrib)})
            elif tag == "projectile":
                projectiles.append({"context": "/".join(context), "attributes": dict(node.attrib)})

        item_tags = (own.attrib.get("tags") or "").split(";")
        results.append({
            "identifier": weapon["identifier"],
            "path": str(rel),
            "xml_found": True,
            "item_attributes": dict(own.attrib),
            "weapon_category": weapon.get("subcategory"),
            "weapon_tags": weapon.get("tags"),
            "required_items": required,
            "item_containers": containers,
            "ranged_weapon_components": ranged,
            "projectile_components": projectiles,
            "direct_ammo_candidates": sorted({
                ident for entry in required for ident in entry.get("tag_matches", [])
            }),
            "catalog_item_tags": item_tags
        })

    ammo = [r for r in catalog
            if any(t in (r.get("tags") or "").lower().split(";")
                   for t in ("deep_virtualmagazine", "deep_ammo", "deep_ammopackage",
                             "deep_shotgun", "deep_gl", "deep_grenade", "handheldammo"))]
    out = {
        "target_game": "Barotrauma 1.15.34.1",
        "workshop_id": "3159849099",
        "source": "actual Workshop XML + committed DDA item/weapon catalogs",
        "human_ai_compatible_weapon_count": len(weapons),
        "parsed_weapon_count": sum(1 for x in results if x.get("xml_found") and not x.get("xml_error")),
        "missing_weapon_xml": missing_files,
        "weapons": results,
        "ammo_catalog_count": len(ammo),
        "ammo_catalog": [{
            "identifier": x.get("identifier"), "path": x.get("path"),
            "tags": x.get("tags"), "subcategory": x.get("subcategory")
        } for x in ammo]
    }
    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "human_ai_compatible_weapon_count": out["human_ai_compatible_weapon_count"],
        "parsed_weapon_count": out["parsed_weapon_count"],
        "missing_weapon_xml": missing_files,
        "ammo_catalog_count": len(ammo),
        "out": str(out_path)
    }, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
