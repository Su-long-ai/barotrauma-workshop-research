#!/usr/bin/env python3
"""Barotrauma Workshop localization/version/dependency closure auditor.

Subcommands:
  targets  Build a deterministic target list from the current collection manifest.
  audit    Inspect downloaded Workshop packages for text/localization/code-visible strings.
  merge    Merge shard reports into closure tables and a pure-text patchability queue.

Standard-library only so it can run on GitHub-hosted runners without extra packages.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import html
import json
import pathlib
import re
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

APPID = "602960"
GAME_VERSION = "1.15.34.1"
ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = ROOT / "projects" / "localization_closure_2026-12-08"
SOURCE = ROOT / "projects" / "latest_unrestricted_cn_2026-12-07"
MANIFEST = SOURCE / "collection" / "COLLECTION_MANIFEST_FINAL_V1.csv"

WORKSHOP_SUPPORT_LINKS = {
    "3169653196": ["2861028841"],  # Anomalous Artefacts <- aggregate CN upstream
    "3847199015": ["3850639038"],  # Barotrauma 3D <- CN patch
    "3231293294": ["3638836658"],  # BetterHealthUI <- CN patch
    "3744761298": ["3850130219"],  # Neurotrauma CS <- addons CN patch
    "3279470465": ["3272104490"],  # Baroverhaul <- CN localization
    "3755729681": ["3816533832"],  # Tactical Sonar <- CN patch
    "2510534927": ["3659141035"],  # AVP <- CN patch
    "2764968387": ["3736991687"],  # Enhanced Armaments <- CN patch
    "3028141718": ["3775883833"],  # Combat Overhaul Legacy <- CN patch
    "2518816103": ["3073925793"],  # Barotraumatic <- CN patch
}

LOCAL_SUPPORT_LINKS = {
    "3428506670": [
        ("local:QYZ_XCOM_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_XCOM_CN_Delta_1.0"),
    ],
    "2499918466": [
        ("local:QYZ_BaroCraftables_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_BaroCraftables_CN_Delta_1.0"),
    ],
    "3725585101": [
        ("local:QYZ_Level_Catchup_Crew_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_Level_Catchup_Crew_CN_Delta_1.0"),
    ],
    "2895083880": [
        ("local:QYZ_Ssparky_Gunnery_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_Ssparky_Gunnery_CN_Delta_1.0"),
    ],
    "3574799606": [
        ("local:QYZ_More_Orders_CN_Delta_1.2.2", "projects/latest_unrestricted_cn_2026-12-07/local_support/QYZ_More_Orders_CN_Delta_1.2.2"),
    ],
    "3748775860": [
        ("local:QYZ_Medical_Icons_CN_Delta_2.1.1", "projects/latest_unrestricted_cn_2026-12-07/local_support/QYZ_Medical_Icons_CN_Delta_2.1.1"),
    ],
    "2184257427": [
        ("local:QYZ_New_Wrecks_CN_Runtime_1.0", "projects/localization_closure_2026-12-08/support/QYZ_New_Wrecks_CN_Runtime_1.0"),
    ],
    "3169653196": [
        ("local:QYZ_AA_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_AA_CN_Delta_1.0"),
    ],
    "3797834409": [
        ("local:QYZ_XCOM_AlienAI_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_XCOM_AlienAI_CN_Delta_1.0"),
    ],
    "2542258497": [
        ("local:QYZ_AVP_Predators_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_AVP_Predators_CN_Delta_1.0"),
    ],
    "3637873201": [
        ("local:QYZ_EvilFish_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_EvilFish_CN_Delta_1.0"),
    ],
    "3847124130": [
        ("local:QYZ_ConditionBars_Fixed_CN_Delta_1.1", "projects/latest_unrestricted_cn_2026-12-07/local_support/QYZ_ConditionBars_Fixed_CN_Delta_1.1"),
    ],
    "3114087512": [
        ("local:QYZ_ImmersiveRepairs_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_ImmersiveRepairs_CN_Delta_1.0"),
    ],
    "2976013863": [
        ("local:QYZ_FFE_CN_Delta_1.6.12", "projects/latest_unrestricted_cn_2026-12-07/local_support/QYZ_FFE_CN_Delta_1.6.12"),
    ],
    "3516482057": [
        ("local:QYZ_Tidebreaker_CN_Delta_1.0.59", "projects/latest_unrestricted_cn_2026-12-07/local_support/QYZ_Tidebreaker_CN_Delta_1.0.59"),
    ],
    "3847333999": [
        ("local:QYZ_BetterThenStatic_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_BetterThenStatic_CN_Delta_1.0"),
    ],
    "3279470465": [
        ("local:QYZ_Baroverhaul_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_Baroverhaul_CN_Delta_1.0"),
    ],
    "3218219821": [
        ("local:QYZ_ARE_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_ARE_CN_Delta_1.0"),
    ],
    "3022590499": [
        ("local:QYZ_Derelicts_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_Derelicts_CN_Delta_1.0"),
    ],
    "3696204435": [
        ("local:QYZ_MCFE_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_MCFE_CN_Delta_1.0"),
    ],
    "2559634234": [
        ("workshop:3852323337", "projects/latest_unrestricted_cn_2026-12-07/workshop_publish_staging/QYZ_ModSettings_CN_Delta_1.0"),
    ],
    "3621263586": [
        ("workshop:3852323337", "projects/latest_unrestricted_cn_2026-12-07/workshop_publish_staging/QYZ_ModSettings_CN_Delta_1.0"),
    ],
    "2764968387": [
        ("local:QYZ_EA_CN_Delta_1.46", "projects/localization_closure_2026-12-08/support/QYZ_EA_CN_Delta_1.46"),
    ],
    "2518816103": [
        ("local:QYZ_BT_CN_Delta_1.0.282", "projects/latest_unrestricted_cn_2026-12-07/local_support/QYZ_BT_CN_Delta_1.0.282"),
    ],
    "3231293294": [
        ("local:QYZ_BetterHealthUI_CN_Delta_2.3.0.2", "projects/latest_unrestricted_cn_2026-12-07/local_support/QYZ_BetterHealthUI_CN_Delta_2.3.0.2"),
    ],
    "3028141718": [
        ("local:QYZ_COL_CN_Delta_1.2", "projects/latest_unrestricted_cn_2026-12-07/local_support/QYZ_COL_CN_Delta_1.2"),
    ],
    "2995424153": [
        ("local:QYZ_EK_Armory_CN_Delta_1.0.83", "projects/latest_unrestricted_cn_2026-12-07/local_support/QYZ_EK_Armory_CN_Delta_1.0.83"),
    ],
    "3000949045": [
        ("local:QYZ_EK_Gunnery_CN_Delta_1.0.39", "projects/latest_unrestricted_cn_2026-12-07/local_support/QYZ_EK_Gunnery_CN_Delta_1.0.39"),
    ],
    "3008781099": [
        ("local:QYZ_EK_Utilities_CN_Delta_1.0.50", "projects/latest_unrestricted_cn_2026-12-07/local_support/QYZ_EK_Utilities_CN_Delta_1.0.50"),
    ],
    "3744761298": [
        ("local:QYZ_NTCS_CN_Delta_2.0.18", "projects/latest_unrestricted_cn_2026-12-07/local_support/QYZ_NTCS_CN_Delta_2.0.18"),
    ],
    "3822006749": [
        ("local:QYZ_Kubek_CN_Full_3.5.5", "projects/localization_closure_2026-12-08/support/QYZ_Kubek_CN_Full_3.5.5"),
    ],
    "2852411866": [
        ("local:QYZ_TSM_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_TSM_CN_Delta_1.0"),
    ],
    "3385888221": [
        ("local:QYZ_U1211_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_U1211_CN_Delta_1.0"),
    ],
    "3012187347": [
        ("local:QYZ_EK_Dockyard_CN_Delta_1.0", "projects/localization_closure_2026-12-08/support/QYZ_EK_Dockyard_CN_Delta_1.0"),
    ],
}

REFERENCE_TRANSLATION_LINKS = {
    "3169653196": ["2861028841"],
    "2976013863": ["2986006411", "2861028841"],
}

PRIORITY_OPTIONAL_GROUPS = {
    "CLIENT_3D", "CLIENT_UI", "CREATURE_ASTROBIOLOGY", "JOBS_EXTENDED",
    "MEDICAL_NTCS", "OVERHAUL_BAROVERHAUL", "PERFORMANCE_AGGRESSIVE",
    "PROFILE_AI_REVIEW", "SONAR_REAL", "SONAR_TACTICAL", "THEME_AVP",
    "THEME_TOUHOU", "WEAPON_B_EK_DEFINITIVE", "WEAPON_C_EK_REMASTERED",
    "WEAPON_D_COL", "WEAPON_VWO", "WORLD_PIRATES", "WORLD_WRECKS",
    "WORLD_NO_DLC", "DEFAULT_CANDIDATE_REVIEW", "WORLD_CONTENT_REVIEW",
    "WEAPON_CONTENT_REVIEW", "PROFILE_SUBMARINE",
}

VISIBLE_XML_ATTRS = {
    "name", "displayname", "description", "text", "tooltip", "header", "label",
    "title", "message", "help", "hint", "buttontext", "button", "prompt",
    "warning", "infotext", "conditiontext", "objective", "objectivetext",
    "successmessage", "failuremessage", "dialog", "dialogue", "question",
}
CODE_UI_MARKERS = re.compile(
    r"(?:GUI(?:TextBlock|MessageBox|Button|Frame|ListBox|Canvas)?|TextBlock|CreateText|"
    r"CreateMessageBox|CreateButton|AddMessage|ChatMessage|tooltip|SetText|\.Text\b)", re.I
)
CODE_NON_UI = re.compile(
    r"(?:DebugConsole|Console[.]|print|logger|logging|session log|diagnostic|telemetry|io[.]|File[.])", re.I
)
ASCII_WORDS = re.compile(r"[A-Za-z]{3,}")
HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
PLACEHOLDER = re.compile(
    r"(?:"
    r"\{(?:[A-Za-z_][A-Za-z0-9_.:-]*|\d+)(?::[^{}\n]+)?\}"
    r"|\[[A-Za-z_][A-Za-z0-9_.:-]*\]"
    r"|%(?:\d+\$)?[-+#0-9.]*[sdif](?![A-Za-z])"
    r"|%\([A-Za-z_][A-Za-z0-9_.:-]*\)[sdif](?![A-Za-z])"
    r"|\$\{?[_A-Za-z]\w*\}?"
    r"|~[_A-Za-z][^~\n]*~"
    r")"
)
RUNTIME_BRACKET_NAMES = {
    "amount", "attacker", "character", "choices", "container", "count", "crewmember",
    "current", "displayname", "dist", "identifier", "item", "limb", "location",
    "location1", "location2", "name", "n", "number", "order", "page", "patient",
    "percentage", "place", "player", "range", "reward", "room", "side", "species",
    "submarine", "target", "time", "value", "victim",
}
QUOTED = re.compile(r"""(?P<q>["'])(?P<s>(?:\\.|(?!\1).){2,400}?)(?P=q)""")
FILELIKE = re.compile(r"(?:[/\\]|\.xml\b|\.png\b|\.jpg\b|\.ogg\b|\.wav\b|\.lua\b|\.cs\b|^[A-Za-z0-9_.:-]+$)", re.I)
LOCALIZATION_KEYLIKE = re.compile(r"^(?:[a-z0-9_.:-]+|\[[a-z0-9_.:-]+\]|@[a-z0-9_.:-]+)$", re.I)

def utcnow() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()

def read_csv(path: pathlib.Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write_csv(path: pathlib.Path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

def tagname(t: str) -> str:
    return t.split("}")[-1]

def parse_xml(path: pathlib.Path):
    try:
        return ET.parse(path)
    except Exception:
        return None

def resolve_mod_path(moddir: pathlib.Path, value: str) -> pathlib.Path:
    s = (value or "").replace("\\", "/")
    s = re.sub(r"^%ModDir%/?", "", s, flags=re.I)
    return moddir / pathlib.PurePosixPath(s)

def lang_of(root) -> str:
    blob = " ".join(str(v) for k, v in root.attrib.items()
                    if k.lower() in ("language", "translatedname", "name")).lower()
    if any(x in blob for x in ("simplifiedchinese", "simplified chinese", "schinese", "简体", "chinese (simplified)")):
        return "zh-Hans"
    if "traditional" in blob or "繁體" in blob or "繁体" in blob:
        return "zh-Hant"
    if "english" in blob:
        return "en"
    if "chinese" in blob:
        return "zh"
    return "unknown"

def normalized_placeholders(s: str):
    out = []
    for token in PLACEHOLDER.findall(s or ""):
        if token.startswith("[") and token.endswith("]"):
            inner = token[1:-1]
            low = inner.lower()
            if low not in RUNTIME_BRACKET_NAMES and not re.fullmatch(r"location\d+", low):
                continue
        out.append(token)
    return sorted(set(out))

def likely_visible_literal(s: str) -> bool:
    s = html.unescape((s or "").strip())
    if len(s) < 3 or len(s) > 500:
        return False
    if LOCALIZATION_KEYLIKE.fullmatch(s) and " " not in s:
        return False
    if FILELIKE.search(s) and " " not in s:
        return False
    if not ASCII_WORDS.search(s):
        return False
    alpha = sum(c.isalpha() for c in s)
    return alpha >= 4

def likely_visible_any_language(s: str) -> bool:
    s = html.unescape((s or "").strip())
    if len(s) < 2 or len(s) > 500:
        return False
    if FILELIKE.search(s) and " " not in s:
        return False
    if HAN.search(s):
        return True
    return likely_visible_literal(s)

def version_state(value: str) -> str:
    value = (value or "").strip()
    if not value:
        return "UNKNOWN"
    if value == GAME_VERSION:
        return "EXACT"
    nums = [int(x) for x in re.findall(r"\d+", value)]
    target = [int(x) for x in GAME_VERSION.split(".")]
    if len(nums) >= 2 and nums[:2] == target[:2]:
        return "CURRENT_1_15_LINE"
    return "LEGACY_HEADER_RUNTIME_GATE"

def collect_text_maps(moddir: pathlib.Path, filelist):
    langs = defaultdict(dict)
    files = []
    if filelist is None:
        return langs, files
    for el in filelist.getroot().iter():
        if tagname(el.tag).lower() != "text" or not el.attrib.get("file"):
            continue
        p = resolve_mod_path(moddir, el.attrib["file"])
        tr = parse_xml(p) if p.exists() else None
        if tr is None:
            files.append({"path": str(p.relative_to(moddir)).replace("\\", "/"), "language": "PARSE_ERROR", "entries": 0})
            continue
        rr = tr.getroot()
        lang = lang_of(rr)
        n = 0
        for node in rr.iter():
            if node is rr or len(list(node)) > 0:
                continue
            key = node.attrib.get("identifier") or tagname(node.tag)
            val = "".join(node.itertext()).strip()
            if key:
                langs[lang][key] = val
                n += 1
        files.append({"path": str(p.relative_to(moddir)).replace("\\", "/"), "language": lang, "entries": n})
    return langs, files

def scan_xml_literals(moddir: pathlib.Path):
    hits = []
    parse_errors = []
    for p in moddir.rglob("*.xml"):
        if p.name.lower() == "filelist.xml":
            continue
        tr = parse_xml(p)
        rel = str(p.relative_to(moddir)).replace("\\", "/")
        if tr is None:
            parse_errors.append(rel)
            continue
        for el in tr.getroot().iter():
            for k, v in el.attrib.items():
                if k.lower() in VISIBLE_XML_ATTRS and likely_visible_literal(v):
                    hits.append({"file": rel, "kind": "xml_attr:" + k, "text": v[:500]})
            if len(list(el)) == 0:
                text = "".join(el.itertext()).strip()
                if tagname(el.tag).lower() in VISIBLE_XML_ATTRS and likely_visible_literal(text):
                    hits.append({"file": rel, "kind": "xml_node:" + tagname(el.tag), "text": text[:500]})
    return hits, parse_errors

def scan_code_literals(moddir: pathlib.Path):
    hits = []
    for ext in ("*.lua", "*.cs"):
        for p in moddir.rglob(ext):
            try:
                raw = p.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            rel = str(p.relative_to(moddir)).replace("\\", "/")
            for i, line in enumerate(raw.splitlines(), 1):
                if not CODE_UI_MARKERS.search(line) or CODE_NON_UI.search(line):
                    continue
                for m in QUOTED.finditer(line):
                    literal = m.group("s")
                    if likely_visible_literal(literal):
                        hits.append({"file": rel, "line": i, "kind": p.suffix.lower()[1:], "text": literal[:500]})
    return hits

SUB_VISIBLE_ATTRS = {
    "text", "displayname", "description", "tooltip", "label", "message",
    "title", "header", "help", "hint", "buttontext", "prompt", "warning",
}

def scan_sub_literals(moddir: pathlib.Path):
    english = []
    chinese = []
    parse_errors = []
    parsed = 0
    for p in moddir.rglob("*.sub"):
        rel = str(p.relative_to(moddir)).replace("\\", "/")
        try:
            raw = p.read_bytes()
            if raw[:2] == b"\x1f\x8b":
                raw = gzip.decompress(raw)
            root = ET.fromstring(raw.decode("utf-8", "replace"))
            parsed += 1
        except Exception as exc:
            parse_errors.append({"file": rel, "error": repr(exc)[:300]})
            continue
        values = []
        root_name = (root.attrib.get("name") or "").strip()
        if root_name:
            values.append({
                "kind": "submarine_name", "value": root_name, "tag": tagname(root.tag),
                "identifier": root.attrib.get("identifier", ""),
                "ignore_localization": root.attrib.get("ignorelocalization", ""),
            })
        for el in root.iter():
            attrs_lower = {str(k).lower(): v for k, v in el.attrib.items()}
            for key, value in el.attrib.items():
                if key.lower() in SUB_VISIBLE_ATTRS:
                    values.append({
                        "kind": "sub_attr:" + key,
                        "value": value,
                        "tag": tagname(el.tag),
                        "identifier": attrs_lower.get("identifier", ""),
                        "ignore_localization": attrs_lower.get("ignorelocalization", ""),
                    })
        seen = set()
        for entry in values:
            kind = entry["kind"]
            value = html.unescape((entry["value"] or "").strip())
            token = (kind, value, entry.get("tag", ""), entry.get("identifier", ""))
            if token in seen or not likely_visible_any_language(value):
                continue
            seen.add(token)
            hit = {
                "file": rel,
                "submarine": root_name,
                "kind": kind,
                "tag": entry.get("tag", ""),
                "identifier": entry.get("identifier", ""),
                "ignore_localization": entry.get("ignore_localization", ""),
                "text": value[:500],
            }
            if HAN.search(value):
                chinese.append(hit)
            elif ASCII_WORDS.search(value):
                english.append(hit)
    return {
        "parsed": parsed,
        "parse_errors": parse_errors[:300],
        "english_hits": english[:1000],
        "english_count": len(english),
        "chinese_hits": chinese[:1000],
        "chinese_count": len(chinese),
    }

def extract_filelist_metadata(filelist):
    if filelist is None:
        return {}
    r = filelist.getroot()
    return {
        "title": r.attrib.get("name", ""),
        "gameversion": r.attrib.get("gameversion", ""),
        "modversion": r.attrib.get("modversion", ""),
        "corepackage": r.attrib.get("corepackage", ""),
    }

def scan_filelist_overrides(filelist):
    if filelist is None:
        return []
    out = []
    for el in filelist.getroot().iter():
        attrs = {k.lower(): v for k, v in el.attrib.items()}
        if str(attrs.get("override", "")).lower() in ("true", "1") or "override" in tagname(el.tag).lower():
            out.append({"tag": tagname(el.tag), "file": attrs.get("file", ""), "override": attrs.get("override", "")})
    return out

def scan_filelist_dependencies(filelist):
    if filelist is None:
        return []
    out = []
    for el in filelist.getroot().iter():
        if tagname(el.tag).lower() != "dependency":
            continue
        attrs = {k.lower(): v for k, v in el.attrib.items()}
        ids = [x for x in re.split(r"[,;\\s]+", attrs.get("ids", "")) if x.isdigit()]
        out.append({
            "names": attrs.get("names", ""),
            "ids": ids,
            "order": attrs.get("order", ""),
            "optional": attrs.get("isoptional", ""),
        })
    return out

def load_local_support_sources():
    out = defaultdict(list)
    rows = []
    for root_id, specs in LOCAL_SUPPORT_LINKS.items():
        for label, rel in specs:
            moddir = ROOT / rel
            filelist = parse_xml(moddir / "filelist.xml")
            if filelist is None:
                rows.append({"RootWorkshopId": root_id, "Support": label, "Path": rel, "State": "MISSING_OR_INVALID"})
                continue
            langs, text_files = collect_text_maps(moddir, filelist)
            zh = {}
            for lang in ("zh-Hans", "zh", "zh-Hant"):
                if langs.get(lang):
                    zh.update(langs[lang])
            zh_nonempty = {k: v for k, v in zh.items() if (v or "").strip()}
            meta = extract_filelist_metadata(filelist)
            src = {
                "workshop_id": label,
                "chinese_key_names": sorted(zh_nonempty),
                "chinese_key_placeholders": {k: normalized_placeholders(v) for k, v in zh_nonempty.items()},
                "local_support_path": rel,
            }
            out[root_id].append(src)
            deps = scan_filelist_dependencies(filelist)
            rows.append({
                "RootWorkshopId": root_id,
                "Support": label,
                "Path": rel,
                "State": "OK",
                "PackageName": meta.get("title", ""),
                "GameVersion": meta.get("gameversion", ""),
                "ModVersion": meta.get("modversion", ""),
                "ChineseKeys": len(zh_nonempty),
                "TextFiles": len(text_files),
                "Dependencies": ";".join(
                    "%s:%s:%s" % (",".join(d.get("ids", [])), d.get("order", ""), d.get("names", ""))
                    for d in deps
                ),
            })
    return out, rows

def fetch_steam_page(wid: str):
    url = "https://steamcommunity.com/sharedfiles/filedetails/?id=" + wid + "&l=english"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=35) as resp:
            raw = resp.read().decode("utf-8", "replace")
    except Exception as e:
        return {"error": repr(e), "required_ids": [], "load_order_notes": []}
    blocks = []
    for pat in [
        r'<div[^>]+class="[^"]*requiredItemsContainer[^"]*"[^>]*>(.*?)</div>\s*</div>',
        r'Required Items(.*?)(?:Created by|See all|Popular Discussions|<div class="workshopItemDescription")',
    ]:
        m = re.search(pat, raw, re.I | re.S)
        if m:
            blocks.append(m.group(1))
    reqs = []
    for b in blocks:
        for rid in re.findall(r'(?:sharedfiles|workshop)/filedetails/\?id=(\d{6,12})', b, re.I):
            if rid != wid and rid not in reqs:
                reqs.append(rid)
    descm = re.search(r'<div class="workshopItemDescription"[^>]*>(.*?)</div>\s*</div>', raw, re.I | re.S)
    desc = ""
    if descm:
        desc = re.sub(r"<br\s*/?>", "\n", descm.group(1), flags=re.I)
        desc = re.sub(r"<[^>]+>", " ", desc)
        desc = html.unescape(desc)
        desc = re.sub(r"[ \t\r\f\v]+", " ", desc)
    notes = []
    for m in re.finditer(r'.{0,180}(?:load order|place .* above|place .* below|put .* above|put .* below|higher in the load order|lower in the load order|must be above|must be below).{0,300}', desc, re.I | re.S):
        t = re.sub(r"\s+", " ", m.group(0)).strip()
        if t and t not in notes:
            notes.append(t[:650])
    return {"error": "", "required_ids": reqs, "load_order_notes": notes[:20]}

def audit_one(rootdir: pathlib.Path, target):
    wid = target["WorkshopId"]
    moddir = rootdir / wid
    filelist = parse_xml(moddir / "filelist.xml") if moddir.exists() else None
    rec = {
        "workshop_id": wid,
        "manifest_title": target.get("FinalTitle", ""),
        "group": target.get("Group", ""),
        "activation": target.get("Activation", ""),
        "prior_chinese_state": target.get("ChineseState", ""),
        "downloaded": bool(filelist),
        "generated_utc": utcnow(),
    }
    if filelist is None:
        rec.update({"status": "DOWNLOAD_OR_FILELIST_FAILED"})
        return rec
    rec.update(extract_filelist_metadata(filelist))
    langs, text_files = collect_text_maps(moddir, filelist)
    en = langs.get("en", {})
    zh = {}
    for k in ("zh-Hans", "zh", "zh-Hant"):
        if langs.get(k):
            zh.update(langs[k])
    en_keys = set(en)
    zh_keys = set(zh)
    zh_nonempty = {k for k, v in zh.items() if (v or "").strip()}
    visible_en = {k for k, v in en.items() if (v or "").strip()}
    missing = sorted(visible_en - zh_nonempty)
    placeholder_mismatch = []
    for k in sorted(visible_en & zh_nonempty):
        a, b = normalized_placeholders(en.get(k, "")), normalized_placeholders(zh.get(k, ""))
        if a != b:
            placeholder_mismatch.append({"key": k, "english": a, "chinese": b, "en_value": en.get(k, "")[:250], "zh_value": zh.get(k, "")[:250]})
    xml_hits, parse_errors = scan_xml_literals(moddir)
    code_hits = scan_code_literals(moddir)
    sub_scan = scan_sub_literals(moddir)
    steam = fetch_steam_page(wid)
    rec.update({
        "status": "AUDITED",
        "text_files": text_files,
        "languages": {k: len(v) for k, v in langs.items()},
        "english_keys": len(en_keys),
        "visible_english_keys": len(visible_en),
        "chinese_keys": len(zh_keys),
        "chinese_nonempty_keys": len(zh_nonempty),
        "blank_chinese_keys": sorted(k for k in zh_keys if k not in zh_nonempty),
        "visible_english_key_names": sorted(visible_en),
        "chinese_key_names": sorted(zh_nonempty),
        "visible_english_placeholders": {k: normalized_placeholders(en.get(k, "")) for k in sorted(visible_en)},
        "chinese_key_placeholders": {k: normalized_placeholders(zh.get(k, "")) for k in sorted(zh_nonempty)},
        "visible_key_coverage": round(len(visible_en & zh_nonempty) / len(visible_en), 6) if visible_en else None,
        "visible_english_values": ({k: en.get(k, "") for k in sorted(visible_en)}
                                   if wid in REFERENCE_TRANSLATION_LINKS else {}),
        "chinese_values": ({k: zh.get(k, "") for k in sorted(zh_nonempty)}
                           if target.get("Activation", "") == "REFERENCE_TRANSLATION" else {}),
        "missing_visible_keys": missing,
        "missing_visible_english": {k: en.get(k, "")[:700] for k in missing[:500]},
        "placeholder_mismatches": placeholder_mismatch[:300],
        "xml_visible_literal_hits": xml_hits[:1000],
        "xml_visible_literal_count": len(xml_hits),
        "code_visible_literal_hits": code_hits[:1000],
        "code_visible_literal_count": len(code_hits),
        "xml_parse_errors": parse_errors[:300],
        "sub_files_parsed": sub_scan["parsed"],
        "sub_parse_errors": sub_scan["parse_errors"],
        "sub_visible_english_hits": sub_scan["english_hits"],
        "sub_visible_english_count": sub_scan["english_count"],
        "sub_visible_chinese_hits": sub_scan["chinese_hits"],
        "sub_visible_chinese_count": sub_scan["chinese_count"],
        "override_entries": scan_filelist_overrides(filelist)[:300],
        "filelist_dependencies": scan_filelist_dependencies(filelist),
        "required_ids": steam["required_ids"],
        "load_order_notes": steam["load_order_notes"],
        "steam_page_error": steam["error"],
        "game_version_target": GAME_VERSION,
        "gameversion_exact": rec.get("gameversion", "") == GAME_VERSION,
        "version_state": version_state(rec.get("gameversion", "")),
    })
    if zh_nonempty and not missing and not placeholder_mismatch and not code_hits:
        rec["closure_state"] = "TEXT_CLOSED"
    elif missing and not code_hits:
        rec["closure_state"] = "PURE_TEXT_PATCHABLE"
    elif code_hits:
        rec["closure_state"] = "CODE_UI_REVIEW"
    elif not en_keys and not xml_hits and not code_hits:
        rec["closure_state"] = "LOW_TEXT_STATIC_OK"
    else:
        rec["closure_state"] = "REVIEW"
    return rec

def cmd_targets(args):
    rows = read_csv(MANIFEST)
    external = BASE / "EXTERNAL_TARGETS.csv"
    extra = read_csv(external) if external.exists() else []

    merged = {}
    order = []
    for r in rows:
        wid = r.get("WorkshopId", "")
        if not wid:
            continue
        merged[wid] = dict(r)
        order.append(wid)

    external_ids = set()
    for r in extra:
        wid = r.get("WorkshopId", "")
        if not wid:
            continue
        external_ids.add(wid)
        if wid not in merged:
            merged[wid] = {}
            order.append(wid)
        for k, v in r.items():
            if v not in (None, ""):
                merged[wid][k] = v

    selected = []
    finalized_prefixes = ("MAIN", "OPTIONAL", "EXPERIMENTAL", "DEPENDENCY")
    for wid in order:
        r = merged[wid]
        act = r.get("Activation", "")
        group = r.get("Group", "")
        external_finalized = (
            wid in external_ids
            and (act.startswith(finalized_prefixes) or act == "WITH_ROOT")
            and not act.startswith(("HOLD", "REJECT"))
        )
        include = (
            args.scope == "all"
            or act in {"DEFAULT", "DEFAULT_TEST", "WITH_ROOT", "WATCH_CN"}
            or external_finalized
            or (act.startswith("OPTIONAL") and group in PRIORITY_OPTIONAL_GROUPS)
        )
        if include:
            selected.append(r)
    selected.sort(key=lambda r: (r.get("Activation", ""), r.get("Group", ""), r.get("FinalTitle", ""), r.get("WorkshopId", "")))
    out = pathlib.Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"generated_utc": utcnow(), "scope": args.scope, "count": len(selected), "targets": selected}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"scope": args.scope, "count": len(selected), "output": str(out)}, ensure_ascii=False))

