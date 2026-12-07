import json
import pathlib
import re
import xml.etree.ElementTree as ET
from collections import Counter

ROOT = pathlib.Path(
    r"C:\Users\33086\AppData\Local\Daedalic Entertainment GmbH\Barotrauma\WorkshopMods\Installed\3822006749"
)
CN = pathlib.Path(
    r"D:\baro_mod_sources\barotrauma-workshop-research-latest\projects\latest_unrestricted_cn_2026-12-07\local_support\QYZ_Kubek_CN_Full_3.5.2"
)
LUA = ROOT / "Lua" / "SBAI" / "Client" / "configGui.lua"
OUT = pathlib.Path(
    r"D:\baro_mod_sources\barotrauma-workshop-research-latest\projects\latest_unrestricted_cn_2026-12-07\kubek_cn_audit\KUBEK_DIRECT_UI_XML_REUSE_3.5.2_V1.json"
)


def table_region(source: str, name: str) -> str:
    match = re.search(r"local\s+" + re.escape(name) + r"\s*=\s*\{", source)
    if not match:
        raise RuntimeError(f"table not found: {name}")
    i = match.end()
    depth = 1
    quote = None
    escaped = False
    while i < len(source) and depth:
        ch = source[i]
        if quote is not None:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = None
        else:
            if ch in {'"', "'"}:
                quote = ch
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
        i += 1
    return source[match.end(): i - 1]


def tag_name(tag: str) -> str:
    return tag.split("}")[-1]


def text_map(mod_dir: pathlib.Path) -> dict[str, str]:
    values = {}
    filelist = ET.parse(mod_dir / "filelist.xml").getroot()
    for node in filelist.iter():
        if tag_name(node.tag).lower() != "text" or not node.attrib.get("file"):
            continue
        raw = node.attrib["file"].replace("\\", "/")
        raw = re.sub(r"^%ModDir%/?", "", raw, flags=re.I)
        path = mod_dir / pathlib.PurePosixPath(raw)
        root = ET.parse(path).getroot()
        for item in root.iter():
            if item is root or len(list(item)) > 0:
                continue
            key = item.attrib.get("identifier") or tag_name(item.tag)
            values[key] = "".join(item.itertext()).strip()
    return values


source = LUA.read_text(encoding="utf-8")
items: list[tuple[str, str]] = []

for match in re.finditer(r'title\s*=\s*"((?:\\.|[^"\\])*)"', table_region(source, "i9s")):
    items.append(("i9s.title", match.group(1)))
for match in re.finditer(r'tip\s*=\s*"((?:\\.|[^"\\])*)"', table_region(source, "i9s")):
    items.append(("i9s.tip", match.group(1)))
for match in re.finditer(r'title\s*=\s*"((?:\\.|[^"\\])*)"', table_region(source, "w1e")):
    items.append(("w1e.title", match.group(1)))
for match in re.finditer(r'tip\s*=\s*"((?:\\.|[^"\\])*)"', table_region(source, "w1e")):
    items.append(("w1e.tip", match.group(1)))

assignment_pattern = re.compile(
    r'(?:\[[^\]]+\]|[A-Za-z0-9_.]+)\s*=\s*"((?:\\.|[^"\\])*)"'
)
for table_name in ("c3n", "p8x", "q40", "u8k"):
    for match in assignment_pattern.finditer(table_region(source, table_name)):
        items.append((table_name, match.group(1)))

for name in ("f6o", "y7b"):
    match = re.search(r'local\s+' + name + r'\s*=\s*"((?:\\.|[^"\\])*)"', source)
    if match:
        items.append((name, match.group(1)))

english = text_map(ROOT)
chinese = text_map(CN)
by_value: dict[str, list[str]] = {}
for key, value in english.items():
    by_value.setdefault(value, []).append(key)

unique: dict[str, set[str]] = {}
for context, value in items:
    unique.setdefault(value, set()).add(context)

matched = []
unmatched = []
for value, contexts in unique.items():
    keys = by_value.get(value, [])
    if keys:
        matched.append({
            "english": value,
            "contexts": sorted(contexts),
            "keys": keys,
            "chinese_candidates": [chinese[key] for key in keys if key in chinese],
        })
    else:
        unmatched.append({
            "english": value,
            "contexts": sorted(contexts),
        })

report = {
    "total_direct_unique": len(unique),
    "matched_exact": len(matched),
    "unmatched": len(unmatched),
    "unmatched_by_context": dict(
        Counter(context for item in unmatched for context in item["contexts"])
    ),
    "matched": matched,
    "unmatched_items": unmatched,
}
OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({
    key: report[key]
    for key in ("total_direct_unique", "matched_exact", "unmatched", "unmatched_by_context")
}, ensure_ascii=False, indent=2))
print("\nMATCHED SAMPLE")
for item in matched[:25]:
    print(repr(item["english"]), "=>", item["chinese_candidates"][:1], item["keys"][:2])
print("\nUNMATCHED SAMPLE")
for item in unmatched[:120]:
    print(item["contexts"], repr(item["english"]))
