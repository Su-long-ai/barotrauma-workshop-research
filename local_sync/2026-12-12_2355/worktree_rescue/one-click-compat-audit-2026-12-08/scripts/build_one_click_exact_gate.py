import pathlib, xml.etree.ElementTree as ET, json, hashlib, collections, re, datetime

ROOT = pathlib.Path(__file__).resolve().parents[1]
RELEASE = ROOT / "release" / "steam-ready-v1"
CACHE = pathlib.Path(r"D:\steam\steamapps\workshop\content\602960")
OUT = ROOT / "projects" / "one_click_exact_audit_2026-12-08"
PROFILE = RELEASE / "profiles" / "QYZ_ONE_CLICK_MAIN_V1.xml"
TARGET_GAME = "1.15.34.1"

def tn(tag):
    return str(tag).split("}")[-1]

def parse_ids(raw):
    return re.findall(r"(?<!\d)\d{9,10}(?!\d)", raw or "")

def parse_appids(raw):
    return re.findall(r"(?<!\d)\d{3,10}(?!\d)", raw or "")

def semantic_hash(root):
    payload = {
        "root": {"tag": tn(root.tag), "attrs": sorted(root.attrib.items())},
        "entries": [{"tag": tn(e.tag), "attrs": sorted(e.attrib.items())} for e in list(root)]
    }
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()

def load_npcset(path, identifier):
    root = ET.parse(path).getroot()
    node = next(x for x in root.iter()
                if tn(x.tag).lower() == "npcset" and x.attrib.get("identifier") == identifier)
    return {x.attrib.get("identifier") for x in node.iter()
            if tn(x.tag).lower() == "npc" and x.attrib.get("identifier")}

profile_raw = PROFILE.read_bytes()
profile = ET.fromstring(profile_raw)
workshop = [e.attrib["id"] for e in profile if tn(e.tag) == "Workshop"]
local_names = [e.attrib["name"] for e in profile if tn(e.tag) == "Local"]
workshop_set = set(workshop)
audit = json.loads((OUT / "CROSSROUTE_CONTENT_AUDIT_V1.json").read_text(encoding="utf-8"))
kind_counts = collections.Counter(x.get("kind", "?") for x in audit.get("findings", []))
smoke_path = OUT / "INSTALLER_SMOKE_V1.json"
installer_smoke = json.loads(smoke_path.read_text(encoding="utf-8")) if smoke_path.exists() else {"status": "NOT_RUN"}

# Parse every active Workshop filelist directly; do not infer closure from collection membership.
workshop_dependencies = []
steam_app_dependencies = []
package_meta = []
missing_workshop_required = []
missing_downloads = []
for wid in workshop:
    folder = CACHE / wid
    fl = folder / "filelist.xml"
    if not fl.exists():
        missing_downloads.append(wid)
        continue
    root = ET.parse(fl).getroot()
    package_meta.append({
        "id": wid,
        "name": root.attrib.get("name", ""),
        "gameversion": root.attrib.get("gameversion", ""),
        "modversion": root.attrib.get("modversion", "")
    })
    for dep in root.iter():
        if tn(dep.tag).lower() != "dependency":
            continue
        optional = dep.attrib.get("isoptional", "False").lower() == "true"
        for dep_id in parse_ids(dep.attrib.get("ids", "")):
            row = {
                "owner": wid, "dependency": dep_id, "optional": optional,
                "order": dep.attrib.get("order", "None"), "in_profile": dep_id in workshop_set
            }
            workshop_dependencies.append(row)
            if not optional and dep_id not in workshop_set:
                missing_workshop_required.append(row)
        for app_id in parse_appids(dep.attrib.get("SteamAppIds", "") or dep.attrib.get("steamappids", "")):
            steam_app_dependencies.append({
                "owner": wid, "steam_app_id": app_id, "optional": optional,
                "order": dep.attrib.get("order", "None"),
                "selected_in_profile": False
            })