def cmd_audit(args):
    target_doc = json.loads(pathlib.Path(args.targets).read_text(encoding="utf-8"))
    targets = target_doc["targets"]
    shard_targets = [r for i, r in enumerate(targets) if i % args.shards == args.shard]
    steamroot = pathlib.Path(args.steamlib) / "steamapps" / "workshop" / "content" / APPID
    report = {"generated_utc": utcnow(), "scope": target_doc.get("scope"), "shard": args.shard, "shards": args.shards, "targets": []}
    for i, t in enumerate(shard_targets, 1):
        print("AUDIT %s/%s %s %s" % (i, len(shard_targets), t.get("WorkshopId"), t.get("FinalTitle")), flush=True)
        report["targets"].append(audit_one(steamroot, t))
    out = pathlib.Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

def classify_cn(rec):
    if rec.get("status") != "AUDITED":
        return "DOWNLOAD_FAILED"
    state = rec.get("closure_state")
    if state == "TEXT_CLOSED":
        return "CLOSED"
    if state == "LOW_TEXT_STATIC_OK":
        return "LOW_TEXT_OK"
    if state == "PURE_TEXT_PATCHABLE":
        return "PATCHABLE_TEXT"
    if state == "CODE_UI_REVIEW":
        return "CODE_UI_BLOCKER"
    return "REVIEW"

