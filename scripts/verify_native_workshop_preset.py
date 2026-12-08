"""Build a native all-Workshop preset from a pinned profile and owner downloads.

Offline and read-only except an explicitly requested new directory outside the
game, cache, and repository. Never publish the preset, bindings, or owner snapshot.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
from hashlib import file_digest, sha256
from io import BytesIO
import json
import os
from pathlib import Path, PureWindowsPath
import re
import stat
import sys
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

ID = re.compile(r"[1-9][0-9]{6,19}\Z", re.ASCII)
HEX = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)
GIT = re.compile(r"[0-9a-f]{40}\Z", re.ASCII)
RAW_METHODS = {"windows-runner", "canonical-tree"}
MAX_RUNTIME_ARCHIVE = 32 * 1024 * 1024
MAX_RUNTIME_JSON = 2 * 1024 * 1024
RESERVED = {"steam", "steamapps", "localmods", "workshopmods", "modlists", "barotrauma", ".git"}


class Blocked(Exception):
    """Only static error codes, never an input ID, path, name, or value."""


def require(value, code):
    if not value:
        raise Blocked(code)


def sha(data):
    return sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def workshop_id(value):
    require(isinstance(value, str) and ID.fullmatch(value) and int(value) < 2**64, "INVALID_ID")
    return value


def hex_digest(value):
    require(isinstance(value, str) and HEX.fullmatch(value), "INVALID_HASH")
    return value


def field_map(data, key, code):
    require(isinstance(data, list), code)
    out = {}
    for row in data:
        name = row[key]
        require(isinstance(name, str) and name and name not in out, code)
        out[name] = row
    return out


def ids(data):
    require(isinstance(data, list), "MALFORMED_ID_LIST")
    out = [workshop_id(x) for x in data]
    require(len(out) == len(set(out)), "DUPLICATE_ID")
    return out


def clean_stat(path):
    meta = path.lstat()
    require(not stat.S_ISLNK(meta.st_mode) and not getattr(meta, "st_file_attributes", 0) & 0x400, "LINK_OR_REPARSE")
    return meta


def safe_dir(path):
    require(".." not in path.parts, "PARENT_TRAVERSAL_FORBIDDEN")
    path = Path(os.path.abspath(path))
    for p in (path, *path.parents):
        require(stat.S_ISDIR(clean_stat(p).st_mode), "NOT_A_DIRECTORY")
    return path


def read_file(path, byte_limit=None):
    path = safe_dir(path.parent) / path.name
    info = clean_stat(path)
    require(stat.S_ISREG(info.st_mode), "NOT_A_REGULAR_FILE")
    if byte_limit is None:
        return path.read_bytes()
    require(info.st_size <= byte_limit, "INPUT_TOO_LARGE")
    with path.open("rb") as stream:
        raw = stream.read(byte_limit + 1)
    require(len(raw) <= byte_limit, "INPUT_TOO_LARGE")
    return raw


def verify_runtime_archive(plan, archive):
    """The pinned public Windows artifact must itself bind the source and trees."""
    evidence = plan["runtime_evidence"]
    require(sha(archive) == hex_digest(evidence["artifact_sha256"]), "RUNTIME_ARTIFACT_DIGEST_DRIFT")
    with ZipFile(BytesIO(archive)) as zipf:
        entry = [record for record in zipf.infolist() if record.filename == "server.json"]
        require(len(entry) == 1 and 0 < entry[0].file_size <= MAX_RUNTIME_JSON, "RUNTIME_RECEIPT_MISSING_OR_LARGE")
        with zipf.open(entry[0]) as stream:
            receipt = json.loads(stream.read(MAX_RUNTIME_JSON + 1))
    require(receipt["status"] == "PASS" and receipt["target_game_version"] == plan["game_version"]
            and receipt["checked_out_sha"] == evidence["checked_out_commit"]
            and receipt["profile_file_sha256"] == plan["profile_sha256"] == evidence["profile_sha256"]
            and receipt["fresh_windows_lifecycle"]["status"] == "PASS"
            and receipt["reload_windows_lifecycle"]["status"] == "PASS", "RUNTIME_SOURCE_RECEIPT_DRIFT")
    fingerprints = field_map(receipt["package_payload_fingerprints"], "folder", "DUPLICATE_RUNTIME_PACKAGE")
    for wid, row in plan["public_downloads"].items():
        if wid not in plan["subscribe_only"]:
            observed = fingerprints.get(wid)
            require(observed is not None and row["method"] == "windows-runner"
                    and observed["payload_sha256"] == row["sha256"]
                    and observed["file_count"] == row["file_count"], "RUNTIME_PUBLIC_TREE_PLAN_DRIFT")
    return sha(encoded(receipt))


def read_json(path):
    raw = read_file(path)
    obj = json.loads(raw.decode("utf-8-sig"))
    require(isinstance(obj, dict), "JSON_NOT_OBJECT")
    return obj, sha(raw)


def relative_name(path):
    require(isinstance(path, str) and 0 < len(path) <= 1024 and not re.search(r'[\\:\x00-\x1f]', path), "UNSAFE_ASSET_NAME")
    require(all(p not in {"", ".", ".."} and p[-1] not in {" ", "."} for p in path.split("/")), "UNSAFE_ASSET_NAME")
    return path


def asset_map(rows, digest_only=False):
    require(isinstance(rows, dict), "INVALID_ASSET_MAP")
    require(len({relative_name(k).casefold() for k in rows}) == len(rows), "CASE_COLLISION")
    for row in rows.values():
        if digest_only:
            hex_digest(row)
        else:
            require(row["method"] in {"raw", "utf8-lf"}, "UNKNOWN_ASSET_METHOD")
            hex_digest(row["sha256"])
    return rows


def file_tree(package):
    require(stat.S_ISDIR(clean_stat(package).st_mode), "PACKAGE_MISSING")
    seen = set()
    files = {}
    pending = [package]
    while pending:
        for file in pending.pop().iterdir():
            key = relative_name(file.relative_to(package).as_posix())
            require(key.casefold() not in seen, "CASE_COLLISION")
            seen.add(key.casefold())
            before = clean_stat(file)
            if stat.S_ISDIR(before.st_mode):
                pending.append(file)
                continue
            require(stat.S_ISREG(before.st_mode), "NOT_A_REGULAR_FILE")
            with file.open("rb") as stream:
                value = file_digest(stream, "sha256").hexdigest()
            after = clean_stat(file)
            require((before.st_size, before.st_mtime_ns, before.st_ino) ==
                    (after.st_size, after.st_mtime_ns, after.st_ino), "FILE_CHANGED_WHILE_HASHING")
            files[key] = value
    require("filelist.xml" in files, "FILELIST_MISSING")
    return files


def pack_digest(files, method):
    require(method in RAW_METHODS, "UNKNOWN_PACKAGE_METHOD")
    if method == "canonical-tree":
        return sha(encoded(files))
    order = sorted(files, key=PureWindowsPath)
    raw = json.dumps([[p, files[p]] for p in order], ensure_ascii=False, separators=(",", ":"))
    return sha(raw.encode("utf-8"))


def xml(data):
    require(b"<!DOCTYPE" not in data.upper() and b"<!ENTITY" not in data.upper() and b"\0" not in data, "UNSUPPORTED_XML")
    return ET.fromstring(data)


def normalise(raw, method):
    if method == "raw":
        return raw
    s = raw.decode("utf-8-sig").replace("\r\n", "\n")
    require("\r" not in s and "\x00" not in s, "UNSUPPORTED_TEXT")
    return s.encode("utf-8")


def parse_profile(data):
    obj = xml(data)
    require(obj.tag == "mods" and len(obj) >= 2 and obj[0].tag == "Vanilla" and not obj[0].attrib, "INVALID_SOURCE_PROFILE")
    result = []
    for n in obj[1:]:
        require(n.tag in {"Workshop", "Local"} and not len(n) and n.get("name"), "INVALID_PROFILE_ENTRY")
        name = n.attrib["name"]
        if n.tag == "Workshop":
            require(set(n.attrib) == {"name", "id"}, "INVALID_PROFILE_ATTRIBUTES")
            key = workshop_id(n.attrib["id"])
        else:
            require(set(n.attrib) == {"name"}, "INVALID_PROFILE_ATTRIBUTES")
            key = name
        result.append((n.tag, key, name))
    require(len({(t, k) for t, k, _ in result}) == len(result), "DUPLICATE_SOURCE_SLOT")
    return result


def checked_clock(value, max_age_hours, now):
    require(isinstance(value, str), "NO_OWNER_TIMESTAMP")
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(instant.tzinfo is not None, "NO_OWNER_TIMEZONE")
    require(now - timedelta(hours=max_age_hours) <= instant <= now + timedelta(minutes=5), "OWNER_SNAPSHOT_STALE")


def owner_members(snapshot, expected_id, max_age_hours, now):
    require(snapshot["ownerVerified"] is True and snapshot["visibility"].casefold() == "private", "WRONG_COLLECTION_SCOPE")
    require(workshop_id(snapshot["collectionId"]) == expected_id, "WRONG_COLLECTION")
    checked_clock(snapshot["checkedUtc"], max_age_hours, now)
    rows = field_map(snapshot["orderedMembers"], "id", "DUPLICATE_COLLECTION_MEMBER")
    require(len(rows) == snapshot["uniqueMembers"] == snapshot["orderedMemberCount"], "INCOMPLETE_OWNER_SNAPSHOT")
    for item_id in rows:
        workshop_id(item_id)
    return rows


def reach_closure(active, soft, members):
    combined = set(active) | set(soft)
    require(set(active).isdisjoint(soft) and len(set(active)) == len(active), "DUPLICATE_NATIVE_SLOT")
    require(combined <= members.keys(), "TARGET_NOT_IN_OWNER_SNAPSHOT")
    required_by = {}
    for item in combined:
        row = members[item]
        require(str(row["appId"]) == "602960", "WRONG_WORKSHOP_APP")
        edges = row["workshopRequired"]
        require(isinstance(edges, list), "REQUIRED_ITEMS_UNREADABLE")
        required_by[item] = sorted(ids([e["id"] if isinstance(e, dict) else e for e in edges]))
    visited = set()
    pending = list(active)
    while pending:
        item = pending.pop()
        if item in visited:
            continue
        require(item in required_by, "UNKNOWN_REQUIRED_ITEM")
        visited.add(item)
        pending.extend(required_by[item])
    require(visited == combined, "SUBSCRIPTION_CLOSURE_DRIFT")
    return required_by


def compare_owned(home, profile_name, item_id, row, bind, source):
    require(row["ownerIsCollectionOwner"] is True and row["visibility"].casefold() == "private", "WRONG_SUPPORT_OWNER")
    files = file_tree(home)
    frozen = asset_map(source["assets"])
    raw = asset_map(bind["raw_assets"], digest_only=True)
    require(set(raw) == set(frozen) and "filelist.xml" in raw, "SUPPORT_BINDING_INVENTORY_DRIFT")
    require(set(raw) <= files.keys(), "SUPPORT_FILES_MISSING")
    optional = source.get("allowed_non_runtime_documents", [])
    require(isinstance(optional, list) and all(relative_name(x).endswith((".md", ".txt", ".json", ".tsv")) for x in optional), "UNSAFE_DOCUMENT_EXEMPTION")
    extras = files.keys() - raw.keys()
    require(extras <= set(optional), "UNEXPECTED_SUPPORT_ASSET")
    contents = {}
    for p, h in raw.items():
        value = read_file(home / p)
        require(sha(value) == h == files[p], "OWNED_RAW_BYTES_DRIFT")
        require(sha(normalise(value, frozen[p]["method"])) == frozen[p]["sha256"], "OWNED_SOURCE_BYTES_DRIFT")
        contents[p] = value
    for p in extras:
        terms = (p.casefold(), Path(p).name.casefold())
        def references(value):
            # Prefer real Unicode case comparison for UTF-8 XML/Lua; never
            # silently exempt a referenced document in a non-text asset.
            try:
                source_text = value.decode("utf-8-sig").casefold()
                return any(term in source_text for term in terms)
            except UnicodeError:
                return any(term.encode("utf-8") in value.lower() for term in terms)
        require(stat.S_ISREG(clean_stat(home / p).st_mode) and not any(references(b) for b in contents.values()),
                "DOCUMENT_REFERENCED_BY_RUNTIME")
    manifest = xml(contents["filelist.xml"])
    require(manifest.tag.casefold() == "contentpackage" and manifest.get("name") == profile_name and
            manifest.get("steamworkshopid", "") in {"", "0", item_id}, "WRONG_SUPPORT_MANIFEST")
    return {"sha256": pack_digest(files,"canonical-tree"), "file_count": len(files),
            "raw_assets": raw, "non_runtime_documents": sorted(extras)}


def verify(plan, source, binding_input, snapshot, raw_root, now, max_age_hours):
    require(plan["schema"] == binding_input["schema"] == 1 and plan["app_id"] == "602960", "UNSUPPORTED_SCHEMA")
    require(isinstance(plan["game_version"], str) and re.fullmatch(r"\d+\.\d+\.\d+\.\d+", plan["game_version"]), "INVALID_GAME_VERSION")
    require(GIT.fullmatch(plan["source_commit"]) and
            GIT.fullmatch(plan["runtime_evidence"]["checked_out_commit"]), "INVALID_SOURCE_COMMIT")
    hex_digest(plan["runtime_evidence"]["artifact_sha256"])
    source_hash = sha(source)
    require(source_hash == hex_digest(plan["profile_sha256"]) ==
            plan["runtime_evidence"]["profile_sha256"] ==
            binding_input["source_profile_sha256"], "PROFILE_DIGEST_DRIFT")
    listed = parse_profile(source)
    members = owner_members(snapshot, workshop_id(plan["collection_id"]), max_age_hours, now)
    expect_public = plan["public_downloads"]
    expect_owned = plan["owned_supports"]
    private = field_map(binding_input["supports"], "local_name", "DUPLICATE_OWNER_BINDING")
    expected_public = {key for t, key, _ in listed if t == "Workshop"}
    expected_local = {key for t, key, _ in listed if t == "Local"}
    soft = ids(plan["subscribe_only"])
    require(expected_public.isdisjoint(soft) and set(expect_public) == expected_public | set(soft), "PUBLIC_PLAN_DRIFT")
    require(expected_local == set(expect_owned) == set(private), "OWNED_PLAN_DRIFT")
    positions = {(tag, key): i for i, (tag, key, _) in enumerate(listed)}
    for name, support in expect_owned.items():
        for dependency in ids(support.get("requires_public_before", [])):
            require(dependency in expected_public and positions["Workshop", dependency] < positions["Local", name], "UNSATISFIED_LOAD_ORDER")
    active = [key if tag == "Workshop" else workshop_id(private[key]["workshop_id"]) for tag, key, _ in listed]
    dependencies = reach_closure(active, soft, members)
    public = {}
    for item, spec in expect_public.items():
        files = file_tree(raw_root / item)
        actual = pack_digest(files, spec["method"])
        require(actual == hex_digest(spec["sha256"]) and len(files) == spec["file_count"], "PUBLIC_RAW_BYTES_DRIFT")
        public[item] = {"sha256": actual, "method": spec["method"], "file_count": len(files),
                        "role": "subscribe-only" if item in soft else "active"}
    owned = {}
    output = ET.Element("mods", {"name": plan["preset_name"]})
    ET.SubElement(output, "Vanilla")
    for (tag, key, name), item in zip(listed, active, strict=True):
        if tag == "Local":
            owned[item] = compare_owned(raw_root / item, name, item, members[item], private[key], expect_owned[key])
        ET.SubElement(output, "Workshop", {"name": name, "id": item})
    ET.indent(output)
    output_bytes = ET.tostring(output, encoding="utf-8", xml_declaration=True)
    report = {"schema": 1, "status": "STATIC_OWNER_RAW_PASS", "game_version": plan["game_version"],
              "source_profile_sha256": source_hash, "source_commit": plan["source_commit"], "observed_utc": now.isoformat(),
              "runtime_reference": plan["runtime_evidence"], "native_preset_sha256": sha(output_bytes),
              "active_order": active, "subscribe_only": soft, "verified_children": dependencies,
              "public_downloads": public, "owner_downloads": owned, "membership_verified_count": len(dependencies),
              "native_runtime": "NOT_RUN", "client_gui": "NOT_RUN", "steam_writes": 0}
    return output_bytes, report


def output_parent(destination, raw_root):
    require(".." not in destination.parts, "PARENT_TRAVERSAL_FORBIDDEN")
    destination = Path(os.path.abspath(destination))
    parent = safe_dir(destination.parent)
    require(not any(x.casefold() in RESERVED for x in destination.parts), "GAME_OR_REPO_OUTPUT_FORBIDDEN")
    require(not parent.is_relative_to(raw_root) and destination != raw_root, "RAW_CACHE_OUTPUT_FORBIDDEN")
    for p in (parent, *parent.parents):
        require(not (p / ".git").exists() and not (p / ".git").is_symlink(), "GAME_OR_REPO_OUTPUT_FORBIDDEN")
    require(os.name == "posix", "OUTPUT_PRIVACY_UNVERIFIED_ON_THIS_OS")
    require(clean_stat(parent).st_mode & 0o077 == 0 and clean_stat(parent).st_uid == os.geteuid(), "OUTPUT_PARENT_NOT_PRIVATE")
    require(not destination.exists() and not destination.is_symlink(), "OUTPUT_ALREADY_EXISTS")
    return parent, destination


def persist(destination, raw_root, preset, report):
    parent, destination = output_parent(destination, raw_root)
    # Exclusive output dir prevents overwriting/replacing any older receipt.
    destination.mkdir(mode=0o700)
    completed = []
    try:
        for name, data in (("NATIVE_WORKSHOP_PRESET.xml", preset), ("PRIVATE_READBACK.json", encoded(report))):
            target = destination / name
            with os.fdopen(os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600), "wb") as f:
                completed.append(target)
                f.write(data)
    except OSError:
        for f in completed:
            f.unlink(missing_ok=True)
        destination.rmdir()
        raise


def cli(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "profile", "runtime-evidence-archive", "owner-snapshot", "private-bindings", "raw-download-root"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--plan-sha256", required=True)
    parser.add_argument("--owner-max-age-hours", type=int, default=24)
    parser.add_argument("--out", type=Path, help="new private review directory; omit for zero writes")
    args = parser.parse_args(argv)
    try:
        require(1 <= args.owner_max_age_hours <= 168, "INVALID_MAX_AGE")
        plan, plan_hash = read_json(args.plan)
        require(plan_hash == hex_digest(args.plan_sha256), "PUBLIC_PLAN_DIGEST_DRIFT")
        runtime_receipt_sha = verify_runtime_archive(plan, read_file(args.runtime_evidence_archive, MAX_RUNTIME_ARCHIVE))
        raw = safe_dir(args.raw_download_root)
        if args.out:
            output_parent(args.out, raw)
        private, private_hash = read_json(args.private_bindings)
        owner, owner_hash = read_json(args.owner_snapshot)
        preset, report = verify(plan, read_file(args.profile), private, owner, raw, datetime.now(timezone.utc), args.owner_max_age_hours)
        report.update({"plan_sha256": plan_hash, "bound_runtime_receipt_canonical_sha256": runtime_receipt_sha,
                       "private_binding_sha256": private_hash, "private_owner_snapshot_sha256": owner_hash})
        if args.out:
            persist(args.out, raw, preset, report)
        print(json.dumps({k: report[k] for k in ("status", "game_version", "source_profile_sha256",
                                                "native_preset_sha256", "membership_verified_count", "native_runtime",
                                                "client_gui", "steam_writes")} | {"active": len(report["active_order"]),
                                                                                "subscribe_only": len(report["subscribe_only"])}))
        return 0
    except Blocked as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, ET.ParseError, BadZipFile, RuntimeError):
        print(json.dumps({"status": "BLOCKED", "reason": "MISSING_OR_MALFORMED_INPUT"}))
    return 2


if __name__ == "__main__":
    sys.exit(cli())
