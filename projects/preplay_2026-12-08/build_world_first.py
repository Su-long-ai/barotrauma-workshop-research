"""Materialize a narrow world-first candidate from already audited rich-profile entries."""
import hashlib
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "release/steam-ready-v1"
A = ROOT / "projects/preplay_2026-12-08"
SOURCE = BASE / "profiles/QYZ_ONE_CLICK_PREPLAY_V1.xml"
TARGET = BASE / "profiles/QYZ_ONE_CLICK_PREPLAY_WORLD_V1.xml"
FIXED_WORLD_SOURCE = "7136a0208dc21d4159eb3459a45bc21aa849b1a2"
EXACT_RICH_SHA = "b1b97d830a0829c4483247b933efe2c99bceab6f7db348ccb7ccaee5bc033f87"
WORLD_WORKSHOP = {"2559634234", "2852411866", "3745737955", "2518816103", "2184257427", "2544952900"}
WORLD_SUPPORT = {
    "QYZ New Wrecks CN Runtime 1.0", "QYZ ADV Beacon CN Runtime 1.0",
    "QYZ Barotraumatic CN Delta 1.0.282", "QYZ T.S.M CN Delta 1.0",
}
SETTINGS = "QYZ LuaCs Settings CN 1.0"

def key(e):
    return e.get("id") or e.get("name") or e.tag

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def check_or_write(path, raw, check):
    if check:
        if path.read_bytes() != raw:
            raise ValueError(f"rebuild differs: {path.relative_to(ROOT)}")
    else:
        path.write_bytes(raw)

def build(check=False, without_bt=False):
    target = TARGET.with_name("QYZ_ONE_CLICK_PREPLAY_WORLD_NO_BT_V1.xml") if without_bt else TARGET
    removed = {"2518816103", "3073925793", "QYZ Barotraumatic CN Delta 1.0.282"} if without_bt else set()
    original = SOURCE.read_bytes()
    if digest(original) != EXACT_RICH_SHA:
        raise ValueError("review the order after the parent profile changes")
    parsed = ET.fromstring(original)
    out = ET.Element("mods", {"name": "QYZ PREPLAY World-first" + (" no BT" if without_bt else "") + " 1.15.34.1"})
    ordered = (WORLD_WORKSHOP | WORLD_SUPPORT | {"Vanilla", "3073925793"}) - removed
    for e in parsed:
        if key(e) in ordered:
            out.append(e)
        if key(e) == "2559634234":
            out.append(ET.Element("Local", {"name": SETTINGS}))
    if len(out) != 13 - len(removed) or out[0].tag != "Vanilla" or {key(e) for e in out} != ordered | {SETTINGS}:
        raise ValueError("incomplete or duplicate world selection")
    by_id = {key(e): i for i, e in enumerate(out)}
    by_name = {key(e): e for e in out if e.tag == "Local"}
    manifests = {}
    for f in sorted((BASE / "workshop_packages").glob("*/filelist.xml")):
        p = ET.parse(f).getroot()
        name = p.get("name")
        if name not in by_name:
            continue
        if name in manifests or p.get("steamworkshopid") not in (None, "", "0"):
            raise ValueError(f"ambiguous or remotely published local support: {name}")
        maps = {}
        for d in p.findall("Dependency"):
            ids = set(d.attrib.get("ids", "").split(","))
            present = ids & set(by_id)
            if not present and d.get("isoptional","").casefold() == "true":
                continue
            if len(present) != 1 or d.get("order").casefold() != "below":
                raise ValueError(f"unsupported dependency: {name} {ids}")
            dep = next(iter(present))
            if by_id[dep] >= by_id[name]:
                raise ValueError(f"incorrect package order: {name} after {dep}")
            maps[dep] = by_id[dep]
        root = f.parent
        settings = ET.parse(root / "Texts/SimplifiedChinese.xml").getroot()
        if settings.get("language") != "Simplified Chinese":
            raise ValueError(f"unavailable Simplified Chinese: {name}")
        manifests[name] = {
            "folder": root.name, "required_enabled_order": maps,
            "chinese_leaf_keys": sum(x is not settings and not list(x) for x in settings.iter()),
            "file_hashes": {p.relative_to(root).as_posix(): digest(p.read_bytes())
                            for p in sorted(root.rglob("*")) if p.is_file()},
        }
    if set(manifests) != set(by_name):
        raise ValueError("some installed local support packages are unavailable")
    ET.indent(out)
    xml = ET.tostring(out, encoding="utf-8", xml_declaration=True)
    expected_id_count = len(out.findall("Workshop"))
    manifest = {
        "schema": 1, "disposition": "TEST_CANDIDATE_NOT_RELEASED", "game_version": "1.15.34.1",
        "source": str(SOURCE.relative_to(ROOT)), "source_digest": EXACT_RICH_SHA,
        "target": target.name, "target_digest": digest(xml),
        "entries": len(out), "workshop": expected_id_count, "local": len(manifests),
        "profile_order": [key(e) for e in out], "local_support": manifests,
        "historical_reference": {"commit": FIXED_WORLD_SOURCE,
            "result": "projects/world_exploration_2026-12-08/cloud_new_wrecks_main_campaign/MAIN_V6_CAMPAIGN_GATE.json",
            "scope": "same six content roots, but only one local support package; no evidence inheritance"},
        "known_blocker_context": "Barotraumatic Watcherold missing prefab in historical world logs; use no-BT variant for provisional delivery",
        "excluded_blocked_bt_entries": sorted(removed), "test_vessel": "Vanilla Azimuth", "first_party_only_support": True,
        "known_subscription_only_soft_edges": {"2184257427": ["2772926011"], "2852411866": ["3846835191"]},
    }
    check_or_write(target, xml, check)
    check_or_write(A / ("CANDIDATE_WORLD_NO_BT.json" if without_bt else "CANDIDATE_WORLD.json"), (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode(), check)
    print(f"world-first profile: {len(out)} / {expected_id_count} workshop / {len(manifests)} local | {digest(xml)}")

if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"]):
        raise SystemExit("usage: build_world_first.py [--check]")
    for without_bt in (False, True):
        build(bool(sys.argv[1:]), without_bt)