# Resolve local support packages from the exact release payload first, then route source folders.
local_roots = [
    RELEASE / "workshop_packages",
    ROOT / "projects" / "latest_unrestricted_cn_2026-12-07" / "local_support",
    ROOT / "global_compat" / "generated_support"
]
local_map = {}
local_parse_errors = []
for base in local_roots:
    if not base.exists():
        continue
    for fl in base.glob("*/filelist.xml"):
        try:
            pkg = ET.parse(fl).getroot()
            name = pkg.attrib.get("name", "").strip().lower()
            if name:
                local_map[name] = (pkg, fl)
        except Exception as exc:
            local_parse_errors.append({"path": str(fl), "error": repr(exc)})

missing_local = []
local_dependencies = []
missing_local_required = []
for name in local_names:
    pair = local_map.get(name.lower())
    if not pair:
        missing_local.append(name)
        continue
    pkg, fl = pair
    for dep in pkg.iter():
        if tn(dep.tag).lower() != "dependency":
            continue
        optional = dep.attrib.get("isoptional", "False").lower() == "true"
        for dep_id in parse_ids(dep.attrib.get("ids", "")):
            row = {
                "owner": name, "dependency": dep_id, "optional": optional,
                "order": dep.attrib.get("order", "None"), "in_profile": dep_id in workshop_set
            }
            local_dependencies.append(row)
            if not optional and dep_id not in workshop_set:
                missing_local_required.append(row)

# Resolve the known EA/TSM override chain semantically, rather than leaving it as an untriaged warning.
ea_npcs = load_npcset(CACHE / "2764968387" / "NPCs" / "OutpostNpcs.xml", "outpostnpcs1")
tsm_npcs = load_npcset(CACHE / "2852411866" / "npc" / "OutpostNpcsOver.xml", "outpostnpcs1")
npc_override = {
    "identifier": "outpostnpcs1",
    "ea_count": len(ea_npcs),
    "tsm_count": len(tsm_npcs),
    "shared_count": len(ea_npcs & tsm_npcs),
    "ea_only": sorted(ea_npcs - tsm_npcs),
    "tsm_only": sorted(tsm_npcs - ea_npcs),
    "load_order": "Enhanced Armaments precedes T.S.M; T.S.M is later in the active profile",
    "interpretation": "TSM's later override replaces EA's generic securitynpc entry with faction-specific securitynpccoalition/securitynpcseparatists variants; verify campaign outpost spawn behavior before clearing this warning."
}

gameversion_old = [x for x in package_meta if x["gameversion"] and
                   tuple(int(v) for v in re.findall(r"\d+", x["gameversion"])) <
                   tuple(int(v) for v in TARGET_GAME.split("."))]

fleet_blockers = [
    {
        "submarine": "CRUX 娆ц嫢鎷夊彿 MK-X", "workshop_id": "3851110956",
        "status": "DLC_OPTIONAL_PENDING_REPLACEMENT", "missing_item_prefab_lines": 9,
        "missing_unique_ids": ["largetorpedoloader", "swarmlauncher", "swarmlauncherloader",
                               "swarmtorpedoammobox_advanced", "torpedotube", "torpedo_supernuke"]
    },
    {
        "submarine": "Singularity", "workshop_id": "2911269447",
        "status": "DLC_OPTIONAL_PENDING_REPLACEMENT", "missing_item_prefab_lines": 19,
        "missing_unique_ids": ["utilityarmprosthetic", "gloopshotgun", "chaosbazooka", "glooplobber",
                               "kineticcarbine", "gloopcontainer", "snakeplantseed", "molochbolete",
                               "bladderkelp", "greengraspseed"]
    }
]

