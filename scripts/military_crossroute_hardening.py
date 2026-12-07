#!/usr/bin/env python3
import csv, json, pathlib, argparse, collections

ap = argparse.ArgumentParser()
ap.add_argument("--fleet", required=True)
ap.add_argument("--hostile", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--catalog", action="append", default=[], help="LABEL=path")
a = ap.parse_args()

def readcat(p):
    out = collections.defaultdict(list)
    with open(p, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            ident = row.get("identifier")
            if ident:
                out[ident].append(row)
    return dict(out)

cats = {}
for spec in a.catalog:
    key, p = spec.split("=", 1)
    cats[key] = readcat(p)

with open(a.hostile, encoding="utf-8") as f:
    h = json.load(f)

href = collections.defaultdict(list)
for x in h.get("identifiers", []):
    ident = x.get("identifier")
    if ident and len(href[ident]) < 8:
        href[ident].append({
            "tag": x.get("tag"),
            "path": x.get("path"),
            "parent_tag": x.get("parent_tag"),
        })

hostile = {}
for key, entries in cats.items():
    inter = sorted(set(entries) & set(href))
    hostile[key] = {
        "exact_reference_count": len(inter),
        "exact_references": [
            {"id": ident, "uses": href[ident], "catalog_rows": entries[ident][:8]}
            for ident in inter[:100]
        ],
    }

with open(a.fleet, encoding="utf-8-sig", newline="") as f:
    fleet_rows = list(csv.DictReader(f))

fleet = []
for row in fleet_rows:
    weapon_ids = set((row.get("WeaponRelatedIds") or "").split(";")) - {""}
    turret_ids = set((row.get("TurretIds") or "").split(";")) - {""}
    vessel_ids = weapon_ids | turret_ids
    native = {}
    compatibility = {}

    for key, entries in cats.items():
        hits = sorted(vessel_ids & set(entries))
        if not hits:
            continue
        native_hits = []
        compatibility_hits = []
        for ident in hits:
            paths = sorted({x.get("path", "") for x in entries[ident]})
            rec = {"id": ident, "paths": paths}
            normalized_paths = [p.lower().replace("_", "") for p in paths]
            if normalized_paths and all("vanillaoverride" in p for p in normalized_paths):
                compatibility_hits.append(rec)
            else:
                native_hits.append(rec)
        if native_hits:
            native[key] = native_hits
        if compatibility_hits:
            compatibility[key] = compatibility_hits

    hardpoints = sorted(
        x for x in vessel_ids
        if x in {"turrethardpoint", "largeturrethardpoint"}
    )
    fleet.append({
        "workshop_id": row.get("WorkshopId"),
        "package": row.get("PackageName"),
        "submarine": row.get("SubName"),
        "role": row.get("FleetRoleV2") or row.get("Role"),
        "turret_count": row.get("TurretCount"),
        "large_turret_count": row.get("LargeTurretCount"),
        "military_refs": row.get("MilitaryRefs"),
        "native_military_item_refs": native,
        "compatibility_surface_refs": compatibility,
        "generic_hardpoints": hardpoints,
        "retrofit_opportunity": bool(hardpoints),
    })

summary = {
    "hostile_package": h.get("workshop_id"),
    "hostile_exact_military_reference_counts": {
        key: value["exact_reference_count"] for key, value in hostile.items()
    },
    "fleet_rows": len(fleet),
    "fleet_with_native_military_refs": sum(bool(x["native_military_item_refs"]) for x in fleet),
    "fleet_with_compatibility_surface_refs": sum(bool(x["compatibility_surface_refs"]) for x in fleet),
    "fleet_with_generic_hardpoints": sum(x["retrofit_opportunity"] for x in fleet),
}

out = {"summary": summary, "hostile": hostile, "fleet": fleet}
od = pathlib.Path(a.out)
od.mkdir(parents=True, exist_ok=True)
(od / "RESULT.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
)

lines = [
    "# Military cross-route hardening V1",
    "",
    f"- Enhanced Pirates exact military-item references: {summary['hostile_exact_military_reference_counts']}.",
    f"- Fleet rows: {summary['fleet_rows']}; native military refs: {summary['fleet_with_native_military_refs']}; compatibility-surface refs: {summary['fleet_with_compatibility_surface_refs']}; generic turret hardpoint retrofit opportunities: {summary['fleet_with_generic_hardpoints']}.",
    "",
    "Interpretation: a VanillaOverrides.xml match is a compatibility surface: the military package touches a vanilla loader/rack already present on the vessel. It is not proof that the vessel mounts the package's new weapon. Native package IDs are reported separately. Zero hostile exact reference is not a runtime conflict; it means the hostile package does not statically name the audited player-military identifiers.",
    "",
]
for x in fleet:
    lines.append(
        f"- {x['submarine']} ({x['workshop_id']}): "
        f"native={x['native_military_item_refs'] or 'none'}; "
        f"compat-surface={x['compatibility_surface_refs'] or 'none'}; "
        f"hardpoints={x['generic_hardpoints'] or 'none'}; "
        f"military_refs={x['military_refs'] or 'none'}."
    )
(od / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
