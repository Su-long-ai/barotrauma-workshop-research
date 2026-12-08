#!/usr/bin/env python3
"""Build and discard a checked EA experiment from a separately fetched Workshop item."""
from contextlib import contextmanager
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from ea_merchant_compat import (
    ARMS, EA, EXPERIMENT_PATCHED_NPC_SHA, GAME_VERSION, GUN, LOCK, NEW, NPC, OLD,
    PATCHED_ENGINE_HASH, STOCK_ENGINE_HASH, attr, check_loadout, check_manifest,
    digest, occurrences, one, prepare_overlay, require, safe_locate, tag,
)

BASE = "3564bb2ae4c0a9dfbac03113b9b2064ee3acf9b1"
RICH = "QYZ_ONE_CLICK_PREPLAY_V1.xml"
COMPACT = "QYZ_ONE_CLICK_PREPLAY_COMPACT_V1.xml"
PROFILE_LOCKS = {
    RICH: ("b1b97d830a0829c4483247b933efe2c99bceab6f7db348ccb7ccaee5bc033f87", 31, 23, 11),
    COMPACT: ("b7cc870de8bc12722712acd7e4187376f74ea77a9d2a51178b07ccadb4d937a0", 19, 13, 7),
}
EXPECTED_FILELIST = "1d08a223bec4696443a32826d7a13e3d15f71c1fa6028de21d397acd9a2581bf"
# Bootstrap observation is restricted to CI; a publishable experiment requires this lock.
SOURCE_TREE = None
NEGATIVE = "qyz_ci_ea_stock"
POSITIVE = "qyz_ci_ea_patched"


def profile_lock(name, raw):
    require(name in PROFILE_LOCKS, "EA experiment accepts only the pinned rich or compact profile")
    sha, size, num, slot = PROFILE_LOCKS[name]
    require(digest(raw) == sha, "EA profile drift: exact locked XML hash required")
    xml = ET.fromstring(raw)
    require(tag(xml) == "mods" and len(xml) == size and
            sum(tag(e) == "workshop" for e in xml) == num and
            tag(xml[slot]) == "workshop" and attr(xml[slot], "id") == EA and
            sum(attr(e,"id") == EA for e in xml) == 1, "EA profile source/order does not match the lock")
    return {"name":name, "source_git_sha":BASE, "sha256":sha, "entries":size,
            "workshop_count":num, "ea_profile_index":slot, "game_version":GAME_VERSION}


def check_tree_path(path, directory):
    st = path.lstat()
    require(not getattr(st, "st_file_attributes", 0) & 0x400 and not stat.S_ISLNK(st.st_mode)
            and (stat.S_ISDIR(st.st_mode) if directory else stat.S_ISREG(st.st_mode)),
            "non-regular file, symlink, or NTFS reparse point in EA material")


def workshop_source(source):
    source = Path(os.path.abspath(source))
    require(source.parts[-5:] == ("steamapps","workshop","content","602960",EA),
            "expected a Steam/SteamCMD download rooted at steamapps/workshop/content/602960/2764968387")
    for ancestor in [source, *source.parents]:
        check_tree_path(ancestor, True)
    return source


def file_sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()


def inventory(root):
    """Return exact path-kind/hash records, rejecting links and case collisions."""
    root=Path(root)
    check_tree_path(root, True)
    seen=set()
    rows={}
    def visit(folder):
        for p in sorted(folder.iterdir()):
            rel=p.relative_to(root).as_posix()
            folded=rel.casefold()
            require(folded not in seen, "ambiguous case-insensitive source path")
            seen.add(folded)
            if p.is_dir():
                check_tree_path(p,True)
                rows[rel] = "D"
                visit(p)
            else:
                check_tree_path(p,False)
                rows[rel] = "F:"+file_sha(p)
    visit(root)
    return rows


def tree_sha(rows):
    return digest(json.dumps(sorted(rows.items()),ensure_ascii=False,separators=(",",":")).encode())


def expected_manifest(before):
    old=f'expectedhash="{STOCK_ENGINE_HASH}"'.encode()
    new=f'expectedhash="{PATCHED_ENGINE_HASH}"'.encode()
    require(digest(before)==LOCK["filelist.xml"] and before.count(old)==1,"EA stock manifest drift")
    after=before.replace(old,new,1)
    check_manifest(after)
    require(digest(after)==EXPECTED_FILELIST,"patched manifest drift")
    return after


