#!/usr/bin/env python3
"""Parse downloaded Barotrauma Workshop packages and build a fleet evidence table.

The scanner is deliberately tolerant: Barotrauma .sub files encountered in the wild may be raw
XML, gzip-compressed XML, zlib streams, or occasionally archived. Parse failures are preserved as
evidence instead of silently dropping the candidate.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import math
import re
import xml.etree.ElementTree as ET
import zipfile
import zlib
from collections import Counter, defaultdict
from pathlib import Path

PROJECT = Path("projects/latest_unrestricted_cn_2026-12-07")
TARGET_VERSION = "1.15.34.1"
BASELINE_ID = "2852411866"
BASELINE_NAME_TOKEN = "关外"

CJK_RE = re.compile(r"[\u3400-\u9fff]")
VISIBLE_TEXT_ATTRS = {
    "text", "displayname", "description", "custominteracttext", "tooltip",
    "header", "title", "label", "message", "prompt", "statustext",
}
INTERNAL_TEXT_RE = re.compile(r"^[A-Za-z0-9_.:/%{}+\-]+$")
MODREF_RE = re.compile(r"%ModDir:([^%]+)%", re.I)
NUM_RE = re.compile(r"[-+]?\d+(?:\.\d+)?")
LARGE_WEAPON_RE = re.compile(r"(railgun|flak|large|heavy|doublecoil|chaingun|pulse.?laser|nuke|artillery|cannon)", re.I)
WEAPON_RE = re.compile(r"(turret|coilgun|railgun|flak|chaingun|laser|cannon|gun|launcher|hardpoint)", re.I)
AUTOMATION_RE = re.compile(r"(component|relay|memory|signal|regex|wifi|detector|oscillator|delay|greater|andcomponent|orcomponent|notcomponent|adder|multiply|divide)", re.I)
SUPPORT_RE = re.compile(r"(fabricator|deconstructor|medicalfabricator|research|cabinet|locker|crate|cargo|autodoc|genetic|terminal)", re.I)
ARMOR_RE = re.compile(r"(armor|armour|heavywall|reinforced|blastdoor|wall)", re.I)
SHUTTLE_RE = re.compile(r"(shuttle|drone|fighter|艇载|穿梭|无人机|舰载机)", re.I)
LINKED_PAYLOAD_RE = re.compile(r"(icbm|missile|torpedo|rocket|bullet|warhead|projectile|munition|container|signal.?tower|decoy.?pod|mine|depth.?charge|p-39|shells?[\\/].*plate|(?:armor|armour).?plate|bay.?door|hatch|elevator|lift|collider|periscope|mechanic|engine|引擎|(?:^|[\\/_ -])hook|(?:^|[\\/_ -])motor(?=$|[\\/_ .-]|\\d)|plate[_ -]?\d|核弹|导弹|鱼雷|弹头|炮弹|子弹|货柜|集装箱|诱饵|外甲|装甲板|舱门|闸门|升降|电梯|轿厢|对撞机)", re.I)
CRAFT_REF_RE = re.compile(r"(shuttle|drone|fighter|bomber|aircraft|motorcycle|fpv|艇|穿梭|无人机|战斗机|轰炸机|舰载机)", re.I)
VISIBLE_ENGLISH_UI_RE = re.compile(r"\b(undocking|docking|close\s+hatch|open\s+hatch|ammunition|railgun\s+ammo|medical\s+fabricator|research\s+station|navigation\s+terminal|ballast|reactor\s+room|battery\s+level|engine\s+room|automatic\s+door|manual\s+door|warning)\b", re.I)
NONPLAYER_RE = re.compile(r"(wreck|outpost|beacon|ruin|module|enemy|pirate)", re.I)


def is_linked_payload(ref):
    return bool(LINKED_PAYLOAD_RE.search(str(ref or ""))) and not CRAFT_REF_RE.search(str(ref or ""))

def local(tag):
    return tag.split("}")[-1].lower() if isinstance(tag, str) else ""


def attrs_ci(elem):
    return {str(k).lower(): str(v) for k, v in elem.attrib.items()}

def is_visible_english_literal(value):
    s=" ".join(str(value or "").split()).strip()
    if not s or CJK_RE.search(s):
        return False
    if VISIBLE_ENGLISH_UI_RE.search(s):
        return True
    words=re.findall(r"[A-Za-z]{2,}",s)
    return len(words)>=2 and sum(len(x) for x in words)>=8


def num(v, default=0.0):
    if v is None:
        return default
    m = NUM_RE.search(str(v).replace(",", ""))
    if not m:
        return default
    try:
        return float(m.group(0))
    except Exception:
        return default


def numbers(v):
    return [float(x) for x in NUM_RE.findall(str(v or ""))]


def decode_sub_bytes(raw: bytes):
    candidates = [("raw", raw)]
    if raw[:2] == b"\x1f\x8b":
        try:
            candidates.append(("gzip", gzip.decompress(raw)))
        except Exception:
            pass
    for label, wbits in (("zlib", zlib.MAX_WBITS), ("raw-deflate", -zlib.MAX_WBITS)):
        try:
            candidates.append((label, zlib.decompress(raw, wbits)))
        except Exception:
            pass
    try:
        if zipfile.is_zipfile(io.BytesIO(raw)):
            with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                for name in zf.namelist():
                    if name.lower().endswith((".xml", ".sub")):
                        candidates.append((f"zip:{name}", zf.read(name)))
    except Exception:
        pass

    errors = []
    for label, data in candidates:
        for enc in ("utf-8-sig", "utf-8", "utf-16"):
            try:
                text = data.decode(enc)
            except Exception:
                continue
            p = text.find("<")
            if p < 0:
                continue
            text = text[p:]
            try:
                return ET.fromstring(text), label, text
            except Exception as e:
                errors.append(f"{label}/{enc}:{type(e).__name__}")
    raise ValueError("unable to parse XML; " + ",".join(errors[:8]))


def parse_filelist(moddir: Path):
    meta = {
        "package_name": "",
        "modversion": "",
        "gameversion": "",
        "steamworkshopid": moddir.name,
        "declared_workshopid": "",
        "source_moddir": str(moddir),
        "dependency_ids": "",
        "dependency_names": "",
        "content_types": "",
        "declared_sub_entries": 0,
        "cn_text_files": 0,
        "item_definition_entries": 0,
    }
    fp = moddir / "filelist.xml"
    if not fp.exists():
        return meta
    try:
        root = ET.parse(fp).getroot()
        a = attrs_ci(root)
        meta.update({
            "package_name": a.get("name", ""),
            "modversion": a.get("modversion", ""),
            "gameversion": a.get("gameversion", ""),
            "steamworkshopid": moddir.name,
            "declared_workshopid": a.get("steamworkshopid", ""),
        })
        types = Counter()
        cn = 0
        itemdefs = 0
        subs = 0
        dependency_ids = []
        dependency_names = []
        for e in list(root):
            t = local(e.tag)
            types[t] += 1
            f = attrs_ci(e).get("file", "")
            fl = f.lower()
            if t in ("submarine", "submarinefile") or fl.endswith(".sub"):
                subs += 1
            if t == "item":
                itemdefs += 1
            if t == "dependency":
                ea = attrs_ci(e)
                depid = ea.get("steamworkshopid", "") or ea.get("workshopid", "")
                depname = ea.get("name", "") or ea.get("modname", "")
                if depid:
                    dependency_ids.append(depid)
                if depname:
                    dependency_names.append(depname)
            if t == "text" and any(x in fl for x in ("chinese", "simplified", "schinese", "zh-cn", "zh_hans", "zh-hans")):
                cn += 1
        meta["content_types"] = ";".join(f"{k}:{v}" for k, v in sorted(types.items()))
        meta["declared_sub_entries"] = subs
        meta["cn_text_files"] = cn
        meta["item_definition_entries"] = itemdefs
        meta["dependency_ids"] = ";".join(dict.fromkeys(dependency_ids))
        meta["dependency_names"] = ";".join(dict.fromkeys(dependency_names))
    except Exception:
        pass
    return meta


def rect_bounds(root):
    xs, ys = [], []
    for e in root.iter():
        a = attrs_ci(e)
        vals = numbers(a.get("rect"))
        if len(vals) >= 4:
            x, y, w, h = vals[:4]
            xs += [x, x + w]
            ys += [y, y + h]
    if not xs:
        return 0.0, 0.0
    return max(xs) - min(xs), max(ys) - min(ys)


def component_values(item, component_name, attr_names):
    vals = []
    for c in item.iter():
        if local(c.tag) == component_name.lower():
            a = attrs_ci(c)
            for k in attr_names:
                if k.lower() in a:
                    vals.append(num(a[k.lower()]))
                    break
    return vals


def classify_sub(root, path: Path):
    a = attrs_ci(root)
    raw_type = a.get("type", "")
    tags = a.get("tags", "")
    hay = " ".join([raw_type, tags, a.get("name", ""), path.name]).lower()
    if "aicontrolled" in hay or "ai controlled" in hay:
        return "AI_CONTROLLED", "type_or_tag_ai_controlled"
    if NONPLAYER_RE.search(hay):
        return "NON_PLAYER", "wreck_outpost_beacon_ruin_or_enemy_marker"
    if "shuttle" in hay or SHUTTLE_RE.search(hay):
        return "SHUTTLE", "shuttle_or_drone_marker"
    return "PLAYER_CANDIDATE", "no_nonplayer_marker"


def scan_sub(path: Path, meta):
    raw = path.read_bytes()
    root, encoding, xml_text = decode_sub_bytes(raw)
    ra = attrs_ci(root)
    sub_name = ra.get("name") or ra.get("displayname") or path.stem
    classification, class_reason = classify_sub(root, path)
    source_moddir = Path(meta.get("source_moddir", path.parent))
    try:
        subfile_display = str(path.relative_to(source_moddir))
    except Exception:
        subfile_display = path.name

    items = [e for e in root.iter() if local(e.tag) == "item"]
    structures = [e for e in root.iter() if local(e.tag) == "structure"]
    hulls = [e for e in root.iter() if local(e.tag) == "hull"]

    turret_ids = []
    large_turrets = []
    weapon_related_ids = []
    engines = []
    pumps = []
    reactors = []
    batteries = []
    docking_ports = 0
    logic_count = 0
    support_count = 0
    armor_like = 0
    fabricators = 0
    deconstructors = 0
    medical = 0
    storage = 0

    for it in items:
        ia = attrs_ci(it)
        ident = ia.get("identifier", "") or ia.get("name", "")
        il = ident.lower()
        has_turret_component = any(local(x.tag) == "turret" for x in it.iter())
        if WEAPON_RE.search(il):
            weapon_related_ids.append(ident or "(unnamed)")
        if has_turret_component:
            turret_ids.append(ident or "(unnamed)")
            if LARGE_WEAPON_RE.search(il):
                large_turrets.append(ident or "(unnamed)")
        ev = component_values(it, "engine", ("maxforce", "force"))
        if ev:
            engines.extend(ev)
        pv = component_values(it, "pump", ("maxflow", "flowpercentage"))
        if pv:
            pumps.extend(pv)
        rv = component_values(it, "reactor", ("maxpoweroutput", "maxoutput"))
        if rv:
            reactors.extend(rv)
        bv = component_values(it, "powercontainer", ("maxoutput", "capacity"))
        if bv:
            batteries.extend(bv)
        if any(local(x.tag) == "dockingport" for x in it.iter()) or "dockingport" in il:
            docking_ports += 1
        if AUTOMATION_RE.search(il):
            logic_count += 1
        if SUPPORT_RE.search(il):
            support_count += 1
        if ARMOR_RE.search(il):
            armor_like += 1
        if "fabricator" in il and "medical" not in il:
            fabricators += 1
        if "deconstructor" in il:
            deconstructors += 1
        if any(x in il for x in ("medicalfabricator", "medicalcabinet", "autodoc", "surgery")):
            medical += 1
        if any(x in il for x in ("cabinet", "locker", "crate", "cargo", "shelf")):
            storage += 1

    struct_health = []
    for s in structures:
        a = attrs_ci(s)
        for k in ("maxhealth", "health"):
            if k in a:
                v = num(a[k])
                if v > 0:
                    struct_health.append(v)
                break
        if ARMOR_RE.search((a.get("identifier", "") + " " + a.get("name", "")).lower()):
            armor_like += 1

    dim = numbers(ra.get("dimensions"))
    if len(dim) >= 2:
        width, height = abs(dim[0]), abs(dim[1])
    else:
        width, height = rect_bounds(root)
    area = width * height

    crew_min = num(ra.get("recommendedcrewsizemin") or ra.get("recommendedcrewmin"))
    crew_max = num(ra.get("recommendedcrewsizemax") or ra.get("recommendedcrewmax"))
    price = num(ra.get("price"))
    tier = ra.get("tier", "")
    sub_class = ra.get("class", "") or ra.get("submarineclass", "")
    tags = ra.get("tags", "")
    raw_type = ra.get("type", "")

    linked_subs = []
    for e in root.iter():
        if local(e.tag) == "linkedsubmarine":
            ea = attrs_ci(e)
            ref = ea.get("filepath") or ea.get("file") or ea.get("shuttlename") or ea.get("name") or "(linked)"
            linked_subs.append(ref)

    visible_texts = []
    for e in root.iter():
        for key, value in attrs_ci(e).items():
            if key not in VISIBLE_TEXT_ATTRS:
                continue
            v = value.strip()
            if not v:
                continue
            # Ignore obvious identifier/localization-key payloads; they are not literal UI prose.
            if INTERNAL_TEXT_RE.fullmatch(v) and ("." in v or "_" in v or "%" in v):
                continue
            visible_texts.append(v)
    visible_blob = "\n".join(visible_texts)
    visible_cjk_chars = len(CJK_RE.findall(visible_blob))
    visible_ascii_letters = sum(ch.isascii() and ch.isalpha() for ch in visible_blob)
    visible_english_literals=[]
    proper_names={
        " ".join(str(sub_name or "").split()).strip().casefold(),
        " ".join(str(meta.get("package_name","") or "").split()).strip().casefold(),
    }
    for v in visible_texts:
        vv=" ".join(v.split())
        if vv.casefold() in proper_names:
            continue
        if is_visible_english_literal(vv):
            if vv not in visible_english_literals:
                visible_english_literals.append(vv[:180])
    visible_samples = []
    for v in visible_texts:
        compact = " ".join(v.split())
        if compact and compact not in visible_samples:
            visible_samples.append(compact[:180])
        if len(visible_samples) >= 12:
            break

    linked_payloads = [x for x in linked_subs if is_linked_payload(x)]
    linked_crafts = [x for x in linked_subs if not is_linked_payload(x)]

    cjk_chars = len(CJK_RE.findall(xml_text))
    ascii_letters = sum(ch.isascii() and ch.isalpha() for ch in xml_text)
    modrefs = sorted(set(MODREF_RE.findall(xml_text)))
    lower_xml = xml_text.lower()
    military_refs = []
    for token, label in (("enhanced armament", "EA"), ("enhancedarmament", "EA"),
                         ("ek_", "EK"), ("ek armory", "EK"), ("t.s.m", "TSM"), ("tsm_", "TSM")):
        if token in lower_xml and label not in military_refs:
            military_refs.append(label)

    dep_ids = {x for x in meta.get("dependency_ids", "").split(";") if x}
    ek_ids = {"2995424153", "3000949045", "3008781099"}
    ea_id = "2764968387"
    has_ek = bool(dep_ids & ek_ids) or "EK" in military_refs
    has_ea = ea_id in dep_ids or "EA" in military_refs
    if has_ek and has_ea:
        fleet_environment = "MILITARY_CONFLICT"
    elif has_ek:
        fleet_environment = "EK_REMASTERED"
    elif has_ea:
        fleet_environment = "NEUTRAL_EA"
    else:
        fleet_environment = "GENERIC"
    if modrefs:
        military_compat = "EXTERNAL_MOD_REFS_REVIEW"
    elif dep_ids:
        military_compat = "DECLARED_DEPENDENCIES"
    elif meta.get("item_definition_entries", 0):
        military_compat = "CUSTOM_SELF_CONTAINED_OR_MIXED"
    else:
        military_compat = "SUB_ONLY_LOW_OVERRIDE_RISK"

    mobility_index = 0.0
    if engines:
        denom = max(1.0, math.sqrt(max(area, 1.0)) / 100.0)
        mobility_index = sum(abs(x) for x in engines) / denom

    combat_score = len(turret_ids) * 30 + len(large_turrets) * 18 + min(36, len(set(turret_ids)) * 3)
    combat_score += min(35, sum(struct_health) / 5000.0)
    automation_score = min(60, logic_count * 1.5 + docking_ports * 2)
    support_score = min(60, support_count * 1.2 + fabricators * 5 + deconstructors * 4 + medical * 4 + min(storage, 20))
    carrier_score = docking_ports * 8
    armor_score = min(60, armor_like * 1.5 + sum(struct_health) / 6000.0)
    power_score = min(40, sum(reactors) / 10000.0 + sum(batteries) / 5000.0)
    size_score = min(40, math.log10(max(area, 1.0)) * 6)
    mobility_score = min(50, math.log10(max(mobility_index, 1.0)) * 8)

    return {
        "WorkshopId": meta.get("steamworkshopid", path.parent.name),
        "DeclaredWorkshopId": meta.get("declared_workshopid", ""),
        "PackageName": meta.get("package_name", ""),
        "ModVersion": meta.get("modversion", ""),
        "GameVersion": meta.get("gameversion", ""),
        "SubFile": subfile_display,
        "SubName": sub_name,
        "Decode": encoding,
        "Classification": classification,
        "ClassReason": class_reason,
        "TypeRaw": raw_type,
        "TagsRaw": tags,
        "SubClass": sub_class,
        "Tier": tier,
        "Price": round(price, 2),
        "CrewMin": round(crew_min, 2),
        "CrewMax": round(crew_max, 2),
        "Width": round(width, 2),
        "Height": round(height, 2),
        "AreaProxy": round(area, 2),
        "HullCount": len(hulls),
        "StructureCount": len(structures),
        "ItemCount": len(items),
        "TurretCount": len(turret_ids),
        "LargeTurretCount": len(large_turrets),
        "TurretIds": ";".join(sorted(Counter(turret_ids))),
        "WeaponRelatedItemCount": len(weapon_related_ids),
        "WeaponRelatedIds": ";".join(sorted(Counter(weapon_related_ids))),
        "EngineCount": len(engines),
        "EngineForceTotal": round(sum(abs(x) for x in engines), 2),
        "MobilityIndex": round(mobility_index, 3),
        "PumpCount": len(pumps),
        "PumpFlowTotal": round(sum(abs(x) for x in pumps), 2),
        "ReactorOutputTotal": round(sum(abs(x) for x in reactors), 2),
        "BatteryMetricTotal": round(sum(abs(x) for x in batteries), 2),
        "DockingPortCount": docking_ports,
        "LinkedSubmarineCount": len(linked_subs),
        "LinkedSubmarineRefs": ";".join(linked_subs),
        "LinkedCraftCount": len(linked_crafts),
        "LinkedCraftRefs": ";".join(linked_crafts),
        "LinkedPayloadCount": len(linked_payloads),
        "LinkedPayloadRefs": ";".join(linked_payloads),
        "LogicItemCount": logic_count,
        "SupportItemCount": support_count,
        "FabricatorCount": fabricators,
        "DeconstructorCount": deconstructors,
        "MedicalFacilityCount": medical,
        "StorageItemCount": storage,
        "ArmorLikeCount": armor_like,
        "StructureHealthTotal": round(sum(struct_health), 2),
        "CJKChars": cjk_chars,
        "AsciiLetters": ascii_letters,
        "VisibleTextCount": len(visible_texts),
        "VisibleCJKChars": visible_cjk_chars,
        "VisibleAsciiLetters": visible_ascii_letters,
        "VisibleTextSamples": " || ".join(visible_samples),
        "VisibleEnglishLiteralCount": len(visible_english_literals),
        "VisibleEnglishLiteralSamples": " || ".join(visible_english_literals[:24]),
        "ExternalModRefs": ";".join(modrefs),
        "MilitaryRefs": ";".join(military_refs),
        "MilitaryCompat": military_compat,
        "FleetEnvironment": fleet_environment,
        "DependencyIds": meta.get("dependency_ids", ""),
        "DependencyNames": meta.get("dependency_names", ""),
        "ContentTypes": meta.get("content_types", ""),
        "DeclaredSubEntries": meta.get("declared_sub_entries", 0),
        "CNTextFiles": meta.get("cn_text_files", 0),
        "ItemDefinitionEntries": meta.get("item_definition_entries", 0),
        "CombatScore": round(combat_score, 2),
        "ArmorScore": round(armor_score, 2),
        "AutomationScore": round(automation_score, 2),
        "SupportScore": round(support_score, 2),
        "CarrierScore": round(carrier_score, 2),
        "PowerScore": round(power_score, 2),
        "SizeScore": round(size_score, 2),
        "MobilityScore": round(mobility_score, 2),
    }


def version_compat(game_version):
    gv = str(game_version or "").strip()
    if not gv:
        return "UNKNOWN"
    if gv == TARGET_VERSION:
        return "EXACT"
    g = gv.split(".")
    t = TARGET_VERSION.split(".")
    if len(g) >= 2 and len(t) >= 2 and g[:2] == t[:2]:
        return "CURRENT_LINE"
    return "OLDER_LINE"


def localization_status(r):
    if int(float(r.get("VisibleEnglishLiteralCount", 0) or 0)) > 0:
        return "VISIBLE_ENGLISH_REVIEW"
    samples = str(r.get("VisibleTextSamples", "") or "")
    if samples and VISIBLE_ENGLISH_UI_RE.search(samples):
        return "VISIBLE_ENGLISH_REVIEW"
    for segment in samples.split("||"):
        if is_visible_english_literal(segment):
            return "VISIBLE_ENGLISH_REVIEW"
    if int(float(r.get("CNTextFiles", 0))) > 0 or int(float(r.get("VisibleCJKChars", 0))) >= 10:
        return "CHINESE_VISIBLE_OR_PACKAGE"
    visible_en = int(float(r.get("VisibleAsciiLetters", 0)))
    if visible_en < 120:
        return "LOW_VISIBLE_TEXT"
    return "VISIBLE_ENGLISH_REVIEW"


def role_for(r, package_shuttles):
    turrets = int(float(r["TurretCount"]))
    large = int(float(r["LargeTurretCount"]))
    docks = int(float(r["DockingPortCount"]))
    support = float(r["SupportScore"])
    area = float(r["AreaProxy"])
    if package_shuttles > 0 and docks >= 2:
        return "CARRIER"
    if turrets >= 8 or (turrets >= 5 and (large >= 2 or area >= 20_000_000)):
        return "BATTLESHIP"
    if turrets >= 4:
        return "ATTACK"
    if support >= 22:
        return "SUPPORT"
    return "GENERAL"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steamlib", required=True)
    ap.add_argument("--targets", default=str(PROJECT / "fleet" / "candidates" / "FLEET_DOWNLOAD_BATCH_01.txt"))
    ap.add_argument("--output-dir", default=str(PROJECT / "fleet" / "entity_scan_v1"))
    args = ap.parse_args()

    steamlib = Path(args.steamlib)
    workshop_root = steamlib / "steamapps" / "workshop" / "content" / "602960"
    target_ids = [x.strip() for x in Path(args.targets).read_text(encoding="utf-8-sig").splitlines() if x.strip()]
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    rows = []
    failures = []
    package_meta = {}
    package_files = {}

    for wid in target_ids:
        moddir = workshop_root / wid
        if not moddir.exists():
            failures.append({"WorkshopId": wid, "Stage": "download", "Detail": "workshop directory missing"})
            continue
        meta = parse_filelist(moddir)
        package_meta[wid] = meta
        subs = sorted(moddir.rglob("*.sub"))
        package_files[wid] = subs
        if not subs:
            failures.append({"WorkshopId": wid, "Stage": "sub_discovery", "Detail": "no .sub files"})
        for sp in subs:
            try:
                rows.append(scan_sub(sp, meta))
            except Exception as e:
                failures.append({"WorkshopId": wid, "Stage": "sub_parse", "Detail": f"{sp}: {type(e).__name__}: {e}"})

    fields = list(rows[0].keys()) if rows else [
        "WorkshopId","PackageName","ModVersion","GameVersion","SubFile","SubName","Classification"
    ]
    with (out / "FLEET_SUB_SCAN_RAW_V1.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    ff = ["WorkshopId","Stage","Detail"]
    with (out / "FLEET_SCAN_FAILURES_V1.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ff)
        w.writeheader()
        w.writerows(failures)

    package_shuttles = Counter()
    for r in rows:
        if r["Classification"] == "SHUTTLE":
            package_shuttles[r["WorkshopId"]] += 1

    players = []
    for r in rows:
        if r["Classification"] != "PLAYER_CANDIDATE":
            continue
        rr = dict(r)
        rr["PackageShuttleCount"] = package_shuttles[r["WorkshopId"]]
        rr["Role"] = role_for(rr, rr["PackageShuttleCount"])
        rr["VersionCompat"] = version_compat(rr.get("GameVersion", ""))
        rr["LocalizationStatus"] = localization_status(rr)
        rr["FleetScore"] = round(
            float(rr["CombatScore"]) * 1.25 +
            float(rr["ArmorScore"]) * 0.85 +
            float(rr["AutomationScore"]) * 0.55 +
            float(rr["SupportScore"]) * 0.55 +
            float(rr["CarrierScore"]) * 0.8 +
            float(rr["PowerScore"]) * 0.35 +
            float(rr["SizeScore"]) * 0.25 +
            float(rr["MobilityScore"]) * 0.35 +
            rr["PackageShuttleCount"] * 18,
            2,
        )
        players.append(rr)

    baseline = None
    for r in players:
        if r["WorkshopId"] == BASELINE_ID and BASELINE_NAME_TOKEN in r["SubName"]:
            baseline = r
            break
    if baseline is None:
        tsm = [r for r in players if r["WorkshopId"] == BASELINE_ID]
        if tsm:
            baseline = max(tsm, key=lambda x: x["FleetScore"])

    base_score = float(baseline["FleetScore"]) if baseline else 0.0
    for r in players:
        r["VsGuanwaiScore"] = round(float(r["FleetScore"]) - base_score, 2) if baseline else ""
        if r is baseline:
            r["Recommendation"] = "MAIN_BASELINE"
        elif r["VersionCompat"] == "OLDER_LINE":
            r["Recommendation"] = "HOLD_VERSION"
        elif r["FleetEnvironment"] == "MILITARY_CONFLICT":
            r["Recommendation"] = "HOLD_MILITARY_CONFLICT"
        elif r["MilitaryCompat"] == "EXTERNAL_MOD_REFS_REVIEW" and r["FleetEnvironment"] == "GENERIC":
            r["Recommendation"] = "HOLD_DEPENDENCY_REVIEW"
        elif r["FleetEnvironment"] == "EK_REMASTERED":
            r["Recommendation"] = "OPTIONAL_EK"
        else:
            r["Recommendation"] = "OPTIONAL"

    by_role = defaultdict(list)
    by_role_ek = defaultdict(list)
    for r in players:
        if r["Recommendation"] == "OPTIONAL":
            by_role[r["Role"]].append(r)
        elif r["Recommendation"] == "OPTIONAL_EK":
            by_role_ek[r["Role"]].append(r)
    for role, rs in by_role.items():
        rs.sort(key=lambda x: float(x["FleetScore"]), reverse=True)
        for r in rs[:2]:
            r["Recommendation"] = "MAIN"
    for role, rs in by_role_ek.items():
        rs.sort(key=lambda x: float(x["FleetScore"]), reverse=True)
        for r in rs[:2]:
            r["Recommendation"] = "MAIN_EK"

    players.sort(key=lambda x: float(x["FleetScore"]), reverse=True)
    pfields = list(players[0].keys()) if players else fields + ["PackageShuttleCount","Role","FleetScore","VsGuanwaiScore","Recommendation"]
    with (out / "FLEET_PLAYER_SUBS_V1.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=pfields)
        w.writeheader()
        w.writerows(players)

    summaries = []
    for wid in target_ids:
        wr = [r for r in rows if r["WorkshopId"] == wid]
        pr = [r for r in players if r["WorkshopId"] == wid]
        meta = package_meta.get(wid, {})
        best = max(pr, key=lambda x: float(x["FleetScore"])) if pr else None
        summaries.append({
            "WorkshopId": wid,
            "PackageName": meta.get("package_name", ""),
            "ModVersion": meta.get("modversion", ""),
            "GameVersion": meta.get("gameversion", ""),
            "SubFiles": len(package_files.get(wid, [])),
            "ParsedSubs": len(wr),
            "PlayerCandidates": len(pr),
            "Shuttles": sum(1 for r in wr if r["Classification"] == "SHUTTLE"),
            "NonPlayer": sum(1 for r in wr if r["Classification"] in ("NON_PLAYER","AI_CONTROLLED")),
            "BestPlayerSub": best["SubName"] if best else "",
            "BestFleetScore": best["FleetScore"] if best else "",
            "CNTextFiles": meta.get("cn_text_files", 0),
            "ContentTypes": meta.get("content_types", ""),
        })
    sf = list(summaries[0].keys()) if summaries else ["WorkshopId"]
    with (out / "FLEET_WORKSHOP_SUMMARY_V1.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=sf)
        w.writeheader()
        w.writerows(summaries)

    report = [
        "# Fleet entity audit V1",
        "",
        f"- Workshop roots requested: **{len(target_ids)}**",
        f"- Roots downloaded with directories: **{sum((workshop_root / x).exists() for x in target_ids)}**",
        f"- .sub files parsed: **{len(rows)}**",
        f"- player-candidate .sub files: **{len(players)}**",
        f"- failures / missing evidence records: **{len(failures)}**",
        f"- target game version: **{TARGET_VERSION}**",
        "",
    ]
    if baseline:
        report += [
            "## Guanwai baseline",
            "",
            f"- Resolved actual baseline: **{baseline['SubName']}** from Workshop **{baseline['WorkshopId']}**.",
            f"- FleetScore: **{baseline['FleetScore']}**; turrets {baseline['TurretCount']} (large {baseline['LargeTurretCount']}), "
            f"docking ports {baseline['DockingPortCount']}, logic items {baseline['LogicItemCount']}, "
            f"engine-force evidence {baseline['EngineForceTotal']}.",
            "",
        ]
    else:
        report += [
            "## Guanwai baseline",
            "",
            "- **Not resolved in this batch.** T.S.M download/parse evidence must be inspected before using any substitute baseline.",
            "",
        ]

    report += [
        "## Highest-scoring player candidates",
        "",
        "| Rec | Role | Workshop | Submarine | Score | vs 关外 | Turrets | Large | Docks | Logic | Game | Version | Env | 中文 |",
        "|---|---|---:|---|---:|---:|---:|---:|---:|---:|---|---|---|---|",
    ]
    for r in players[:30]:
        report.append(
            f"| {r['Recommendation']} | {r['Role']} | {r['WorkshopId']} | {r['SubName'].replace('|','/')} | "
            f"{r['FleetScore']} | {r['VsGuanwaiScore']} | {r['TurretCount']} | {r['LargeTurretCount']} | "
            f"{r['DockingPortCount']} | {r['LogicItemCount']} | {r['GameVersion']} | {r['VersionCompat']} | "
            f"{r['FleetEnvironment']} | {r['LocalizationStatus']} |"
        )

    report += [
        "",
        "## Interpretation rules",
        "",
        "- MAIN is a first-pass entity-backed fleet slot, not a final gameplay acceptance.",
        "- OPTIONAL is entity-valid but currently redundant or lower-scoring within its role.",
        "- HOLD_VERSION / HOLD_DEPENDENCY_REVIEW / HOLD_MILITARY_CONFLICT require explicit compatibility work before activation.",
        "- GameVersion 1.15.33.x is treated as the current 1.15 line for static audit; exact 1.15.34.1 remains separately marked.",
        "- Speed is represented by engine-force and a size-normalized mobility index; no fake km/h is inferred without runtime physics.",
        "- Military compatibility is conservative: external ModDir references are held for dependency review; sub-only packages are low override risk.",
        "",
        "Successor work: expand the download batch from the full roster, inspect top role winners, and build a stable battleship/carrier/attack/support fleet profile.",
    ]
    (out / "FLEET_REPORT_V1.md").write_text("\n".join(report) + "\n", encoding="utf-8")

    status = {
        "target_version": TARGET_VERSION,
        "requested_roots": len(target_ids),
        "downloaded_roots": sum((workshop_root / x).exists() for x in target_ids),
        "parsed_subs": len(rows),
        "player_candidates": len(players),
        "failures": len(failures),
        "guanwai_resolved": bool(baseline),
        "guanwai_name": baseline["SubName"] if baseline else None,
        "guanwai_score": baseline["FleetScore"] if baseline else None,
        "main_count": sum(str(r["Recommendation"]).startswith("MAIN") for r in players),
        "optional_count": sum(str(r["Recommendation"]).startswith("OPTIONAL") for r in players),
        "hold_count": sum(str(r["Recommendation"]).startswith("HOLD") for r in players),
    }
    (out / "STATUS_V1.json").write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(status, ensure_ascii=False))


if __name__ == "__main__":
    main()
