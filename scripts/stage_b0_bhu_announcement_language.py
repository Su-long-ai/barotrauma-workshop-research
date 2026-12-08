"""Normalize the locale alias in an independently pinned user-owned B0 download.

Default: read-only, calculate the exact correction from the approved source.
Optional : POSIX-only, write a standalone Announcements.xml to a new owner-only
review folder; never install, modify workshop files, or republish copied XML.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sys
from xml.etree import ElementTree as ET

PROFILE = "3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad"
CHINESE_PROVIDER_ID = "3638836658"
ROOT_PLUGIN_ID = "3231293294"
CHINESE_SOURCE_SHA = "cedc70b96b56d0ea8c65ca926ebacd54b65ac291cc9bdb1a7e40df9f43e5743a"
EXPECTED_IDS = (
    "rework", "ny2026", "update_2_1_1_0", "update_2_1_1_1",
    "update_2_1_2_0", "update_2_1_2_1", "update_2_2_0_0",
)
ALIASES = re.compile(rb'(\b(?:language|lang)\s*=\s*)(["\'])SimplifiedChinese\2')
XML_LIMIT = 256 * 1024


class Blocked(Exception):
    pass


def require(condition, code):
    if not condition:
        raise Blocked(code)


def digest(data):
    return sha256(data).hexdigest()


def parse_xml(raw):
    require(b"\0" not in raw and b"<!DOCTYPE" not in raw.upper()
            and b"<!ENTITY" not in raw.upper(), "UNSUPPORTED_XML")
    return ET.fromstring(raw)


def rows(raw):
    root = parse_xml(raw)
    require(root.tag == "announcements" and len(root) > 0, "WRONG_ROOT")
    obj = {}
    for a in root:
        require(a.tag == "announcement" and a.get("id") and a.get("id") not in obj, "INVALID_OR_DUPLICATE_ANNOUNCEMENT")
        texts = {}
        for child in a:
            require(child.tag in {"title", "body"} and not len(child), "UNEXPECTED_SCHEMA")
            lang = child.get("language", "") or child.get("lang", "")
            k = (child.tag, lang.casefold())
            require(k not in texts and (child.text or "").strip(), "MISSING_OR_DUPLICATE_LANGUAGE")
            texts[k] = child.text
        obj[a.get("id")] = (dict(a.attrib), texts)
    return obj


def resolve_record(record, name, language="Simplified Chinese", fallback="English"):
    """Mirror the relevant dictionary lookup (comparers ignore case, not spaces)."""
    attrs, values = record
    return (values.get((name, language.casefold())) or values.get((name, fallback.casefold()))
            or attrs.get(name) or (attrs["id"] if name == "title" else ""))


def normalize(original, source_sha, expected_ids):
    require(len(original) <= XML_LIMIT and digest(original) == source_sha, "SOURCE_DRIFT")
    prior = rows(original)
    require(tuple(prior) == expected_ids, "ANNOUNCEMENT_ID_OR_SEQUENCE_DRIFT")
    old, new = "simplifiedchinese", "simplified chinese"
    expected = {}
    for key, (attr, texts) in prior.items():
        revised = dict(texts)
        for suffix in ("title", "body"):
            before = (suffix, old)
            after = (suffix, new)
            require(before in revised and after not in revised and (suffix, "english") in revised,
                    "LOCALE_SOURCE_DRIFT")
            require(resolve_record(prior[key], suffix) == texts[(suffix,"english")], "EXPECTED_FALLBACK_NOT_REPRODUCED")
            revised[after] = revised.pop(before)
        expected[key] = (attr, revised)
    transformed, count = ALIASES.subn(lambda match: (
        match.group(1) + match.group(2) + b"Simplified Chinese" + match.group(2)), original)
    require(count == len(expected_ids) * 2 and len(transformed) == len(original) + count, "UNEXPECTED_LEXICAL_DIFF")
    after = rows(transformed)
    require(after == expected and tuple(after) == expected_ids, "SEMANTIC_DRIFT")
    for key in expected_ids:
        for field in ("title", "body"):
            require(resolve_record(after[key], field) == prior[key][1][(field, old)], "TARGET_LANGUAGE_NOT_SELECTED")
            for language in ("English", "Russian", "unmapped"):
                require(resolve_record(after[key], field, language) == resolve_record(prior[key], field, language),
                        "OTHER_LANGUAGE_DRIFT")
    return transformed, count


def no_link(path):
    s = path.lstat()
    require(not stat.S_ISLNK(s.st_mode) and not (getattr(s, "st_file_attributes", 0) & 0x400), "LINK_FORBIDDEN")
    return s


def safe_dir(path):
    require(".." not in path.parts, "PARENT_TRAVERSAL_FORBIDDEN")
    path = path.absolute()
    for p in (path, *path.parents):
        require(stat.S_ISDIR(no_link(p).st_mode), "DIRECTORY_NOT_FOUND")
    return path


def read_source(path):
    require(path.name.casefold() == "announcements.xml", "UNEXPECTED_INPUT")
    target = safe_dir(path.parent) / path.name
    stats = no_link(target)
    require(stat.S_ISREG(stats.st_mode) and stats.st_size <= XML_LIMIT, "UNEXPECTED_INPUT")
    with target.open("rb") as f:
        return f.read(XML_LIMIT + 1)


def stage(folder, transformed):
    require(os.name == "posix", "OUTPUT_PRIVACY_UNVERIFIED_ON_THIS_OS")
    require(".." not in folder.parts, "PARENT_TRAVERSAL_FORBIDDEN")
    folder = folder.absolute()
    parent = safe_dir(folder.parent)
    # No stage under untrusted paths, live game/cache folders or Git.
    blocked_dirs = {"steam", "steamapps", "barotrauma", "localmods", "workshop", "workshopmods", "modlists", ".git"}
    require(not blocked_dirs & {p.casefold() for p in folder.parts}, "LIVE_OR_GIT_OUTPUT_FORBIDDEN")
    require(not any((a / ".git").exists() or (a / ".git").is_symlink()
                    for a in (parent, *parent.parents)), "LIVE_OR_GIT_OUTPUT_FORBIDDEN")
    # Anchor the actual owner-only directory and output with POSIX dir FDs.
    dflags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    pfd = os.open(parent, dflags)
    try:
        ps = os.fstat(pfd)
        require(ps.st_uid == os.geteuid() and not (ps.st_mode & 0o077), "OUTPUT_PARENT_NOT_PRIVATE")
        os.mkdir(folder.name, mode=0o700, dir_fd=pfd)
        dfd = os.open(folder.name, dflags, dir_fd=pfd)
        try:
            ds = os.fstat(dfd)
            require(ds.st_uid == os.geteuid() and not (ds.st_mode & 0o077), "OUTPUT_PARENT_NOT_PRIVATE")
            out = os.open("Announcements.xml", os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=dfd)
            with os.fdopen(out, "wb") as stream:
                stream.write(transformed)
        finally:
            os.close(dfd)
    finally:
        os.close(pfd)


def cli(args=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", required=True, type=Path, help="pinned 1.0.3 CN provider Announcements.xml")
    ap.add_argument("--stage", type=Path, help="new review-only subdirectory below an owner-only POSIX scratch dir")
    a = ap.parse_args(args)
    try:
        original = read_source(a.source)
        new, count = normalize(original, CHINESE_SOURCE_SHA, EXPECTED_IDS)
        if a.stage:
            stage(a.stage, new)
        print(json.dumps({"status": "STATIC_LOCALE_LOOKUP_PASS", "profile_sha256": PROFILE,
                          "provider": CHINESE_PROVIDER_ID, "original_sha256": digest(original),
                          "corrected_sha256": digest(new), "only_locale_tokens": count,
                          "stable_announcement_ids": len(EXPECTED_IDS), "staged": bool(a.stage),
                          "live_game_writes": 0, "client_gui": "NOT_RUN"}))
        return 0
    except Blocked as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}))
    except (ValueError, OSError, ET.ParseError):
        print(json.dumps({"status": "BLOCKED", "reason": "INPUT_OR_DESTINATION_UNAVAILABLE"}))
    return 2


if __name__ == "__main__":
    sys.exit(cli())