@contextmanager
def isolated_ea_copy(source, name, raw, *, harvest_unlocked=False):
    """Yield only an exclusive temp EA copy; remove it at context exit (including exceptions)."""
    lock=profile_lock(name,raw)
    source=workshop_source(source)
    npc_file, after, receipt=prepare_overlay(source)
    require(digest(after)==EXPERIMENT_PATCHED_NPC_SHA, "EA patched XML does not match native-verified bytes")
    stock = inventory(source)
    before_hash=tree_sha(stock)
    if SOURCE_TREE is None:
        require(harvest_unlocked and os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("RUNNER_OS")=="Windows",
                "full source tree hash has not been accepted yet; no default staging")
    else:
        require(before_hash==SOURCE_TREE, "EA full input tree drift; no output produced")
    with TemporaryDirectory(prefix="qyz-ea-merchant-") as temp:
        staged=Path(temp)/EA
        require(not staged.is_relative_to(source),"temporary destination overlaps checked Steam source")
        shutil.copytree(source,staged,symlinks=True)
        require(inventory(staged)==stock, "EA source changed during isolated copy")
        manifest=expected_manifest((staged/"filelist.xml").read_bytes())
        (staged/npc_file).write_bytes(after)
        (staged/"filelist.xml").write_bytes(manifest)
        want=dict(stock)
        want[npc_file.as_posix()]="F:"+EXPERIMENT_PATCHED_NPC_SHA
        want["filelist.xml"]="F:"+EXPECTED_FILELIST
        require(inventory(staged)==want and inventory(source)==stock,
                "EA copied tree not the exact two-file transform, or original source drifted")
        receipt.update({"profile":lock,"input_tree_accepted":SOURCE_TREE is not None,
                        "input_tree_sha256":before_hash,"patched_tree_sha256":tree_sha(want),
                        "input_file_count":sum(value.startswith("F:") for value in stock.values()),
                        "input_directory_count":sum(value=="D" for value in stock.values()),
                        "tree_algorithm":"sha256 UTF-8 JSON of path-sorted [POSIX case-preserving path,D or F:<SHA256>]",
                        "filelist_sha256":EXPECTED_FILELIST,"engine_expectedhash":PATCHED_ENGINE_HASH,
                        "enabled_workshop_id_once":EA,"scope":"ISOLATED_EXPERIMENT_DO_NOT_PACKAGE_OR_PUBLISH"})
        yield staged,receipt
        require(inventory(source)==stock,"EA Workshop source changed during staging; investigate")


def controls_xml(stock, patched):
    """Build two disposable NPC sets using the actual affected loadout, not a lawless invented prefab."""
    root=ET.Element("npcsets")
    selected_pairs=[]
    for raw, target, fixture in ((stock,OLD,NEGATIVE),(patched,NEW,POSITIVE)):
        doc,_=check_loadout(raw,target)
        s=one([e for e in doc.iter() if tag(e)=="npcset" and attr(e,"identifier")=="outpostnpcs1"],"original set")
        merchant=one([e for e in s if tag(e)=="npc" and attr(e,"identifier")=="merchantmedical"],"original merchant")
        only=one([e for e in merchant if tag(e)=="itemset" and occurrences(e,GUN)],"original third loadout")
        for e in list(merchant):
            if tag(e)=="itemset" and e is not only:
                merchant.remove(e)
        ET.SubElement(root,"npcset",{"identifier":fixture}).append(merchant)
        selected_pairs.append(merchant)
    patched_ref=one(occurrences(selected_pairs[1],NEW),"patched fixture cartridge")
    patched_ref.set("identifier",OLD)
    require(ET.tostring(selected_pairs[0])==ET.tostring(selected_pairs[1]),"controls differ beyond the exact cartridge ID")
    patched_ref.set("identifier",NEW)
    return ET.tostring(root,encoding="utf-8",xml_declaration=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--package", type=Path, required=True, help="the original EA directory independently acquired from Steam")
    p.add_argument("--profile", type=Path, required=True, help="exact rich or compact XML from the pinned source")
    a=p.parse_args()
    try:
        with isolated_ea_copy(a.package,a.profile.name,a.profile.read_bytes()) as (_,result):
            pass
    except (OSError,ValueError,ET.ParseError) as exc:
        p.exit(2,f"EA experiment refused: {exc}\n")
    result["isolated_copy_removed"]=True
    print(json.dumps(result,sort_keys=True,indent=2))


if __name__ == "__main__":
    main()