report = {
    "schema": "qyz.one-click-exact-compat-audit.v1",
    "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "game_version": TARGET_GAME,
    "source_profile": "release/steam-ready-v1/profiles/QYZ_ONE_CLICK_MAIN_V1.xml",
    "profile_file_sha256": hashlib.sha256(profile_raw).hexdigest(),
    "profile_semantic_sha256": semantic_hash(profile),
    "profile_entry_count": len(list(profile)),
    "vanilla_entry_count": sum(tn(e.tag) == "Vanilla" for e in profile),
    "workshop_count": len(workshop),
    "local_support_count": len(local_names),
    "installer_smoke": installer_smoke,
    "workshop_cache": {
        "downloaded": len(audit.get("downloaded", [])),
        "expected": len(workshop),
        "missing": sorted(set(missing_downloads) | set(audit.get("missing_downloads", [])))
    },
    "workshop_filelist_dependency_closure": {
        "required_edges": [x for x in workshop_dependencies if not x["optional"]],
        "optional_edges": [x for x in workshop_dependencies if x["optional"]],
        "missing_required": missing_workshop_required,
        "steam_app_dependencies": steam_app_dependencies,
        "dependency_cycles": audit.get("dependency_cycles", [])
    },
    "local_support_dependency_closure": {
        "expected_packages": len(local_names),
        "resolved_packages": len(local_names) - len(missing_local),
        "missing_packages": missing_local,
        "required_edges": [x for x in local_dependencies if not x["optional"]],
        "optional_edges": [x for x in local_dependencies if x["optional"]],
        "missing_required": missing_local_required,
        "parse_errors": local_parse_errors
    },
    "workshop_package_metadata": {
        "packages": package_meta,
        "legacy_gameversion_declarations": gameversion_old,
        "note": "Older gameversion attributes are compatibility metadata, not by themselves proof of incompatibility; exact-profile runtime evidence remains required."
    },
    "crossroute_static_audit": {
        "pass": audit.get("pass"),
        "errors": audit.get("summary", {}).get("ERROR", 0),
        "warnings": audit.get("summary", {}).get("WARN", 0),
        "infos": audit.get("summary", {}).get("INFO", 0),
        "warning_kinds": dict(kind_counts)
    },
    "warnings": audit.get("findings", []),
    "warning_triage": {
        "BTdistressbeacon": "Likely intentional Barotraumatic Chinese support override; retain as an explicit override-chain warning until XML attribute diff is archived.",
        "outpostnpcs1": npc_override,
        "HARMONY_SHARED_TARGET": "Nine shared Harmony targets across Performance & Anti-Rubberband, T.S.M and Bastion; name-level overlap is not proof of incompatible patch order. Exact-profile runtime and behavior probes remain required.",
        "EXPLICIT_HOTKEY_COLLISION": "Escape is checked by T.S.M card UI and Bastion monitor UI in contextual handlers; test simultaneous UI state before treating as a blocking global binding collision.",
        "SYSTEM_STACK_OVERLAP": "Event, mission and job categories overlap additively across Barotraumatic, T.S.M, Astrobiology and EA; inspect spawn density and campaign behavior, not an automatic rejection.",
        "SNAPSHOT_MODVERSION_DRIFT": "Observed versions are newer than the prior snapshot (Performance 0.4.17, EA 1.46, Kubek 3.5.6); active local support packages are version-matched to EA 1.46 and Kubek 3.5.6."
    },
    "fleet_integrity_external_evidence": {
        "source_branch": "compat/global-adversarial-2026-12-08",
        "source_file": "global_compat/fleet_next/runtime/RESULT.json",
        "status": "BLOCKED_FOR_TWO_SHIPS",
        "findings": fleet_blockers,
        "note": "Same Workshop ships, but not a round-start run of this exact 35-entry profile. Route evidence attributes the missing prefabs to Home & Harbor DLC content; do not silently require DLC."
    },
    "exact_profile_runtime": {
        "windows_dedicated_server": "NOT_RUN_FOR_THIS_EXACT_PROFILE",
        "true_round_start": "NOT_RUN_FOR_THIS_EXACT_PROFILE",
        "windows_client_visual_and_campaign": "PENDING_LOCAL"
    },
     "steam_workshop_required_items_metadata": "BLOCKED_HTTP_429_RATE_LIMIT",
    "steam_workshop_required_items_probe": {
        "status": "BLOCKED",
        "tested_workshop_id": "3848036735",
        "http_status": 429,
        "source": "Steam Community Workshop item page HTML",
        "scope_note": "Only one page was probed; no conclusion is drawn for the other 25 items."
    },
    "release_gate": "STATIC_PASS_WITH_WARNINGS_BUT_NOT_READY_FOR_UNCONDITIONAL_RELEASE",
    "release_blockers": [
        "Exact-profile Windows Dedicated Server and true Round Started evidence are not recorded against this profile semantic hash.",
        "CRUX and Singularity have missing item prefabs in the latest vessel integrity probe; current release profile still includes both.",
        "Steam Community Required Items HTML probe returned HTTP 429; Steam page metadata closure remains unverified."
    ],
    "scope_note": "The 166-item private Steam collection is a catalog of MAIN/OPTIONAL/EXPERIMENTAL/HOLD/support entries, not a single 166-mod active stack. This audit covers only the exact active One-Click profile: 26 Workshop + 8 local support + Vanilla."
}
(OUT / "ONE_CLICK_EXACT_GATE_V1.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({
    "profile_entry_count": report["profile_entry_count"],
    "workshop_count": report["workshop_count"],
    "local_support_count": report["local_support_count"],
    "workshop_required_edges": len(report["workshop_filelist_dependency_closure"]["required_edges"]),
    "workshop_optional_edges": len(report["workshop_filelist_dependency_closure"]["optional_edges"]),
    "missing_workshop_required": report["workshop_filelist_dependency_closure"]["missing_required"],
    "local_required_edges": len(report["local_support_dependency_closure"]["required_edges"]),
    "missing_local_required": report["local_support_dependency_closure"]["missing_required"],
    "legacy_gameversion_declarations": len(gameversion_old),
    "static": report["crossroute_static_audit"],
    "release_gate": report["release_gate"]
}, ensure_ascii=False, indent=2))



