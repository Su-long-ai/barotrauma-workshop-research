#!/usr/bin/env python3
"""EA 1.46: repair one dangling merchant item reference in a disposable content copy.

No fetch, game execution, alias prefab, package redistribution, or file write by default.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from xml.etree import ElementTree as ET

GAME_VERSION = "1.15.34.1"
EA = "2764968387"
VERSION = "1.46"
NPC = "NPCs/outpostnpcs.xml"
ARMS = "Weapons/Enhanced_Armaments.xml"
OLD = "scp_357mag"
NEW = "scp_357round"
GUN = "scp_python"
LOCK = {
    "filelist.xml": "b293110d5bd9369a305103e82c33728ce994613ae009e695cfb30a7b2d3cd5a2",
    NPC: "f9859597e2f611bcd281802622d452422a8e4a81d679d1efb6b531347d9d8d1e",
    ARMS: "e48d67eb2ee515abf0d50078d53b6980c82f830491c1594ccf9ac3d4a09b6639",
}
ENTRY_OLD = f'<Item identifier="{OLD}" amount="6" />'.encode()
ENTRY_NEW = f'<Item identifier="{NEW}" amount="6" />'.encode()
STOCK_ENGINE_HASH = "8A1A3023EC42B94755CE680CE1B3B9CF"
PATCHED_ENGINE_HASH = "AA3AB448A8717AAA7EA9E5385F10A04B"
EXPERIMENT_PATCHED_NPC_SHA = "774f8224b9c2a4ca6702d8928d479c25e9616d5333e00df2db6d62e720e60e8b"
EXPLAIN = "A single existing merchant load-out points at an absent prefab; use the base cartridge already registered and preferred by this exact EA package."


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def require(ok, why):
    if not ok:
        raise ValueError(why)


def safe_locate(base, expected):
    """Return a unique actual-case path, rejecting link traversal and path ambiguity."""
    here = base
    for segment in expected.split("/"):
        found = [p for p in here.iterdir() if p.name.casefold() == segment.casefold()]
        require(len(found) == 1 and not found[0].is_symlink(), f"missing/unsafe/ambiguous source path: {expected}")
        here = found[0]
    require(here.is_file(), f"expected a plain file: {expected}")
    require(here.resolve().is_relative_to(base.resolve()), f"escaped base: {expected}")
    return here


def tag(x):
    return x.tag.rsplit("}", 1)[-1].casefold()


def attr(x, name):
    return next((v for k, v in x.attrib.items() if k.casefold() == name), "")


def one(items, label):
    require(len(items) == 1, f"{label}: expected exactly one, found {len(items)}")
    return items[0]


def check_manifest(raw):
    r = ET.fromstring(raw)
    require(tag(r) == "contentpackage" and attr(r, "steamworkshopid") == EA
            and attr(r, "modversion") == VERSION and attr(r, "gameversion") == GAME_VERSION,
            "not the intended EA package/game revision")
    for expected, node_type in ((NPC, "npcsets"), (ARMS, "item")):
        one([n for n in r if tag(n) == node_type and attr(n,"file").replace("\\", "/").casefold()
             == ("%ModDir%/" + expected).casefold()], "unconditional filelist registration: " + expected)


def occurrences(doc, name):
    return [x for x in doc.iter() if tag(x) == "item" and attr(x, "identifier") == name]


def check_loadout(raw, required_identifier):
    doc = ET.fromstring(raw)
    npc_set = one([x for x in doc.iter() if tag(x) == "npcset" and attr(x, "identifier") == "outpostnpcs1"], "outpostnpcs1")
    med = one([x for x in npc_set if tag(x) == "npc" and attr(x, "identifier") == "merchantmedical"], "merchantmedical")
    sets = [x for x in med if tag(x) == "itemset"]
    require([attr(x,'commonness') for x in sets] == ["1", "0.3", "0.3"], "merchant loadout set weights drifted")
    target_set = one([x for x in sets if occurrences(x, GUN)], "merchantmedical set containing scp_python")
    gun = one([x for x in target_set if tag(x) == "item" and attr(x, "identifier") == GUN], "merchantmedical direct weapon")
    require(len(gun) == 1 and tag(gun[0]) == "item" and gun[0].attrib == {"identifier":required_identifier,"amount":"6"},
            "merchantmedical expected single six-unit ammo entry")
    if required_identifier == OLD:
        require(len(occurrences(doc,OLD)) == 1, "another stale reference is not covered")
    else:
        require(not occurrences(doc,OLD), "stale reference survived")
    return doc, gun[0]


def csv_tokens(x):
    return {s.strip().casefold() for s in x.split(",") if s.strip()}


def check_supply(raw):
    doc=ET.fromstring(raw)
    require(tag(doc) == "items", "supply content is not an Items register")
    require(not occurrences(doc,OLD), "old prefab now exists; do not keep this patch blindly")
    gun = one([n for n in doc if tag(n) == "item" and attr(n,"identifier") == GUN], "unconditional EA gun prefab")
    ammo = one([n for n in doc if tag(n) == "item" and attr(n,"identifier") == NEW], "unconditional EA cartridge prefab")
    common=csv_tokens(attr(ammo,"tags"))
    require("357ammo" in common,"EA cartridge tag missing")
    require(any(tag(x) == "containable" and common.intersection(csv_tokens(attr(x,"items"))) for x in gun.iter()),
            "replacement no longer fits firearm's container")
    require(any(tag(x) in {"requireditems","requireditem"} and attr(x,"type").casefold()=="contained"
                and common.intersection(csv_tokens(attr(x,"items"))) for x in gun.iter()),
            "replacement no longer satisfies firearm's contained-item gate")
    required=[x for x in ammo if tag(x)=="preferredcontainer" and attr(x,"primary")==GUN
              and attr(x,"minamount")==attr(x,"maxamount")=="6"]
    one(required,"EA's own six-unit preference")


def prepare_overlay(root, *, locks=LOCK):
    """Return (relative path, modified bytes, exact receipt); no writes."""
    base = Path(root)
    require(base.is_dir() and not base.is_symlink(), "EA input directory missing or symlinked")
    source={}
    for p in ("filelist.xml", NPC, ARMS):
        src = safe_locate(base,p)
        raw=src.read_bytes()
        require(digest(raw)==locks[p], f"EA input content drift at {p}; obtain release review and fresh evidence")
        source[p]=src,raw
    check_manifest(source["filelist.xml"][1])
    check_supply(source[ARMS][1])
    before=source[NPC][1]
    check_loadout(before,OLD)
    require(before.count(ENTRY_OLD) == 1, "markup drift at guarded merchant reference")
    after=before.replace(ENTRY_OLD,ENTRY_NEW,1)
    tail, replacement = check_loadout(after,NEW)
    before_tree, old = check_loadout(before,OLD)
    replacement.set("identifier", OLD)
    require(ET.tostring(tail)==ET.tostring(before_tree), "XML diff exceeded the one identifier")
    offset=before.index(ENTRY_OLD)
    require(after[:offset] + ENTRY_OLD + after[offset+len(ENTRY_NEW):]==before,
            "byte diff exceeded the scoped substitution")
    path=source[NPC][0].relative_to(base)
    return path, after, {"status":"SCOPED_STATIC_PASS_RUNTIME_NOT_RUN", "game_version":GAME_VERSION,"workshop_id":EA,
        "ea_modversion":VERSION, "npc_set":"outpostnpcs1", "npc":"merchantmedical", "itemset_commonness":"0.3",
        "parent_prefab":GUN,"replaced":OLD,"replacement":NEW,"amount":6,"source_hashes":locks,
        "changed_path":path.as_posix(),"patched_npc_xml_sha256":digest(after),"purpose":EXPLAIN}


def patch_runner_copy(server_root, ea_copy=None):
    """CI integration helper. Changes a single file in a known disposable runner depot."""
    require(os.environ.get("GITHUB_ACTIONS") == "true" and bool(os.environ.get("RUNNER_TEMP")),
            "writes permitted only for GitHub Actions' disposable server depot")
    boundary=Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    server=Path(server_root).resolve(strict=True)
    require(server != boundary and server.is_relative_to(boundary),"server is not beneath RUNNER_TEMP")
    local=server/"LocalMods"
    ea_path=Path(ea_copy) if ea_copy is not None else local/EA
    require(local.is_dir() and not local.is_symlink() and ea_path.is_dir() and not ea_path.is_symlink()
            and local.resolve().parent == server
            and ea_path.resolve().parent == local.resolve()
            and ea_path.resolve().name.casefold() == ea_path.name.casefold()
            and (ea_path.name == EA or re.fullmatch(r"preplay_[0-9]{3}",ea_path.name)),
            "unsafe staging root or unrelated package")
    rel, patched, receipt = prepare_overlay(ea_path)
    actual = safe_locate(ea_path,rel.as_posix())
    fd,temp_name=tempfile.mkstemp(prefix=".qyz-npc-",dir=actual.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(patched)
        require(digest(actual.read_bytes()) == LOCK[NPC],"staging input concurrently changed")
        os.replace(temp_name,actual)
    finally:
        tmp=Path(temp_name)
        if tmp.exists():tmp.unlink()
    return receipt


def normalize_runner_manifest(server_root, ea_copy, prior):
    """Bind the isolated copy to the engine-observed digest, never disable verification."""
    require(os.environ.get("GITHUB_ACTIONS")=="true" and bool(os.environ.get("RUNNER_TEMP")),
            "EA metadata change requires the disposable GitHub runner")
    server=Path(server_root).resolve(strict=True)
    ea_path=Path(ea_copy)
    temp=Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    require(server!=temp and server.is_relative_to(temp) and not ea_path.is_symlink()
            and ea_path.resolve().parent == server/"LocalMods" and not (server/"LocalMods").is_symlink()
            and (ea_path.name==EA or re.fullmatch(r"preplay_[0-9]{3}",ea_path.name)),
            "EA metadata target is not a verified disposable copy")
    require(prior["patched_npc_xml_sha256"]==EXPERIMENT_PATCHED_NPC_SHA
            and digest(safe_locate(ea_path,NPC).read_bytes())==EXPERIMENT_PATCHED_NPC_SHA
            and digest(safe_locate(ea_path,ARMS).read_bytes())==LOCK[ARMS],
            "EA bytes no longer match the previous native engine measurement")
    path=safe_locate(ea_path,"filelist.xml"); raw=path.read_bytes()
    require(digest(raw)==LOCK["filelist.xml"],"EA stock filelist content drift")
    old=f'expectedhash="{STOCK_ENGINE_HASH}"'.encode()
    new=f'expectedhash="{PATCHED_ENGINE_HASH}"'.encode()
    require(raw.count(old)==1,"EA filelist old digest not unique")
    patched=raw.replace(old,new,1)
    check_manifest(patched)
    fd,tmp=tempfile.mkstemp(prefix=".qyz-metadata-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(patched)
        require(digest(path.read_bytes())==LOCK["filelist.xml"],"EA manifest concurrently changed")
        os.replace(tmp,path)
    finally:
        extra=Path(tmp)
        if extra.exists():
            extra.unlink()
    return {"stock_engine_expectedhash":STOCK_ENGINE_HASH,
            "engine_expectedhash_for_observed_patched_content":PATCHED_ENGINE_HASH,
            "this_fixture_filelist_sha256":digest(patched),
            "source_runs":[48060348474,48061099309],"runtime_test_required":True}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--package",type=Path,help="read-only audit of the three EA package files")
    g.add_argument("--runner-server",type=Path,help="patch ONLY the finished disposable LocalMods copy under GitHub RUNNER_TEMP")
    p.add_argument("--ea-copy",type=Path,help="explicit runner LocalMods/preplay_NNN copy; requires --runner-server")
    a=p.parse_args()
    if a.ea_copy and not a.runner_server:
        p.error("--ea-copy requires --runner-server")
    try:
        r=patch_runner_copy(a.runner_server,a.ea_copy) if a.runner_server else prepare_overlay(a.package)[2]
    except (ValueError,OSError,ET.ParseError) as e:
        p.exit(2,f"EA scoped guard did not pass: {e}\n")
    print(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
