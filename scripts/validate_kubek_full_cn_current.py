import argparse
import collections
import datetime
import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

APPID = "602960"
ROOT_ID = "3822006749"


def tag_name(tag: str) -> str:
    return tag.split("}")[-1]


def resolve_mod_path(mod_dir: pathlib.Path, raw: str) -> pathlib.Path:
    value = (raw or "").replace("\\", "/")
    value = re.sub(r"^%ModDir%/?", "", value, flags=re.I)
    return mod_dir / pathlib.PurePosixPath(value)


def text_map(mod_dir: pathlib.Path):
    filelist = ET.parse(mod_dir / "filelist.xml").getroot()
    values = {}
    text_files = []
    for node in filelist.iter():
        if tag_name(node.tag).lower() != "text" or not node.attrib.get("file"):
            continue
        path = resolve_mod_path(mod_dir, node.attrib["file"])
        root = ET.parse(path).getroot()
        entries = 0
        for item in root.iter():
            if item is root or len(list(item)) > 0:
                continue
            key = item.attrib.get("identifier") or tag_name(item.tag)
            if key in values:
                raise RuntimeError(f"duplicate text key in {mod_dir.name}: {key}")
            values[key] = "".join(item.itertext()).strip()
            entries += 1
        text_files.append({
            "path": str(path.relative_to(mod_dir)).replace("\\", "/"),
            "entries": entries,
        })
    return filelist, values, text_files


def placeholders(value: str):
    patterns = (
        r"\[[^\]]+\]",
        r"\{[A-Za-z0-9_.:-]+\}",
        r"%[sdifq]",
    )
    result = []
    for pattern in patterns:
        result.extend(re.findall(pattern, value or ""))
    return collections.Counter(result)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steam-library", default=r"D:\steam")
    parser.add_argument(
        "--cn-package",
        default=str(
            pathlib.Path(__file__).resolve().parents[1]
            / "projects"
            / "latest_unrestricted_cn_2026-12-07"
            / "local_support"
            / "QYZ_Kubek_CN_Full_3.5.2"
        ),
    )
    parser.add_argument(
        "--output",
        default=str(
            pathlib.Path(__file__).resolve().parents[1]
            / "projects"
            / "latest_unrestricted_cn_2026-12-07"
            / "kubek_cn_audit"
            / "KUBEK_CN_CURRENT_VALIDATION_V1.json"
        ),
    )
    args = parser.parse_args()

    steam_library = pathlib.Path(args.steam_library)
    root_dir = steam_library / "steamapps" / "workshop" / "content" / APPID / ROOT_ID
    cn_dir = pathlib.Path(args.cn_package)
    output = pathlib.Path(args.output)

    root_fl, root_values, root_text_files = text_map(root_dir)
    cn_fl, cn_values, cn_text_files = text_map(cn_dir)

    root_keys = set(root_values)
    cn_keys = set(cn_values)
    missing = sorted(root_keys - cn_keys)
    extra = sorted(cn_keys - root_keys)

    placeholder_errors = []
    for key in sorted(root_keys & cn_keys):
        source = placeholders(root_values[key])
        target = placeholders(cn_values[key])
        if source != target:
            placeholder_errors.append({
                "key": key,
                "source": dict(source),
                "target": dict(target),
                "english": root_values[key],
                "chinese": cn_values[key],
            })

    deps = []
    for node in cn_fl.iter():
        if tag_name(node.tag).lower() == "dependency":
            deps.append(dict(node.attrib))
    dependency_ids = {
        item
        for dep in deps
        for item in dep.get("ids", "").split(",")
        if item
    }
    dependency_order_ok = bool(deps) and all(dep.get("order") == "Below" for dep in deps)

    code_files = [
        str(path.relative_to(cn_dir)).replace("\\", "/")
        for path in cn_dir.rglob("*")
        if path.is_file() and path.suffix.lower() in {".lua", ".cs", ".dll"}
    ]

    report = {
        "schema": "qyz.kubek-cn-current-validation.v1",
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "root_id": ROOT_ID,
        "root_name": root_fl.attrib.get("name", ""),
        "root_modversion": root_fl.attrib.get("modversion", ""),
        "root_gameversion": root_fl.attrib.get("gameversion", ""),
        "cn_package_name": cn_fl.attrib.get("name", ""),
        "cn_package_modversion": cn_fl.attrib.get("modversion", ""),
        "root_keys": len(root_keys),
        "cn_keys": len(cn_keys),
        "missing": missing,
        "extra": extra,
        "placeholder_errors": placeholder_errors,
        "dependencies": deps,
        "dependency_ids": sorted(dependency_ids),
        "dependency_order_ok": dependency_order_ok,
        "root_text_files": root_text_files,
        "cn_text_files": cn_text_files,
        "code_files": code_files,
    }
    report["pass"] = (
        len(root_keys) == len(cn_keys)
        and not missing
        and not extra
        and not placeholder_errors
        and ROOT_ID in dependency_ids
        and dependency_order_ok
        and not code_files
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report["pass"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