def cmd_merge(args):
    paths = sorted(pathlib.Path(args.input).rglob("*.json"))
    recs = []
    input_scopes = set()
    for p in paths:
        try:
            doc = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if doc.get("scope"):
            input_scopes.add(doc.get("scope"))
        recs.extend(doc.get("targets", []))
    audit_scope = "all" if "all" in input_scopes else ("priority" if "priority" in input_scopes else "unknown")
    known_catalog_ids = {
        r.get("WorkshopId", "") for r in read_csv(MANIFEST) if r.get("WorkshopId")
    }
    external_catalog = BASE / "EXTERNAL_TARGETS.csv"
    if external_catalog.exists():
        known_catalog_ids.update(
            r.get("WorkshopId", "") for r in read_csv(external_catalog) if r.get("WorkshopId")
        )
    byid = {r["workshop_id"]: r for r in recs}
    recs = sorted(byid.values(), key=lambda r: (r.get("activation", ""), r.get("group", ""), r.get("manifest_title", ""), r["workshop_id"]))

    support_binding_path = BASE / "SUPPORT_BINDINGS.csv"
    support_binding_rows = read_csv(support_binding_path) if support_binding_path.exists() else []
    support_bindings = {
        r.get("RootWorkshopId", ""): r for r in support_binding_rows if r.get("RootWorkshopId")
    }

    manual_path = BASE / "MANUAL_UI_REVIEW.csv"
    manual_rows = read_csv(manual_path) if manual_path.exists() else []
    manual_ui = {r.get("WorkshopId", ""): r for r in manual_rows if r.get("WorkshopId")}
    manual_code_ok = {"CN_HARDCODED_OK", "CN_BILINGUAL_OK", "DIAGNOSTIC_ONLY", "DYNAMIC_OR_TRANSLATED_OK"}

    runtime_path = BASE / "RUNTIME_EVIDENCE.csv"
    runtime_rows = read_csv(runtime_path) if runtime_path.exists() else []
    runtime_evidence = {r.get("WorkshopId", ""): r for r in runtime_rows if r.get("WorkshopId")}

    manual_order_path = BASE / "MANUAL_LOAD_ORDER.csv"
    manual_order_rows = read_csv(manual_order_path) if manual_order_path.exists() else []

    conflict_path = BASE / "MANUAL_CONFLICT_RULES.csv"
    conflict_rows = read_csv(conflict_path) if conflict_path.exists() else []

    fleet_subtext_path = BASE / "FLEET_SUB_TEXT_OVERRIDES.csv"
    fleet_subtext_rows = read_csv(fleet_subtext_path) if fleet_subtext_path.exists() else []
    fleet_subtext_overrides = {
        r.get("WorkshopId", ""): r for r in fleet_subtext_rows if r.get("WorkshopId")
    }

    semantic_subtext_path = BASE / "SUBTEXT_SEMANTIC_REVIEW.csv"
    semantic_subtext_rows = read_csv(semantic_subtext_path) if semantic_subtext_path.exists() else []
    semantic_subtext = {
        r.get("WorkshopId", ""): r for r in semantic_subtext_rows if r.get("WorkshopId")
    }

    external_path = BASE / "EXTERNAL_TARGETS.csv"
    external_rows = read_csv(external_path) if external_path.exists() else []
    external_ids = {r.get("WorkshopId", "") for r in external_rows if r.get("WorkshopId")}

    mandatory_gap_by_root = defaultdict(list)
    dependency_scope_incomplete_by_root = defaultdict(list)
    steam_gap_by_root = defaultdict(list)
    dep_graph = defaultdict(set)
    for rec in recs:
        root_id = rec["workshop_id"]
        for dep in rec.get("filelist_dependencies", []):
            optional = str(dep.get("optional", "")).strip().lower() in {"true", "1", "yes"}
            dep_ids = list(dep.get("ids", []))
            available_ids = [
                rid for rid in dep_ids
                if byid.get(rid) is not None and byid[rid].get("status") == "AUDITED"
            ]
            if not optional:
                if available_ids:
                    # Barotrauma Dependency ids/names are alternative package identities.
                    # One audited alternative satisfies the dependency; do not require every ID.
                    for rid in available_ids:
                        dep_graph[root_id].add(rid)
                elif dep_ids:
                    # In a priority audit, a known package can simply be outside this run's
                    # target set. Only call it a hard gap if the alternatives are unknown,
                    # or if an audited record exists but failed.
                    audited_failed = any(rid in byid for rid in dep_ids)
                    known_but_unscanned = any(rid in known_catalog_ids for rid in dep_ids)
                    token = "/".join(dep_ids)
                    if audited_failed or not known_but_unscanned or audit_scope == "all":
                        mandatory_gap_by_root[root_id].append(token)
                    else:
                        dependency_scope_incomplete_by_root[root_id].append(token)
        for rid in rec.get("required_ids", []):
            dep_rec = byid.get(rid)
            if dep_rec is None or dep_rec.get("status") != "AUDITED":
                steam_gap_by_root[root_id].append(rid)

    index = 0
    stack = []
    onstack = set()
    indices = {}
    lowlink = {}
    cycles = []
    def strongconnect(v):
        nonlocal index
        indices[v] = index
        lowlink[v] = index
        index += 1
        stack.append(v)
        onstack.add(v)
        for w in dep_graph.get(v, set()):
            if w not in dep_graph and w not in byid:
                continue
            if w not in indices:
                strongconnect(w)
                lowlink[v] = min(lowlink[v], lowlink[w])
            elif w in onstack:
                lowlink[v] = min(lowlink[v], indices[w])
        if lowlink[v] == indices[v]:
            component = []
            while stack:
                w = stack.pop()
                onstack.discard(w)
                component.append(w)
                if w == v:
                    break
            if len(component) > 1 or (len(component) == 1 and component[0] in dep_graph.get(component[0], set())):
                cycles.append(sorted(component))
    for node in sorted(set(dep_graph) | {x for vs in dep_graph.values() for x in vs}):
        if node not in indices:
            strongconnect(node)

    out = pathlib.Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    summary_rows = []
    code_rows = []
    patchable = []
    dep_edges = []

    workshop_supports_by_root = defaultdict(list)
    for root_id, support_ids in WORKSHOP_SUPPORT_LINKS.items():
        for support_id in support_ids:
            support = byid.get(support_id)
            if support:
                workshop_supports_by_root[root_id].append(support)
    reference_supports_by_root = defaultdict(list)
    for root_id, reference_ids in REFERENCE_TRANSLATION_LINKS.items():
        for reference_id in reference_ids:
            reference = byid.get(reference_id)
            if reference and reference.get("status") == "AUDITED":
                reference_supports_by_root[root_id].append(reference)
    local_supports_by_root, local_support_rows = load_local_support_sources()

    reference_translation_rows = []
    reference_translation_detail = []
    for root_id, reference_ids in REFERENCE_TRANSLATION_LINKS.items():
        root_rec = byid.get(root_id)
        root_visible = set(root_rec.get("visible_english_key_names", [])) if root_rec else set()
        expected_placeholders = root_rec.get("visible_english_placeholders", {}) if root_rec else {}
        for reference_id in reference_ids:
            ref_rec = byid.get(reference_id)
            ref_chinese = set(ref_rec.get("chinese_key_names", [])) if ref_rec else set()
            covered = sorted(root_visible & ref_chinese)
            missing = sorted(root_visible - ref_chinese)
            placeholder_mismatches = []
            if root_rec and ref_rec:
                ref_placeholders = ref_rec.get("chinese_key_placeholders", {})
                for key in covered:
                    if tuple(expected_placeholders.get(key, [])) != tuple(ref_placeholders.get(key, [])):
                        placeholder_mismatches.append(key)
            state = "NOT_IN_SCOPE"
            if root_rec and root_rec.get("status") != "AUDITED":
                state = "ROOT_DOWNLOAD_FAILED"
            elif ref_rec and ref_rec.get("status") != "AUDITED":
                state = "REFERENCE_DOWNLOAD_FAILED"
            elif root_rec and ref_rec:
                state = "AUDITED"
            coverage = round(len(covered) / len(root_visible), 6) if root_visible else None
            row = {
                "RootWorkshopId": root_id,
                "RootTitle": (root_rec.get("title") or root_rec.get("manifest_title", "")) if root_rec else "",
                "ReferenceWorkshopId": reference_id,
                "ReferenceTitle": (ref_rec.get("title") or ref_rec.get("manifest_title", "")) if ref_rec else "",
                "State": state,
                "RootVisibleEnglishKeys": len(root_visible),
                "ReferenceChineseKeys": len(ref_chinese),
                "CoveredKeys": len(covered),
                "MissingKeys": len(missing),
                "Coverage": coverage if coverage is not None else "",
                "PlaceholderMismatches": len(placeholder_mismatches),
                "MissingKeySample": ";".join(missing[:30]),
            }
            reference_translation_rows.append(row)
            ref_values = ref_rec.get("chinese_values", {}) if ref_rec else {}
            root_values = root_rec.get("visible_english_values", {}) if root_rec else {}
            reference_translation_detail.append({
                **row,
                "missing_keys": missing,
                "placeholder_mismatches": placeholder_mismatches,
                "covered_values": {k: ref_values.get(k, "") for k in covered if ref_values.get(k, "")},
                "missing_english": {k: root_values.get(k, "") for k in missing if root_values.get(k, "")},
            })

    def composed_text_state(r):
        visible = set(r.get("visible_english_key_names", []))
        expected = r.get("visible_english_placeholders", {})
        effective_keys = set()
        effective_placeholders = {}
        source_ids = []
        override_history = defaultdict(list)

        # Root-native Chinese is authoritative when present.
        for key in r.get("chinese_key_names", []):
            effective_keys.add(key)
            effective_placeholders[key] = tuple(r.get("chinese_key_placeholders", {}).get(key, []))

        # Reference translations are fill-only. Never overwrite native/root Chinese,
        # and only admit a reference key when its placeholder contract matches current English.
        for ref in reference_supports_by_root.get(r.get("workshop_id", ""), []):
            label = "reference:" + ref.get("workshop_id", "")
            admitted = 0
            ref_ph = ref.get("chinese_key_placeholders", {})
            for key in ref.get("chinese_key_names", []):
                if key not in visible or key in effective_keys:
                    continue
                vals = tuple(ref_ph.get(key, []))
                if vals != tuple(expected.get(key, [])):
                    continue
                effective_keys.add(key)
                effective_placeholders[key] = vals
                admitted += 1
            if admitted:
                source_ids.append(label)

        # Explicit Workshop translations and local deltas are real overlays and may
        # intentionally override earlier values. Local delta stays last/highest priority.
        sources = (workshop_supports_by_root.get(r.get("workshop_id", ""), [])
                   + local_supports_by_root.get(r.get("workshop_id", ""), []))
        for src in sources:
            label = src.get("workshop_id", "")
            if label:
                source_ids.append(label)
            for key in src.get("chinese_key_names", []):
                if key not in visible:
                    continue
                if key in effective_keys:
                    override_history[key].append(label or "support")
                effective_keys.add(key)
            for key, vals in src.get("chinese_key_placeholders", {}).items():
                if key not in visible:
                    continue
                vals_tuple = tuple(vals)
                previous = effective_placeholders.get(key)
                if previous is not None and previous != vals_tuple:
                    override_history[key].append(label or "support")
                effective_placeholders[key] = vals_tuple

        missing = sorted(visible - effective_keys)
        bad_placeholders = []
        for key in sorted(visible & effective_keys):
            exp = tuple(expected.get(key, []))
            actual = effective_placeholders.get(key, ())
            if actual != exp:
                bad_placeholders.append(key)
        return {
            "support_ids": [x for x in source_ids if x],
            "visible_keys": len(visible),
            "covered_keys": len(visible & effective_keys),
            "missing_keys": missing,
            "placeholder_mismatches": bad_placeholders,
            "placeholder_conflicts": [],
            "override_keys": sorted(override_history),
        }

    for r in recs:
        composed = composed_text_state(r)
        manual = manual_ui.get(r["workshop_id"], {})
        manual_state = manual.get("ReviewState", "")
        fleet_subtext = fleet_subtext_overrides.get(r["workshop_id"], {})
        fleet_subtext_state = fleet_subtext.get("EffectiveState", "")
        runtime = runtime_evidence.get(r["workshop_id"], {})
        runtime_state = runtime.get("RuntimeState", "")
        semantic = semantic_subtext.get(r["workshop_id"], {})
        semantic_state = semantic.get("State", "")
        try:
            semantic_visible_count = int(semantic.get("PlayerVisibleCandidates") or 0)
        except (TypeError, ValueError):
            semantic_visible_count = 0
        binding = support_bindings.get(r["workshop_id"], {})
        validated_root_version = (binding.get("ValidatedRootModVersion") or "").strip()
        actual_root_version = (r.get("modversion") or "").strip()
        support_version_state = ""
        if binding:
            if not validated_root_version:
                support_version_state = "UNPINNED"
            elif actual_root_version == validated_root_version:
                support_version_state = "MATCH"
            elif actual_root_version:
                support_version_state = "DRIFT"
            else:
                support_version_state = "ROOT_VERSION_UNKNOWN"
        effective_code_review = bool(r.get("code_visible_literal_count", 0)) and manual_state not in manual_code_ok
        declared_cn_state = (r.get("prior_chinese_state", "") or "").upper()
        declared_code_blocker = ("HARDCODED_ENGLISH_DLL" in declared_cn_state or "HARDCODED_ENGLISH_LUA" in declared_cn_state)
        row = {
            "WorkshopId": r["workshop_id"],
            "Title": r.get("title") or r.get("manifest_title", ""),
            "Activation": r.get("activation", ""),
            "Group": r.get("group", ""),
            "PriorChineseState": r.get("prior_chinese_state", ""),
            "ClosureState": r.get("closure_state", r.get("status", "")),
            "ChineseStatus": classify_cn(r),
            "ModVersion": r.get("modversion", ""),
            "GameVersion": r.get("gameversion", ""),
            "GameVersionExact": r.get("gameversion_exact", ""),
            "SupportValidatedRootVersion": validated_root_version,
            "SupportVersionState": support_version_state,
            "SupportBinding": binding.get("Support", ""),
            "SupportBindingEvidence": binding.get("Evidence", ""),
            "VersionState": r.get("version_state", version_state(r.get("gameversion", ""))),
            "EnglishKeys": r.get("english_keys", ""),
            "ChineseKeys": r.get("chinese_keys", ""),
            "ChineseNonemptyKeys": r.get("chinese_nonempty_keys", ""),
            "MissingVisibleKeys": len(r.get("missing_visible_keys", [])),
            "PlaceholderMismatches": len(r.get("placeholder_mismatches", [])),
            "XMLVisibleLiterals": r.get("xml_visible_literal_count", ""),
            "CodeVisibleLiterals": r.get("code_visible_literal_count", ""),
            "SubFilesParsed": r.get("sub_files_parsed", ""),
            "SubVisibleEnglish": r.get("sub_visible_english_count", ""),
            "SubVisibleChinese": r.get("sub_visible_chinese_count", ""),
            "HardDependencyGaps": ";".join(sorted(set(mandatory_gap_by_root.get(r["workshop_id"], [])))),
            "DependencyScopeIncomplete": ";".join(sorted(set(dependency_scope_incomplete_by_root.get(r["workshop_id"], [])))),
            "SteamRequiredGaps": ";".join(sorted(set(steam_gap_by_root.get(r["workshop_id"], [])))),
            "ManualUIReview": manual_state,
            "ManualUIReason": manual.get("Reason", ""),
            "FleetSubTextReview": fleet_subtext_state,
            "FleetSubTextReason": fleet_subtext.get("Reason", ""),
            "SemanticSubTextState": semantic_state,
            "SemanticSubTextCandidates": semantic.get("PlayerVisibleCandidates", ""),
            "SemanticSubTextReason": semantic.get("Reason", ""),
            "RequiredIds": ";".join(sorted(set(
                r.get("required_ids", [])
                + [rid for dep in r.get("filelist_dependencies", []) for rid in dep.get("ids", [])]
            ))),
            "LoadOrderNotes": " | ".join(r.get("load_order_notes", []))[:1600],
            "SupportIds": ";".join(composed["support_ids"]),
            "ComposedMissingKeys": len(composed["missing_keys"]),
            "ComposedPlaceholderMismatches": len(composed["placeholder_mismatches"]),
            "ComposedPlaceholderConflicts": len(composed["placeholder_conflicts"]),
            "ComposedOverrideKeys": len(composed.get("override_keys", [])),
        }
        if r.get("activation") == "WITH_ROOT":
            row["ComposedChineseStatus"] = classify_cn(r)
        elif r.get("status") != "AUDITED":
            row["ComposedChineseStatus"] = "DOWNLOAD_FAILED"
        elif effective_code_review:
            row["ComposedChineseStatus"] = "COMPOSED_CODE_UI_REVIEW"
        elif composed["missing_keys"] or composed["placeholder_mismatches"]:
            row["ComposedChineseStatus"] = "COMPOSED_PATCHABLE_TEXT"
        elif r.get("xml_visible_literal_count", 0):
            row["ComposedChineseStatus"] = "COMPOSED_TEXT_CLOSED_XML_REVIEW"
        else:
            row["ComposedChineseStatus"] = "COMPOSED_CLOSED"

        if r.get("status") != "AUDITED":
            row["FinalStaticGate"] = "DOWNLOAD_RETRY_REQUIRED"
        elif mandatory_gap_by_root.get(r["workshop_id"]):
            row["FinalStaticGate"] = "HARD_DEPENDENCY_GAP"
        elif dependency_scope_incomplete_by_root.get(r["workshop_id"]):
            row["FinalStaticGate"] = "DEPENDENCY_SCOPE_INCOMPLETE"
        elif manual_state == "ENGLISH_CODE_UI_BLOCKER" or declared_code_blocker:
            row["FinalStaticGate"] = "CODE_UI_BLOCKER"
        elif effective_code_review:
            row["FinalStaticGate"] = "CODE_UI_REVIEW"
        elif fleet_subtext_state in {"MAIN_CN_BLOCKER", "CN_REVIEW"}:
            row["FinalStaticGate"] = "SUB_TEXT_REVIEW"
        elif composed["missing_keys"] or composed["placeholder_mismatches"]:
            row["FinalStaticGate"] = "TEXT_GAP"
        elif semantic_state == "PLAYER_VISIBLE_REMAINS" and semantic_visible_count > 0:
            row["FinalStaticGate"] = "SUB_TEXT_REVIEW"
        elif semantic_state == "NONPLAYER_ONLY":
            if row["VersionState"] == "LEGACY_HEADER_RUNTIME_GATE":
                row["FinalStaticGate"] = "VERSION_RUNTIME_GATE"
            else:
                row["FinalStaticGate"] = "STATIC_CLOSED"
        elif r.get("sub_visible_english_count", 0) and not r.get("sub_visible_chinese_count", 0):
            row["FinalStaticGate"] = "SUB_TEXT_REVIEW"
        elif row["VersionState"] == "LEGACY_HEADER_RUNTIME_GATE":
            row["FinalStaticGate"] = "VERSION_RUNTIME_GATE"
        else:
            row["FinalStaticGate"] = "STATIC_CLOSED"

        row["RuntimeEvidence"] = runtime_state
        row["RuntimeEvidenceReason"] = runtime.get("Reason", "")
        if runtime_state == "SUB_TEXT_SUPPORT_RUNTIME_PROVEN" and row["FinalStaticGate"] in {"SUB_TEXT_REVIEW", "STATIC_CLOSED", "VERSION_RUNTIME_GATE"}:
            row["EffectiveCompatibilityGate"] = "CLOSED_RUNTIME_PROVEN"
        elif runtime_state == "CN_RUNTIME_UNRESOLVED":
            row["EffectiveCompatibilityGate"] = "SUB_TEXT_RUNTIME_GATE"
        elif runtime_state == "CLIENT_ROUND_PASS" and row["FinalStaticGate"] in {"STATIC_CLOSED", "VERSION_RUNTIME_GATE"}:
            row["EffectiveCompatibilityGate"] = "CLIENT_ACCEPTANCE_GATE"
        elif runtime_state == "BEHAVIOR_ROUND_PASS" and row["FinalStaticGate"] in {"STATIC_CLOSED", "VERSION_RUNTIME_GATE"}:
            row["EffectiveCompatibilityGate"] = "BEHAVIOR_RUNTIME_GATE"
        elif runtime_state == "ISOLATED_RUNTIME_PASS" and row["FinalStaticGate"] in {"STATIC_CLOSED", "VERSION_RUNTIME_GATE"}:
            row["EffectiveCompatibilityGate"] = "ISOLATED_RUNTIME_GATE"
        elif runtime_state == "ROUTE_REEVALUATION_GATE":
            row["EffectiveCompatibilityGate"] = "ROUTE_REEVALUATION_GATE"
        elif runtime_state in {"BLOCKED", "KNOWN_RUNTIME_BLOCKER"}:
            row["EffectiveCompatibilityGate"] = "HOLD_RUNTIME_BLOCKED"
        elif runtime_state == "PATCH_REQUIRED_ROUND_PASS":
            row["EffectiveCompatibilityGate"] = "PATCH_REQUIRED_RUNTIME_GATE"
        elif runtime_state == "CLIENT_ONLY_GATE":
            row["EffectiveCompatibilityGate"] = "CLIENT_ACCEPTANCE_GATE"
        elif runtime_state == "TRANSITION_GATE":
            row["EffectiveCompatibilityGate"] = "TRANSITION_RUNTIME_GATE"
        elif runtime_state == "PARTIAL_FEATURE_GATE":
            row["EffectiveCompatibilityGate"] = "FEATURE_NETWORK_TRANSITION_GATE"
        elif runtime_state == "ALTERNATIVE_RUNTIME_GATE":
            row["EffectiveCompatibilityGate"] = "ALTERNATIVE_ROUTE_GATE"
        elif runtime_state == "PERFORMANCE_GATED_STARTUP_PASS":
            row["EffectiveCompatibilityGate"] = "PERFORMANCE_GATE"
        elif runtime_state == "SUB_TEXT_SUPPORT_VALIDATED_STARTUP_PASS" and row["FinalStaticGate"] in {"SUB_TEXT_REVIEW", "STATIC_CLOSED", "VERSION_RUNTIME_GATE"}:
            row["EffectiveCompatibilityGate"] = "STARTUP_PROVEN_FUNCTIONAL_GATE"
        elif runtime_state == "CURRENT_STARTUP_PASS" and row["FinalStaticGate"] in {"STATIC_CLOSED", "VERSION_RUNTIME_GATE"}:
            row["EffectiveCompatibilityGate"] = "STARTUP_PROVEN_FUNCTIONAL_GATE"
        elif runtime_state in {"PASS", "CURRENT_RUNTIME_PASS", "PAIR_RUNTIME_PASS"} and row["FinalStaticGate"] in {"STATIC_CLOSED", "VERSION_RUNTIME_GATE"}:
            row["EffectiveCompatibilityGate"] = "CLOSED_RUNTIME_PROVEN"
        else:
            row["EffectiveCompatibilityGate"] = row["FinalStaticGate"]
        summary_rows.append(row)
        for h in r.get("code_visible_literal_hits", []):
            code_rows.append({"WorkshopId": r["workshop_id"], "Title": row["Title"], **h})
        if (r.get("activation") != "WITH_ROOT"
                and r.get("status") == "AUDITED"
                and not effective_code_review
                and (composed["missing_keys"] or composed["placeholder_mismatches"])):
            missing_values = r.get("missing_visible_english", {})
            patchable.append({
                "workshop_id": r["workshop_id"],
                "title": row["Title"],
                "activation": r.get("activation", ""),
                "group": r.get("group", ""),
                "support_ids": composed["support_ids"],
                "missing_visible_english": {k: missing_values.get(k, "") for k in composed["missing_keys"]},
                "placeholder_mismatches": composed["placeholder_mismatches"],
                "placeholder_conflicts": composed["placeholder_conflicts"],
                "note": "Gap remains after same-group WITH_ROOT packages are composed. No likely Lua/C# player-facing UI literal blockers detected by the refined static scan."
            })
        for rid in r.get("required_ids", []):
            dep_edges.append({
                "RootWorkshopId": r["workshop_id"], "RootTitle": row["Title"],
                "RequiredWorkshopId": rid, "PresentInAuditSet": str(rid in byid),
                "Source": "SteamRequiredItems", "Names": "", "Order": "", "Optional": "",
            })
        for dep in r.get("filelist_dependencies", []):
            for rid in dep.get("ids", []):
                dep_edges.append({
                    "RootWorkshopId": r["workshop_id"], "RootTitle": row["Title"],
                    "RequiredWorkshopId": rid, "PresentInAuditSet": str(rid in byid),
                    "Source": "FilelistDependency", "Names": dep.get("names", ""),
                    "Order": dep.get("order", ""), "Optional": dep.get("optional", ""),
                })
    fields = ["WorkshopId","Title","Activation","Group","PriorChineseState","ClosureState","ChineseStatus","ComposedChineseStatus","FinalStaticGate","EffectiveCompatibilityGate","RuntimeEvidence","RuntimeEvidenceReason","ModVersion","GameVersion","GameVersionExact","VersionState","SupportValidatedRootVersion","SupportVersionState","SupportBinding","SupportBindingEvidence","EnglishKeys","ChineseKeys","ChineseNonemptyKeys","MissingVisibleKeys","PlaceholderMismatches","XMLVisibleLiterals","CodeVisibleLiterals","SubFilesParsed","SubVisibleEnglish","SubVisibleChinese","HardDependencyGaps","DependencyScopeIncomplete","SteamRequiredGaps","ManualUIReview","ManualUIReason","FleetSubTextReview","FleetSubTextReason","SemanticSubTextState","SemanticSubTextCandidates","SemanticSubTextReason","RequiredIds","LoadOrderNotes","SupportIds","ComposedMissingKeys","ComposedPlaceholderMismatches","ComposedPlaceholderConflicts","ComposedOverrideKeys"]
    write_csv(out / "LOCALIZATION_CLOSURE.csv", summary_rows, fields)

    final_rows = []
    for row in summary_rows:
        act = row.get("Activation", "")
        wid = row.get("WorkshopId", "")
        if act == "DEFAULT":
            tier = "MAIN"
        elif act == "DEFAULT_TEST":
            tier = "EXPERIMENTAL"
        elif wid in external_ids and act.startswith("MAIN"):
            tier = "MAIN"
        elif wid in external_ids and act.startswith("OPTIONAL"):
            tier = "OPTIONAL"
        elif wid in external_ids and act.startswith("EXPERIMENTAL"):
            tier = "EXPERIMENTAL"
        else:
            continue
        final_rows.append({
            "FinalTier": tier,
            "WorkshopId": wid,
            "Title": row.get("Title", ""),
            "Activation": act,
            "Group": row.get("Group", ""),
            "DeclaredChineseState": row.get("PriorChineseState", ""),
            "ComposedChineseStatus": row.get("ComposedChineseStatus", ""),
            "EffectiveCompatibilityGate": row.get("EffectiveCompatibilityGate", ""),
            "FinalStaticGate": row.get("FinalStaticGate", ""),
            "RuntimeEvidence": row.get("RuntimeEvidence", ""),
            "ModVersion": row.get("ModVersion", ""),
            "GameVersion": row.get("GameVersion", ""),
            "VersionState": row.get("VersionState", ""),
            "SupportValidatedRootVersion": row.get("SupportValidatedRootVersion", ""),
            "SupportVersionState": row.get("SupportVersionState", ""),
            "SupportBinding": row.get("SupportBinding", ""),
            "SupportIds": row.get("SupportIds", ""),
            "ComposedMissingKeys": row.get("ComposedMissingKeys", ""),
            "ComposedPlaceholderMismatches": row.get("ComposedPlaceholderMismatches", ""),
            "SubVisibleEnglish": row.get("SubVisibleEnglish", ""),
            "SubVisibleChinese": row.get("SubVisibleChinese", ""),
            "HardDependencyGaps": row.get("HardDependencyGaps", ""),
            "DependencyScopeIncomplete": row.get("DependencyScopeIncomplete", ""),
            "SteamRequiredGaps": row.get("SteamRequiredGaps", ""),
            "ManualUIReview": row.get("ManualUIReview", ""),
            "FleetSubTextReview": row.get("FleetSubTextReview", ""),
            "SemanticSubTextState": row.get("SemanticSubTextState", ""),
            "SemanticSubTextCandidates": row.get("SemanticSubTextCandidates", ""),
        })
    final_rows.sort(key=lambda r: ({"MAIN": 0, "OPTIONAL": 1, "EXPERIMENTAL": 2}[r["FinalTier"]], r["Title"], r["WorkshopId"]))
    final_fields = ["FinalTier","WorkshopId","Title","Activation","Group","DeclaredChineseState","ComposedChineseStatus","EffectiveCompatibilityGate","FinalStaticGate","RuntimeEvidence","ModVersion","GameVersion","VersionState","SupportValidatedRootVersion","SupportVersionState","SupportBinding","SupportIds","ComposedMissingKeys","ComposedPlaceholderMismatches","SubVisibleEnglish","SubVisibleChinese","HardDependencyGaps","DependencyScopeIncomplete","SteamRequiredGaps","ManualUIReview","FleetSubTextReview","SemanticSubTextState","SemanticSubTextCandidates"]
    write_csv(out / "FINAL_CANDIDATE_CLOSURE.csv", final_rows, final_fields)

    final_tier_counts = Counter(r["FinalTier"] for r in final_rows)
    final_gate_counts = Counter(r["EffectiveCompatibilityGate"] for r in final_rows)
    unresolved_final = [r for r in final_rows if r["EffectiveCompatibilityGate"] not in {"STATIC_CLOSED", "CLOSED_RUNTIME_PROVEN"}]
    final_md = [
        "# Final MAIN / OPTIONAL / EXPERIMENTAL closure",
        "",
        "Generated: " + utcnow(),
        "Finalized roots in this audit: **%s**" % len(final_rows),
        "",
        "## Tier counts",
        "",
    ]
    for key, value in sorted(final_tier_counts.items()):
        final_md.append("- **%s**: %s" % (key, value))
    final_md += ["", "## Effective compatibility gates", ""]
    for key, value in sorted(final_gate_counts.items()):
        final_md.append("- **%s**: %s" % (key, value))
    final_md += ["", "## Unresolved final roots", ""]
    if unresolved_final:
        for r in unresolved_final:
            final_md.append("- %s (%s, %s): %s" % (r["Title"], r["WorkshopId"], r["FinalTier"], r["EffectiveCompatibilityGate"]))
    else:
        final_md.append("- None.")
    (out / "FINAL_CANDIDATE_CLOSURE.md").write_text("\n".join(final_md) + "\n", encoding="utf-8")

    # Fleet final_complete is a route library, not hundreds of default-enabled mods.
    # MAIN wins over OPTIONAL when the same Workshop appears in both route exports.
    # Global adversarial .sub text findings can override route-level CN evidence.
    fleet_snapshot = BASE / "route_snapshots" / "fleet_final_complete"
    fleet_override_path = BASE / "FLEET_SUB_TEXT_OVERRIDES.csv"
    fleet_overrides = {}
    if fleet_override_path.exists():
        fleet_overrides = {
            r.get("WorkshopId", ""): r
            for r in read_csv(fleet_override_path)
            if r.get("WorkshopId")
        }

    fleet_by_id = {}
    for fleet_file, fleet_tier in [
        ("FLEET_DEFAULT_MAIN_V3.csv", "MAIN"),
        ("FLEET_OPTIONAL_V3.csv", "OPTIONAL_LIBRARY"),
    ]:
        fleet_path = fleet_snapshot / fleet_file
        if not fleet_path.exists():
            continue
        route_rows = read_csv(fleet_path)
        grouped = defaultdict(list)
        for fr in route_rows:
            if fr.get("WorkshopId"):
                grouped[fr["WorkshopId"]].append(fr)
        for wid, members in sorted(grouped.items()):
            if wid in fleet_by_id:
                # MAIN file is processed first and is authoritative for duplicate Workshop IDs.
                continue
            title = next((x.get("PackageName", "") for x in members if x.get("PackageName")), "")
            versions = sorted({x.get("GameVersion", "") for x in members if x.get("GameVersion")})
            loc_states = sorted({x.get("LocalizationStatus", "") for x in members if x.get("LocalizationStatus")})
            loc_gates = sorted({x.get("LocalizationGate", "") for x in members if x.get("LocalizationGate")})
            main_gates = sorted({x.get("MainEligibilityGate", "") for x in members if x.get("MainEligibilityGate")})
            visible_english_gates = sorted({x.get("VisibleEnglishUIGate", "") for x in members if x.get("VisibleEnglishUIGate")})
            final_buckets = sorted({x.get("FinalBucket", "") for x in members if x.get("FinalBucket")})
            visible_text_count = max([int(float(x.get("VisibleTextCount") or 0)) for x in members] or [0])
            visible_cjk = max([int(float(x.get("VisibleCJKChars") or 0)) for x in members] or [0])
            visible_ascii = max([int(float(x.get("VisibleAsciiLetters") or 0)) for x in members] or [0])
            if loc_gates and all(g in {"PASS_CN_EVIDENCE", "PASS_LOW_VISIBLE_TEXT"} for g in loc_gates):
                cn_gate = "FLEET_ROUTE_CN_PASS"
            elif any(g in {"HOLD_VISIBLE_ENGLISH_REVIEW", "REVIEW_VISIBLE_TEXT"} for g in loc_gates):
                cn_gate = "FLEET_ROUTE_CN_REVIEW"
            else:
                cn_gate = "FLEET_ROUTE_CN_UNKNOWN"
            override = fleet_overrides.get(wid, {})
            if override.get("EffectiveState"):
                cn_gate = override["EffectiveState"]
            fleet_by_id[wid] = {
                "FleetTier": fleet_tier,
                "WorkshopId": wid,
                "Title": title,
                "EntityRows": len(members),
                "GameVersions": ";".join(versions),
                "LocalizationStatuses": ";".join(loc_states),
                "LocalizationGates": ";".join(loc_gates),
                "VisibleEnglishUIGates": ";".join(visible_english_gates),
                "MainEligibilityGates": ";".join(main_gates),
                "FinalBuckets": ";".join(final_buckets),
                "VisibleTextCountMax": visible_text_count,
                "VisibleCJKCharsMax": visible_cjk,
                "VisibleAsciiLettersMax": visible_ascii,
                "RouteClosure": cn_gate,
                "AdversarialItemLabelFallbacks": override.get("UnresolvedItemLabelFallbacks", ""),
                "AdversarialOverrideReason": override.get("Reason", ""),
            }

    fleet_library_rows = sorted(
        fleet_by_id.values(),
        key=lambda r: (0 if r["FleetTier"] == "MAIN" else 1, r["Title"], r["WorkshopId"]),
    )
    if fleet_library_rows:
        fleet_fields = [
            "FleetTier","WorkshopId","Title","EntityRows","GameVersions","LocalizationStatuses",
            "LocalizationGates","VisibleEnglishUIGates","MainEligibilityGates","FinalBuckets",
            "VisibleTextCountMax","VisibleCJKCharsMax","VisibleAsciiLettersMax","RouteClosure",
            "AdversarialItemLabelFallbacks","AdversarialOverrideReason",
        ]
        write_csv(out / "FLEET_LIBRARY_CLOSURE.csv", fleet_library_rows, fleet_fields)
        fleet_tiers = Counter(r["FleetTier"] for r in fleet_library_rows)
        fleet_gates = Counter(r["RouteClosure"] for r in fleet_library_rows)
        pass_states = {"FLEET_ROUTE_CN_PASS", "CN_PASS"}
        fleet_review = [r for r in fleet_library_rows if r["RouteClosure"] not in pass_states]
        fleet_main_blockers = [r for r in fleet_review if r["FleetTier"] == "MAIN"]
        fleet_md = [
            "# Fleet final_complete localization closure",
            "",
            "This report combines the fleet route package/.sub evidence with stricter global-adversarial ItemLabel resolution findings.",
            "OPTIONAL_LIBRARY entries are selectable vessels, not default-enabled collection roots.",
            "Duplicate Workshop IDs are emitted once, with MAIN taking precedence over OPTIONAL_LIBRARY.",
            "",
            "Unique Workshop packages: **%s**" % len(fleet_library_rows),
            "",
            "## Tiers",
            "",
        ]
        for key, value in sorted(fleet_tiers.items()):
            fleet_md.append("- **%s**: %s" % (key, value))
        fleet_md += ["", "## Effective localization gates", ""]
        for key, value in sorted(fleet_gates.items()):
            fleet_md.append("- **%s**: %s" % (key, value))
        fleet_md += ["", "## Default MAIN blockers", ""]
        if fleet_main_blockers:
            for row in fleet_main_blockers:
                fleet_md.append(
                    "- **%s (%s)**: %s; unresolved ItemLabel=%s. %s"
                    % (
                        row["Title"], row["WorkshopId"], row["RouteClosure"],
                        row.get("AdversarialItemLabelFallbacks") or "?",
                        row.get("AdversarialOverrideReason") or row.get("LocalizationGates", ""),
                    )
                )
        else:
            fleet_md.append("- None.")
        fleet_md += ["", "## All packages requiring language review", ""]
        if fleet_review:
            for row in fleet_review:
                detail = row.get("AdversarialOverrideReason") or row.get("LocalizationGates", "")
                suffix = (
                    "; unresolved ItemLabel=%s" % row["AdversarialItemLabelFallbacks"]
                    if row.get("AdversarialItemLabelFallbacks") else ""
                )
                fleet_md.append(
                    "- %s (%s, %s): %s%s; %s"
                    % (row["Title"], row["WorkshopId"], row["FleetTier"], row["RouteClosure"], suffix, detail)
                )
        else:
            fleet_md.append("- None.")
        (out / "FLEET_LIBRARY_CLOSURE.md").write_text("\n".join(fleet_md) + "\n", encoding="utf-8")

    write_csv(out / "REFERENCE_TRANSLATION_COVERAGE.csv", reference_translation_rows, ["RootWorkshopId","RootTitle","ReferenceWorkshopId","ReferenceTitle","State","RootVisibleEnglishKeys","ReferenceChineseKeys","CoveredKeys","MissingKeys","Coverage","PlaceholderMismatches","MissingKeySample"])
    (out / "REFERENCE_TRANSLATION_COVERAGE.json").write_text(json.dumps({"generated_utc": utcnow(), "references": reference_translation_detail}, ensure_ascii=False, indent=2), encoding="utf-8")

    write_csv(out / "HARD_CODED_UI_REVIEW.csv", code_rows, ["WorkshopId","Title","file","line","kind","text"])
    write_csv(out / "DEPENDENCY_EDGES.csv", dep_edges, ["RootWorkshopId","RootTitle","RequiredWorkshopId","PresentInAuditSet","Source","Names","Order","Optional"])
    load_order_rows = []
    seen_constraints = set()
    for edge in dep_edges:
        order = (edge.get("Order") or "").strip()
        if not order:
            continue
        token = (edge["RootWorkshopId"], edge["RequiredWorkshopId"], order, edge["Source"])
        if token in seen_constraints:
            continue
        seen_constraints.add(token)
        load_order_rows.append({
            "PackageWorkshopId": edge["RootWorkshopId"],
            "PackageTitle": edge["RootTitle"],
            "RelatedWorkshopId": edge["RequiredWorkshopId"],
            "Order": order,
            "Source": edge["Source"],
            "Constraint": (
                "dependency loads above package" if order.lower() == "above"
                else "dependency/support loads below package" if order.lower() == "below"
                else order
            ),
            "Reason": "",
        })
    for root_id, supports in WORKSHOP_SUPPORT_LINKS.items():
        root = byid.get(root_id, {})
        for support_id in supports:
            token = (root_id, support_id, "Below", "ExplicitTranslationMap")
            if token not in seen_constraints:
                seen_constraints.add(token)
                load_order_rows.append({
                    "PackageWorkshopId": root_id,
                    "PackageTitle": root.get("title") or root.get("manifest_title", ""),
                    "RelatedWorkshopId": support_id,
                    "Order": "Below",
                    "Source": "ExplicitTranslationMap",
                    "Constraint": "translation/support loads below root",
                    "Reason": "",
                })
    for root_id, supports in local_supports_by_root.items():
        root = byid.get(root_id, {})
        for support in supports:
            support_id = support.get("workshop_id", "")
            token = (root_id, support_id, "Below", "LocalSupportMap")
            if token not in seen_constraints:
                seen_constraints.add(token)
                load_order_rows.append({
                    "PackageWorkshopId": root_id,
                    "PackageTitle": root.get("title") or root.get("manifest_title", ""),
                    "RelatedWorkshopId": support_id,
                    "Order": "Below",
                    "Source": "LocalSupportMap",
                    "Constraint": "repo-local translation delta loads below root and prior translations",
                    "Reason": "",
                })
    for manual_order in manual_order_rows:
        token = (
            manual_order.get("PackageWorkshopId", ""),
            manual_order.get("RelatedWorkshopId", ""),
            manual_order.get("Order", ""),
            "ManualRouteEvidence",
        )
        if token in seen_constraints:
            continue
        seen_constraints.add(token)
        load_order_rows.append({
            "PackageWorkshopId": manual_order.get("PackageWorkshopId", ""),
            "PackageTitle": manual_order.get("PackageTitle", ""),
            "RelatedWorkshopId": manual_order.get("RelatedWorkshopId", ""),
            "Order": manual_order.get("Order", ""),
            "Source": "ManualRouteEvidence",
            "Constraint": manual_order.get("Constraint", ""),
            "Reason": manual_order.get("Reason", ""),
        })
    write_csv(out / "LOAD_ORDER_CONSTRAINTS.csv", load_order_rows, ["PackageWorkshopId","PackageTitle","RelatedWorkshopId","Order","Source","Constraint","Reason"])
    write_csv(
        out / "CONFLICT_RULES.csv",
        conflict_rows,
        ["Type","WorkshopA","TitleA","WorkshopB","TitleB","Rule","Reason","Evidence"],
    )
    dep_gap_rows = []
    for root_id in sorted(set(mandatory_gap_by_root) | set(dependency_scope_incomplete_by_root) | set(steam_gap_by_root)):
        dep_gap_rows.append({
            "RootWorkshopId": root_id,
            "Title": (byid.get(root_id, {}).get("title") or byid.get(root_id, {}).get("manifest_title", "")),
            "MandatoryFilelistGaps": ";".join(sorted(set(mandatory_gap_by_root.get(root_id, [])))),
            "DependencyScopeIncomplete": ";".join(sorted(set(dependency_scope_incomplete_by_root.get(root_id, [])))),
            "SteamRequiredGaps": ";".join(sorted(set(steam_gap_by_root.get(root_id, [])))),
        })
    write_csv(out / "DEPENDENCY_GAPS.csv", dep_gap_rows, ["RootWorkshopId","Title","MandatoryFilelistGaps","DependencyScopeIncomplete","SteamRequiredGaps"])
    (out / "DEPENDENCY_CYCLES.json").write_text(
        json.dumps({"generated_utc": utcnow(), "mandatory_filelist_cycles": cycles}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    binding_status_rows = []
    for root_id, binding in sorted(support_bindings.items()):
        rec = byid.get(root_id, {})
        actual = (rec.get("modversion") or "").strip()
        validated = (binding.get("ValidatedRootModVersion") or "").strip()
        if not rec:
            state = "NOT_AUDITED_IN_SCOPE"
        elif not validated:
            state = "UNPINNED"
        elif actual == validated:
            state = "MATCH"
        elif actual:
            state = "DRIFT"
        else:
            state = "ROOT_VERSION_UNKNOWN"
        binding_status_rows.append({
            "RootWorkshopId": root_id,
            "Title": rec.get("title") or rec.get("manifest_title", ""),
            "ActualRootModVersion": actual,
            "ValidatedRootModVersion": validated,
            "State": state,
            "Support": binding.get("Support", ""),
            "Evidence": binding.get("Evidence", ""),
            "Note": binding.get("Note", ""),
        })
    write_csv(
        out / "SUPPORT_BINDING_STATUS.csv",
        binding_status_rows,
        ["RootWorkshopId","Title","ActualRootModVersion","ValidatedRootModVersion","State","Support","Evidence","Note"],
    )
    write_csv(
        out / "LOCAL_SUPPORT_PACKAGES.csv",
        local_support_rows,
        ["RootWorkshopId","Support","Path","State","PackageName","GameVersion","ModVersion","ChineseKeys","TextFiles","Dependencies"],
    )
    (out / "PURE_TEXT_PATCH_QUEUE.json").write_text(json.dumps({"generated_utc": utcnow(), "candidates": patchable}, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "LOCALIZATION_CLOSURE.json").write_text(json.dumps({"generated_utc": utcnow(), "scope": audit_scope, "target_count": len(recs), "targets": recs}, ensure_ascii=False, indent=2), encoding="utf-8")
    counts = Counter(row["ChineseStatus"] for row in summary_rows)
    composed_counts = Counter(row["ComposedChineseStatus"] for row in summary_rows if row["Activation"] != "WITH_ROOT")
    gate_counts = Counter(row["FinalStaticGate"] for row in summary_rows if row["Activation"] != "WITH_ROOT")
    effective_gate_counts = Counter(row["EffectiveCompatibilityGate"] for row in summary_rows if row["Activation"] != "WITH_ROOT")
    support_drift = [row for row in summary_rows if row.get("SupportVersionState") == "DRIFT"]
    version_drift = [row for row in summary_rows if row["VersionState"] == "LEGACY_HEADER_RUNTIME_GATE"]
    external_deps = sorted({e["RequiredWorkshopId"] for e in dep_edges if e["PresentInAuditSet"] != "True"})
    md = [
        "# Localization / version / dependency closure",
        "",
        "Generated: " + utcnow(),
        "Audit scope: **%s**" % audit_scope,
        "Audited targets: **%s**" % len(recs),
        "",
        "## Chinese closure states",
        "",
    ]
    for k, v in sorted(counts.items()):
        md.append("- **%s**: %s" % (k, v))
    md += ["", "## Composed root + explicit support states", ""]
    for k, v in sorted(composed_counts.items()):
        md.append("- **%s**: %s" % (k, v))
    md += ["", "## Final static gates", ""]
    for k, v in sorted(gate_counts.items()):
        md.append("- **%s**: %s" % (k, v))
    md += ["", "## Effective compatibility gates", ""]
    for k, v in sorted(effective_gate_counts.items()):
        md.append("- **%s**: %s" % (k, v))
    md += [
        "",
        "- Translation/support bindings with root mod-version drift: **%s**" % len(support_drift),
        "- Legacy-version headers requiring runtime gate: **%s**" % len(version_drift),
        "- Mandatory filelist dependency roots with unavailable dependencies: **%s**" % len(mandatory_gap_by_root),
        "- Roots with known dependencies outside this partial audit scope: **%s**" % len(dependency_scope_incomplete_by_root),
        "- Mandatory filelist dependency cycles: **%s**" % len(cycles),
        "- External Steam required-item IDs not present/available in this audit set: **%s**" % len(external_deps),
        "- Pure-text patch candidates: **%s**" % len(patchable),
        "- Potential hard-coded Lua/C# UI literals: **%s**" % len(code_rows),
        "- Finalized MAIN/OPTIONAL/EXPERIMENTAL roots in this audit: **%s**" % len(final_rows),
        "- Unresolved finalized roots: **%s**" % len(unresolved_final),
        "",
        "The static scanner is deliberately conservative: CODE_UI_BLOCKER means a potential player-visible literal needs source review; it is not proof that every hit is visible at runtime.",
        "",
    ]
    (out / "STATUS.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({"targets": len(recs), "states": dict(counts), "composed_states": dict(composed_counts), "final_gates": dict(gate_counts), "effective_gates": dict(effective_gate_counts), "patchable": len(patchable), "code_hits": len(code_rows), "legacy_version_headers": len(version_drift), "mandatory_dependency_gap_roots": len(mandatory_gap_by_root), "dependency_scope_incomplete_roots": len(dependency_scope_incomplete_by_root), "dependency_cycles": cycles, "external_deps": external_deps}, ensure_ascii=False))

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("targets")
    p.add_argument("--scope", choices=["priority", "all"], default="priority")
    p.add_argument("--output", required=True)
    p.set_defaults(func=cmd_targets)
    p = sub.add_parser("audit")
    p.add_argument("--targets", required=True)
    p.add_argument("--steamlib", required=True)
    p.add_argument("--shard", type=int, required=True)
    p.add_argument("--shards", type=int, default=5)
    p.add_argument("--output", required=True)
    p.set_defaults(func=cmd_audit)
    p = sub.add_parser("merge")
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    p.set_defaults(func=cmd_merge)
    args = ap.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