# Audit the optional 8-ship profile separately. DTV-N is generated from its subscribed
# Workshop source at install time; the generated payload itself is never committed.
fleet_profile_path = RELEASE / "profiles" / "QYZ_ONE_CLICK_FLEET_8_V1.xml"
fleet_profile_raw = fleet_profile_path.read_bytes()
fleet_profile = ET.fromstring(fleet_profile_raw)
fleet_entries = list(fleet_profile)
fleet_workshop = [e.attrib["id"] for e in fleet_entries if tn(e.tag) == "Workshop"]
fleet_local_names = [e.attrib["name"] for e in fleet_entries if tn(e.tag) == "Local"]
if set(fleet_workshop) != workshop_set:
    raise SystemExit("Fleet 8 Workshop set differs from the audited 26-item One-Click set.")

generated_dtvn = OUT / "generated" / "QYZ_DTV-N_CN_Local"
generated_dtvn_filelist = generated_dtvn / "filelist.xml"
if not generated_dtvn_filelist.exists():
    raise SystemExit("Fleet 8 audit requires a successful isolated DTV-N package generation.")
fleet_local_map = dict(local_map)
fleet_local_map["qyz dtv-n cn local"] = (ET.parse(generated_dtvn_filelist).getroot(), generated_dtvn_filelist)

