import argparse
import collections
import datetime
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

WORKSHOP_ID = "3822006749"
EXPECTED_MODVERSION = "3.5.2"
EXPECTED_ORIGINAL_SHA256 = "F4A826B7F898C80AFDCC1434A975C702824F5318D978C8C7EE4DC72590B2E1CF"
EXPECTED_TRANSLATION_COUNT = 251

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
MAP_PATH = (
    REPO_ROOT
    / "projects"
    / "latest_unrestricted_cn_2026-12-07"
    / "kubek_cn_audit"
    / "KUBEK_DIRECT_UI_ZH_3.5.2_V1.json"
)

TABLE_FIELDS = {
    "i9s": "title_tip",
    "w1e": "title_tip",
    "c3n": "assignment",
    "p8x": "assignment",
    "q40": "assignment",
    "u8k": "assignment",
}
STANDALONE_NAMES = ("f6o", "y7b")

STRING_RE = r'"(?P<value>(?:\\.|[^"\\])*)"'
TITLE_TIP_RE = re.compile(r'(?P<prefix>\b(?:title|tip)\s*=\s*)' + STRING_RE)
ASSIGNMENT_RE = re.compile(
    r'(?P<prefix>(?:\[[^\]]+\]|[A-Za-z0-9_.]+)\s*=\s*)' + STRING_RE
)


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def is_barotrauma_running() -> bool:
    try:
        completed = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq Barotrauma.exe", "/FO", "CSV", "/NH"],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
        )
        return "Barotrauma.exe" in completed.stdout
    except Exception:
        return False


def find_table_span(source: str, name: str) -> tuple[int, int]:
    match = re.search(r"local\s+" + re.escape(name) + r"\s*=\s*\{", source)
    if not match:
        raise RuntimeError(f"table not found: {name}")
    i = match.end()
    depth = 1
    quote = None
    escaped = False
    while i < len(source) and depth:
        char = source[i]
        if quote is not None:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                quote = None
        else:
            if char in {'"', "'"}:
                quote = char
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
        i += 1
    if depth != 0:
        raise RuntimeError(f"unterminated table: {name}")
    return match.end(), i - 1


def collect_direct_values(source: str) -> list[str]:
    values: list[str] = []
    for name, mode in TABLE_FIELDS.items():
        start, end = find_table_span(source, name)
        region = source[start:end]
        regex = TITLE_TIP_RE if mode == "title_tip" else ASSIGNMENT_RE
        values.extend(match.group("value") for match in regex.finditer(region))

    for name in STANDALONE_NAMES:
        match = re.search(
            r"local\s+" + re.escape(name) + r"\s*=\s*" + STRING_RE,
            source,
        )
        if not match:
            raise RuntimeError(f"standalone display string not found: {name}")
        values.append(match.group("value"))
    return values


def lua_quote(value: str) -> str:
    # JSON double-quoted strings are valid for these Lua literals.
    return json.dumps(value, ensure_ascii=False)


def patch_region(region: str, regex: re.Pattern, mapping: dict[str, str]) -> tuple[str, int]:
    count = 0

    def replace(match: re.Match) -> str:
        nonlocal count
        value = match.group("value")
        if value not in mapping:
            raise RuntimeError(f"unmapped direct UI string: {value!r}")
        count += 1
        return match.group("prefix") + lua_quote(mapping[value])

    return regex.sub(replace, region), count


def patch_source(source: str, mapping: dict[str, str]) -> tuple[str, list[str], list[str], int]:
    before = collect_direct_values(source)
    unique_before = set(before)
    if unique_before != set(mapping):
        missing = sorted(unique_before - set(mapping))
        extra = sorted(set(mapping) - unique_before)
        raise RuntimeError(
            f"translation map mismatch: missing={missing!r}, extra={extra!r}"
        )

    patched = source
    replacements = 0
    for name, mode in TABLE_FIELDS.items():
        start, end = find_table_span(patched, name)
        region = patched[start:end]
        regex = TITLE_TIP_RE if mode == "title_tip" else ASSIGNMENT_RE
        new_region, count = patch_region(region, regex, mapping)
        patched = patched[:start] + new_region + patched[end:]
        replacements += count

    for name in STANDALONE_NAMES:
        regex = re.compile(
            r"(?P<prefix>local\s+" + re.escape(name) + r"\s*=\s*)" + STRING_RE
        )

        def standalone_replace(match: re.Match) -> str:
            nonlocal replacements
            value = match.group("value")
            if value not in mapping:
                raise RuntimeError(f"unmapped standalone UI string: {value!r}")
            replacements += 1
            return match.group("prefix") + lua_quote(mapping[value])

        patched, count = regex.subn(standalone_replace, patched, count=1)
        if count != 1:
            raise RuntimeError(f"failed to patch standalone display string: {name}")

    after = collect_direct_values(patched)
    expected_after = [mapping[value] for value in before]
    if collections.Counter(after) != collections.Counter(expected_after):
        raise RuntimeError("post-patch direct UI values do not match translated expectation")
    return patched, before, after, replacements


