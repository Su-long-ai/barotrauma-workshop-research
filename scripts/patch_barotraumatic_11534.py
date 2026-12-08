#!/usr/bin/env python3
import argparse
import datetime
import hashlib
import json
import pathlib
import shutil
import xml.etree.ElementTree as ET

EXPECTED = {
    "steamworkshopid": "2518816103",
    "modversion": "1.0.282",
    "gameversion": "1.15.34.1",
}
TEST_EVENT_REL = "Events/TESTevents.xml"
TEST_EVENT_ID = "SPAWNALLBTCMONSTERS"


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def norm_mod_file(value: str) -> str:
    s = value.replace("\\", "/")
    for prefix in ("%ModDir%/", "%ModDir%\\"):
        if s.startswith(prefix):
            s = s[len(prefix):]
            break
    return s.lstrip("/")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=pathlib.Path)
    ap.add_argument("dst", type=pathlib.Path)
    ap.add_argument("--report", type=pathlib.Path, required=True)
    args = ap.parse_args()

    filelist = args.src / "filelist.xml"
    if not filelist.exists():
        raise SystemExit("fail-closed: Barotraumatic filelist.xml missing")
    tree = ET.parse(filelist)
    root = tree.getroot()
    observed = {k: root.attrib.get(k, "") for k in EXPECTED}
    if observed != EXPECTED:
        raise SystemExit(
            "fail-closed: unsupported Barotraumatic package metadata: "
            + json.dumps(observed, ensure_ascii=False)
        )

    test_file = args.src / TEST_EVENT_REL
    if not test_file.exists():
        raise SystemExit("fail-closed: registered TESTevents.xml missing")
    test_tree = ET.parse(test_file)
    test_root = test_tree.getroot()
    event_nodes = [
        n for n in test_root.iter()
        if n.tag.split("}")[-1].lower() == "scriptedevent"
        and n.attrib.get("identifier") == TEST_EVENT_ID
    ]
    if len(event_nodes) != 1:
        raise SystemExit(
            f"fail-closed: expected one {TEST_EVENT_ID} scripted event, got {len(event_nodes)}"
        )
    watcher_refs = [
        dict(n.attrib) for n in event_nodes[0].iter()
        if n.tag.split("}")[-1].lower() == "spawnaction"
        and (n.attrib.get("SpeciesName") or n.attrib.get("speciesname", "")).lower() == "watcherwanderer"
    ]
    if len(watcher_refs) != 1:
        raise SystemExit(
            f"fail-closed: expected one Watcherwanderer test spawn, got {len(watcher_refs)}"
        )

    registered = []
    target_nodes = []
    for node in list(root):
        if node.tag.split("}")[-1].lower() != "randomevents":
            continue
        rel = norm_mod_file(node.attrib.get("file", ""))
        registered.append(rel)
        if rel.lower() == TEST_EVENT_REL.lower():
            target_nodes.append(node)
    if len(target_nodes) != 1:
        raise SystemExit(
            f"fail-closed: expected one registered {TEST_EVENT_REL}, got {len(target_nodes)}"
        )

    if args.dst.exists():
        shutil.rmtree(args.dst)
    shutil.copytree(args.src, args.dst)

    dst_filelist = args.dst / "filelist.xml"
    dst_tree = ET.parse(dst_filelist)
    dst_root = dst_tree.getroot()

    # Any content mutation invalidates the Workshop-generated expectedhash.
    # The source fingerprints above remain the fail-closed integrity anchor for this recipe.
    old_expectedhash = dst_root.attrib.pop("expectedhash", None)

    # Normalize registered Character path casing for Linux. Current 1.0.282 contains
    # 25 case-only filelist mismatches; all resolve uniquely to an existing file.
    file_map = {}
    for p in args.dst.rglob("*"):
        if p.is_file():
            rel = p.relative_to(args.dst).as_posix()
            file_map.setdefault(rel.lower(), []).append(rel)
    character_case_rewrites = []
    character_true_missing = []
    for node in dst_root:
        if node.tag.split("}")[-1].lower() != "character":
            continue
        raw = node.attrib.get("file", "")
        rel = norm_mod_file(raw)
        exact = args.dst / pathlib.PurePosixPath(rel)
        if exact.exists():
            continue
        matches = file_map.get(rel.lower(), [])
        if len(matches) == 1:
            actual = matches[0]
            before = raw
            node.set("file", "%ModDir%/" + actual)
            character_case_rewrites.append({"before": before, "after": node.attrib["file"]})
        else:
            character_true_missing.append({"registered": raw, "matches": matches})
    if character_true_missing:
        raise SystemExit(
            "fail-closed: registered Character path has no unique file match: "
            + json.dumps(character_true_missing, ensure_ascii=False)
        )
    if len(character_case_rewrites) != 25:
        raise SystemExit(
            f"fail-closed: expected 25 Character case-only rewrites, got {len(character_case_rewrites)}"
        )

    removed = []
    for node in list(dst_root):
        if node.tag.split("}")[-1].lower() != "randomevents":
            continue
        rel = norm_mod_file(node.attrib.get("file", ""))
        if rel.lower() == TEST_EVENT_REL.lower():
            removed.append(dict(node.attrib))
            dst_root.remove(node)
    if len(removed) != 1:
        raise SystemExit(f"fail-closed: destination removal count={len(removed)}")
    ET.indent(dst_tree, space="  ")
    dst_tree.write(dst_filelist, encoding="utf-8", xml_declaration=True)

    post = ET.parse(dst_filelist).getroot()
    post_test = [
        dict(n.attrib) for n in post
        if n.tag.split("}")[-1].lower() == "randomevents"
        and norm_mod_file(n.attrib.get("file", "")).lower() == TEST_EVENT_REL.lower()
    ]
    if post_test:
        raise SystemExit("postcondition failed: TESTevents.xml remains registered")

    report = {
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "source_workshop_id": EXPECTED["steamworkshopid"],
        "target_gameversion": "1.15.34.1",
        "source_package": observed,
        "source_filelist_sha256": sha256(filelist),
        "source_testevents_sha256": sha256(test_file),
        "registered_random_events_before": registered,
        "removed_expectedhash": old_expectedhash,
        "character_case_rewrite_count": len(character_case_rewrites),
        "character_case_rewrites": character_case_rewrites,
        "registered_character_true_missing": character_true_missing,
        "removed_registration": removed,
        "test_event_identifier": TEST_EVENT_ID,
        "watcherwanderer_test_spawn_refs": watcher_refs,
        "registered_testevents_after": post_test,
        "reason": (
            "TESTevents.xml is explicitly a spawn-all debugging event and currently contains "
            "SpawnAction entries for species absent from the current registered Character set. "
            "Remove only its registration; keep the file itself untouched for upstream inspection."
        ),
        "pass": len(removed) == 1 and not post_test and len(character_case_rewrites) == 25 and not character_true_missing and old_expectedhash is not None,
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