fleet_missing_local = []
fleet_local_dependencies = []
fleet_missing_local_required = []
for name in fleet_local_names:
    pair = fleet_local_map.get(name.lower())
    if not pair:
        fleet_missing_local.append(name)
        continue
    pkg, fl = pair
    for dep in pkg.iter():
        if tn(dep.tag).lower() != "dependency":
            continue
        optional = dep.attrib.get("isoptional", "False").lower() == "true"
        for dep_id in parse_ids(dep.attrib.get("ids", "")):
            row = {
                "owner": name, "dependency": dep_id, "optional": optional,
                "order": dep.attrib.get("order", "None"), "in_profile": dep_id in workshop_set
            }
            fleet_local_dependencies.append(row)
            if not optional and dep_id not in workshop_set:
                fleet_missing_local_required.append(row)

dtvn_manifest_path = RELEASE / "collection" / "DTVN_GENERATION_V1.json"
dtvn_manifest = json.loads(dtvn_manifest_path.read_text(encoding="utf-8"))
collection_ids = {
    x.strip() for x in (RELEASE / "collection" / "WORKSHOP_IDS_V2.txt")
    .read_text(encoding="utf-8-sig").splitlines() if x.strip()
}
dtvn_filelist = ET.parse(generated_dtvn_filelist).getroot()
fleet8_report = {
    "schema": "qyz.one-click-fleet8-exact-compat-audit.v1",
    "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "game_version": TARGET_GAME,
    "source_profile": "release/steam-ready-v1/profiles/QYZ_ONE_CLICK_FLEET_8_V1.xml",
    "profile_file_sha256": hashlib.sha256(fleet_profile_raw).hexdigest(),
    "profile_semantic_sha256": semantic_hash(fleet_profile),
    "profile_entry_count": len(fleet_entries),
    "vanilla_entry_count": sum(tn(e.tag) == "Vanilla" for e in fleet_entries),
    "workshop_count": len(fleet_workshop),
    "local_support_count": len(fleet_local_names),
    "fleet_roster": [
        {"workshop_id": "3850067179", "name": "Bastion F 1.06", "role": "ATTACK"},
        {"workshop_id": "2801643929", "name": "Qianlong Zhenhai", "role": "ATTACK"},
        {"workshop_id": "3851110956", "name": "CRUX Aurora MK-X", "role": "BATTLESHIP"},
        {"workshop_id": "3116931023", "name": "LRSS D-15", "role": "BATTLESHIP"},
        {"workshop_id": "3330701878", "name": "Haiyequ carrier", "role": "CARRIER"},
        {"workshop_id": "2911269447", "name": "Singularity", "role": "SUPPORT"},
        {"workshop_id": "3744659028", "name": "Haisha MK1", "role": "SUPPORT"},
        {"workshop_id": "3851090051", "name": "DTV-N generated local package", "role": "CARRIER"}
    ],
    "installer_smoke": installer_smoke,
    "workshop_cache": {
        "downloaded": len(audit.get("downloaded", [])),
        "expected": len(fleet_workshop),
        "missing": sorted(set(missing_downloads) | set(audit.get("missing_downloads", [])))
    },
    "workshop_filelist_dependency_closure": {
        "required_edges": [x for x in workshop_dependencies if not x["optional"]],
        "optional_edges": [x for x in workshop_dependencies if x["optional"]],
        "missing_required": missing_workshop_required,
        "steam_app_dependencies": steam_app_dependencies,
        "dependency_cycles": audit.get("dependency_cycles", [])
    },
    "local_support_dependency_closure": {
        "expected_packages": len(fleet_local_names),
        "resolved_packages": len(fleet_local_names) - len(fleet_missing_local),
        "missing_packages": fleet_missing_local,
        "required_edges": [x for x in fleet_local_dependencies if not x["optional"]],
        "optional_edges": [x for x in fleet_local_dependencies if x["optional"]],
        "missing_required": fleet_missing_local_required
    },
    "generated_dtvn": {
        "source_workshop_id": "3851090051",
        "source_in_collection_manifest": "3851090051" in collection_ids,
        "package_name": dtvn_filelist.attrib.get("name"),
        "gameversion": dtvn_filelist.attrib.get("gameversion"),
        "translation_keys": dtvn_manifest.get("translation_keys"),
        "replacement_occurrences": dtvn_manifest.get("replacement_occurrences"),
        "missing_translation_source_values": dtvn_manifest.get("missing_translation_source_values"),
        "touched_sub_files": dtvn_manifest.get("touched_sub_files"),
        "linked_path_rewrites": len(dtvn_manifest.get("linked_path_rewrites", [])),
        "generation_pass": dtvn_manifest.get("pass"),
        "generated_assets_committed": False,
        "isolated_prepare_script_smoke": "PASS"
    },
    "workshop_package_metadata": {
        "packages": package_meta,
        "legacy_gameversion_declarations": gameversion_old,
        "note": "Older gameversion attributes are compatibility metadata, not by themselves proof of incompatibility; exact-profile runtime evidence remains required."
    },
    "crossroute_static_audit": {
        "pass": audit.get("pass"),
        "errors": audit.get("summary", {}).get("ERROR", 0),
        "warnings": audit.get("summary", {}).get("WARN", 0),
        "infos": audit.get("summary", {}).get("INFO", 0),
        "warning_kinds": dict(kind_counts)
    },
    "warnings": audit.get("findings", []),
    "warning_triage": report["warning_triage"],
    "fleet_integrity_external_evidence": {
        "source_branch": "compat/global-adversarial-2026-12-08",
        "source_file": "global_compat/fleet_next/runtime/RESULT.json",
        "status": "BLOCKED_FOR_TWO_SHIPS",
        "findings": fleet_blockers,
        "note": "Same Workshop ships, but not a round-start run of this exact 36-entry Fleet 8 profile. Route evidence attributes missing prefabs to Home & Harbor DLC content; do not silently require DLC."
    },
    "exact_profile_runtime": {
        "windows_dedicated_server": "NOT_RUN_FOR_THIS_EXACT_PROFILE",
        "true_round_start": "NOT_RUN_FOR_THIS_EXACT_PROFILE",
        "windows_client_visual_and_campaign": "PENDING_LOCAL"
    },
    "steam_workshop_required_items_metadata": "BLOCKED_HTTP_429_RATE_LIMIT",
    "steam_workshop_required_items_probe": {
        "status": "BLOCKED",
        "tested_workshop_id": "3848036735",
        "http_status": 429,
        "source": "Steam Community Workshop item page HTML",
        "scope_note": "Only one page was probed; no conclusion is drawn for the other 25 items."
    },
    "release_gate": "STATIC_PASS_WITH_WARNINGS_BUT_NOT_READY_FOR_UNCONDITIONAL_RELEASE",
    "release_blockers": [
        "Exact-profile Windows Dedicated Server and true Round Started evidence are not recorded against this profile semantic hash.",
        "CRUX and Singularity have missing item prefabs in the latest vessel integrity probe; current Fleet 8 profile still includes both.",
        "Steam Community Required Items HTML probe returned HTTP 429; Steam page metadata closure remains unverified."
    ],
    "scope_note": "This is the separate 8-ship One-Click profile: 26 Workshop + 9 local support + Vanilla. DTV-N is generated from source Workshop ID 3851090051 at preparation time; source assets are not committed."
}
(OUT / "ONE_CLICK_FLEET_8_GATE_V1.json").write_text(
    json.dumps(fleet8_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({
    "fleet8_profile_entry_count": fleet8_report["profile_entry_count"],
    "workshop_count": fleet8_report["workshop_count"],
    "local_support_count": fleet8_report["local_support_count"],
    "dtvn_generation_pass": fleet8_report["generated_dtvn"]["generation_pass"],
    "local_required_edges": len(fleet8_report["local_support_dependency_closure"]["required_edges"]),
    "missing_local_required": fleet8_report["local_support_dependency_closure"]["missing_required"],
    "release_gate": fleet8_report["release_gate"]
}, ensure_ascii=False, indent=2))