def package_version(filelist: pathlib.Path) -> tuple[str, str]:
    root = ET.parse(filelist).getroot()
    return root.attrib.get("modversion", ""), root.attrib.get("gameversion", "")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--barotrauma-dir",
        default=r"D:\steam\steamapps\common\Barotrauma",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    game = pathlib.Path(args.barotrauma_dir).resolve()
    local_appdata = pathlib.Path(
        os.environ.get("LOCALAPPDATA", pathlib.Path.home() / "AppData" / "Local")
    )
    mod_dir = (
        local_appdata
        / "Daedalic Entertainment GmbH"
        / "Barotrauma"
        / "WorkshopMods"
        / "Installed"
        / WORKSHOP_ID
    )
    filelist = mod_dir / "filelist.xml"
    target = mod_dir / "Lua" / "SBAI" / "Client" / "configGui.lua"
    state_path = game / "QYZ_KUBEK_UI_PATCH.json"

    if not filelist.exists() or not target.exists():
        raise RuntimeError("Kubek 3.5.2 imported root or configGui.lua is missing")
    if not MAP_PATH.exists():
        raise RuntimeError(f"translation map missing: {MAP_PATH}")

    modversion, gameversion = package_version(filelist)
    if modversion != EXPECTED_MODVERSION:
        raise RuntimeError(
            f"unsupported Kubek modversion {modversion!r}; expected {EXPECTED_MODVERSION!r}"
        )

    mapping = json.loads(MAP_PATH.read_text(encoding="utf-8"))
    if len(mapping) != EXPECTED_TRANSLATION_COUNT:
        raise RuntimeError(
            f"unexpected direct-UI translation count: {len(mapping)}; "
            f"expected {EXPECTED_TRANSLATION_COUNT}"
        )

    current_sha = sha256(target)

    if state_path.exists():
        try:
            state = json.loads(state_path.read_text(encoding="utf-8-sig"))
        except Exception:
            state = None
        if (
            state
            and state.get("workshop_id") == WORKSHOP_ID
            and state.get("modversion") == EXPECTED_MODVERSION
            and current_sha == state.get("patched_sha256", "").upper()
        ):
            source = target.read_text(encoding="utf-8")
            values = collect_direct_values(source)
            expected_values = set(mapping.values())
            unexpected = sorted(set(values) - expected_values)
            if unexpected:
                raise RuntimeError(
                    f"patched Kubek UI contains unexpected direct values: {unexpected!r}"
                )
            print("Kubek direct-UI patch is already applied and verified.")
            print(json.dumps(state, ensure_ascii=False, indent=2))
            return 0

    if current_sha != EXPECTED_ORIGINAL_SHA256:
        raise RuntimeError(
            "unexpected Kubek configGui.lua SHA256: "
            f"{current_sha}; expected original {EXPECTED_ORIGINAL_SHA256}. "
            "Re-audit the new root before patching."
        )

    source = target.read_text(encoding="utf-8")
    patched, before, after, replacements = patch_source(source, mapping)

    print(f"Kubek modversion: {modversion}")
    print(f"Game version: {gameversion}")
    print(f"Original configGui.lua SHA256: {current_sha}")
    print(f"Unique direct UI strings: {len(set(before))}")
    print(f"Direct UI occurrences: {len(before)}")
    print(f"Replacement occurrences: {replacements}")

    if args.dry_run:
        print("DryRun: source hash, version, translation coverage, and patch transform verified.")
        return 0

    if is_barotrauma_running():
        raise RuntimeError("Barotrauma is running. Close it before applying the Kubek UI patch.")

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_root = game / "_QYZ_Backup" / f"kubek-ui-{stamp}"
    backup_root.mkdir(parents=True, exist_ok=True)
    backup = backup_root / "configGui.lua"
    shutil.copy2(target, backup)

    temp = backup_root / "configGui.patched.lua"
    temp.write_text(patched, encoding="utf-8", newline="")

    # Re-read from disk before replacing the live file.
    if sha256(target) != EXPECTED_ORIGINAL_SHA256:
        raise RuntimeError("Kubek configGui.lua changed after validation; aborting patch")

    shutil.copy2(temp, target)
    patched_sha = sha256(target)

    installed = target.read_text(encoding="utf-8")
    installed_values = collect_direct_values(installed)
    expected_values = [mapping[value] for value in before]
    if collections.Counter(installed_values) != collections.Counter(expected_values):
        raise RuntimeError("installed Kubek UI patch failed direct-value verification")

    state = {
        "schema": "qyz.kubek-direct-ui-patch.v1",
        "patched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "workshop_id": WORKSHOP_ID,
        "modversion": modversion,
        "gameversion": gameversion,
        "target": str(target),
        "backup": str(backup),
        "translation_map": str(MAP_PATH),
        "translation_count": len(mapping),
        "direct_occurrences": len(before),
        "original_sha256": current_sha,
        "patched_sha256": patched_sha,
        "logic_changes": 0,
        "scope": [
            "i9s title/tip",
            "w1e title/tip",
            "c3n display labels",
            "p8x friendly labels",
            "q40 setting labels",
            "u8k enum labels",
            "f6o/y7b advanced-setting tips",
        ],
    }
    state_path.write_text(
        json.dumps(state, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("Kubek 3.5.2 direct-UI patch applied.")
    print(f"Backup: {backup}")
    print(f"Patched SHA256: {patched_sha}")
    print(f"State: {state_path}")
    print(json.dumps(state, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
