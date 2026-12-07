#!/usr/bin/env python3
import csv, json, pathlib, argparse, collections

ap = argparse.ArgumentParser()
ap.add_argument("--fleet", required=True)
ap.add_argument("--hostile", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--catalog", action="append", default=[], help="LABEL=ITEM_CATALOG.csv")
ap.add_argument("--override", action="append", default=[], help="LABEL=OVERRIDES.csv")
a = ap.parse_args()

def readcat(p):
    out = collections.defaultdict(list)
    with open(p, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            ident = row.get("identifier")
            if ident:
                out[ident].append(row)
    return dict(out)

def readoverrides(p):
    p = pathlib.Path(p)
    if not p.exists():
        return set()
    out = set()
    with p.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            ident = row.get("target_identifier")
            if ident:
                out.add(ident)
    return out

cats = {}
for spec in a.catalog:
    key, p = spec.split("=", 1)
    cats[key] = readcat(p)

override_targets = {}
for spec in a.override:
    key, p = spec.split("=", 1)
    override_targets[key] = readoverrides(p)

with open(a.hostile, encoding="utf-8") as f:
    h = json.load(f)

href = collections.defaultdict(list)
hostile_loadout_refs = collections.Counter()
for x in h.get("identifiers", []):
    ident = x.get("identifier")
    if not ident:
        continue
    if len(href[ident]) < 8:
        href[ident].append({
            "tag": x.get("tag"),
            "path": x.get("path"),
            "parent_tag": x.get("parent_tag"),
        })
    path = (x.get("path") or "").lower()
    tag = (x.get("tag") or "").lower()
    parent = (x.get("parent_tag") or "").lower()
    if tag == "item" and (
        "npcprefabs/" in path
        or ("characters/" in path and parent == "inventory")
        or "mission" in path
    ):
        hostile_loadout_refs[ident] += 1

hostile = {}
for key, entries in cats.items():
    inter = sorted(set(entries) & set(href))
    loadout_inter = sorted(
        set(entries) & set(hostile_loadout_refs),
        key=lambda ident: (-hostile_loadout_refs[ident], ident),
    )
    ovr = sorted(
        override_targets.get(key, set()) & set(hostile_loadout_refs),
        key=lambda ident: (-hostile_loadout_refs[ident], ident),
    )
    hostile[key] = {
        "all_exact_catalog_reference_count": len(inter),
        "loadout_exact_catalog_reference_count": len(loadout_inter),
        "loadout_exact_catalog_references": [
            {
                "id": ident,
                "loadout_refs": hostile_loadout_refs[ident],
                "catalog_rows": entries[ident][:8],
            }
            for ident in loadout_inter[:100]
        ],
        "loadout_override_target_count": len(ovr),
        "loadout_override_targets": [
            {"id": ident, "loadout_refs": hostile_loadout_refs[ident]}
            for ident in ovr[:100]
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
    overrides = {}

    for key, entries in cats.items():
        hits = sorted(vessel_ids & set(entries))
        if hits:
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

        ovr_hits = sorted(vessel_ids & override_targets.get(key, set()))
        if ovr_hits:
            overrides[key] = ovr_hits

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
        "military_override_target_refs": overrides,
        "generic_hardpoints": hardpoints,
        "retrofit_opportunity": bool(hardpoints),
    })

summary = {
    "hostile_package": h.get("workshop_id"),
    "hostile_unique_loadout_item_ids": len(hostile_loadout_refs),
    "hostile_catalog_loadout_reference_counts": {
        key: value["loadout_exact_catalog_reference_count"] for key, value in hostile.items()
    },
    "hostile_override_loadout_reference_counts": {
        key: value["loadout_override_target_count"] for key, value in hostile.items()
    },
    "fleet_rows": len(fleet),
    "fleet_with_native_military_refs": sum(bool(x["native_military_item_refs"]) for x in fleet),
    "fleet_with_compatibility_surface_refs": sum(bool(x["compatibility_surface_refs"]) for x in fleet),
    "fleet_with_military_override_refs": sum(bool(x["military_override_target_refs"]) for x in fleet),
    "fleet_with_generic_hardpoints": sum(x["retrofit_opportunity"] for x in fleet),
}

out = {
    "summary": summary,
    "hostile_loadout_top": hostile_loadout_refs.most_common(100),
    "hostile": hostile,
    "fleet": fleet,
}
od = pathlib.Path(a.out)
od.mkdir(parents=True, exist_ok=True)
(od / "RESULT.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
)

lines = [
    "# Military cross-route hardening V1",
    "",
    f"- Enhanced Pirates unique loadout item IDs: {summary['hostile_unique_loadout_item_ids']}.",
    f"- Direct new-catalog loadout intersections: {summary['hostile_catalog_loadout_reference_counts']}.",
    f"- Loadout intersections with military Override targets: {summary['hostile_override_loadout_reference_counts']}.",
    f"- Fleet rows: {summary['fleet_rows']}; native military refs: {summary['fleet_with_native_military_refs']}; compatibility-surface refs: {summary['fleet_with_compatibility_surface_refs']}; military Override refs: {summary['fleet_with_military_override_refs']}; generic turret hardpoint retrofit opportunities: {summary['fleet_with_generic_hardpoints']}.",
    "",
    "Interpretation: a VanillaOverrides.xml catalog match is a compatibility surface, not proof that the vessel mounts a package's new weapon. Override-target intersections are reported separately because a vessel/NPC can consume a military mod indirectly while retaining the vanilla identifier. Native package IDs are the strongest evidence of explicit armament adoption.",
    "",
]
for key, v in hostile.items():
    if v["loadout_exact_catalog_reference_count"] or v["loadout_override_target_count"]:
        lines.append(
            f"- hostile {key}: new-catalog={v['loadout_exact_catalog_reference_count']}; "
            f"override-target={v['loadout_override_target_count']}."
        )
lines.append("")
for x in fleet:
    lines.append(
        f"- {x['submarine']} ({x['workshop_id']}): "
        f"native={x['native_military_item_refs'] or 'none'}; "
        f"compat-surface={x['compatibility_surface_refs'] or 'none'}; "
        f"override-target={x['military_override_target_refs'] or 'none'}; "
        f"hardpoints={x['generic_hardpoints'] or 'none'}; "
        f"military_refs={x['military_refs'] or 'none'}."
    )
(od / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
