#!/usr/bin/env python3
"""QYZ pre-play bundle installer; only stages a selectable ModList and owned local packages."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

WINDOWS = os.name == "nt"
GAME_PROCS = {"barotrauma.exe", "barotrauma", "dedicatedserver.exe", "dedicatedserver"}
SHA = re.compile(r"[0-9a-f]{64}")
APP_FOLDER = Path("Daedalic Entertainment GmbH") / "Barotrauma"
UNSAFE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
RESERVED = re.compile(r"(?i)(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?")


def digest(raw): return hashlib.sha256(raw).hexdigest()


def json_bytes(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def safe_name(name):
    if not name or not name.strip(" .") or name.endswith((" ", ".")) or UNSAFE.search(name) or RESERVED.fullmatch(name):
        raise ValueError(f"unsafe filename {name!r}")
    return name


def deny_link(path):
    if path.is_symlink() or (path.exists() and hasattr(path, "is_junction") and path.is_junction()):
        raise ValueError(f"link/junction not accepted: {path}")


def safe_descendant(path, root):
    if not path.absolute().is_relative_to(root.absolute()):
        raise ValueError(f"outside target: {path}")
    for p in (path, *path.parents):
        deny_link(p)
        if p == root:
            return
    raise ValueError("noncanonical target path")


def files_at(root):
    deny_link(root)
    if not root.is_dir():
        raise ValueError(f"expected directory: {root}")
    records = {}
    folded = set()
    for path in sorted(root.rglob("*")):
        deny_link(path)
        rel = path.relative_to(root)
        for p in rel.parts:
            safe_name(p)
        k = rel.as_posix()
        if k.casefold() in folded:
            raise ValueError(f"case-colliding package entry: {k}")
        folded.add(k.casefold())
        if path.is_file():
            records[k] = digest(path.read_bytes())
        elif not path.is_dir():
            raise ValueError(f"special package entry: {k}")
    return records


def tree_digest(records):
    return digest(json_bytes(records))


def game_running():
    if not WINDOWS:
        raise ValueError("installation only supported on Windows")
    system_dir = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32"
    p = subprocess.run([str(system_dir/"tasklist.exe"), "/fo", "csv", "/nh"],
                       capture_output=True, check=True, timeout=10,
                       creationflags=subprocess.CREATE_NO_WINDOW)
    # Windows executable names searched here are ASCII. Fail closed if enumeration is unexpected.
    names = [m.group(1).lower().decode("ascii", "replace") for m in re.finditer(br'^"([^"\r\n]+)","[0-9]+"', p.stdout, re.M)]
    if not names:
        raise ValueError("unable to verify that Barotrauma is closed")
    return bool(GAME_PROCS.intersection(names))


def demand_closed(check):
    if check():
        raise ValueError("Barotrauma/Dedicated Server is running. Nothing is applied while it is running.")


def read_bundle(root):
    index = json.loads((root/"BUNDLE.json").read_text(encoding="utf-8"))
    if index.get("schema") != 1 or index["classification"] not in {"DIAGNOSTIC_NOT_FOR_INSTALL", "PREPLAY_CHECKED"}:
        raise ValueError("unsupported bundle")
    filename = safe_name(index["profile_name"])
    if not re.fullmatch(r"QYZ_PREPLAY_[a-f0-9]{12}\.xml", filename):
        raise ValueError("invalid profile target")
    profile = root/"profile"/filename
    safe_descendant(profile,root)
    if digest(profile.read_bytes()) != index["profile_sha256"]:
        raise ValueError("profile bytes do not match manifest")
    if index["classification"] == "PREPLAY_CHECKED":
        a = root/"evidence"/"preplay_approval.json"
        safe_descendant(a,root)
        if not index["approval_sha256"] or digest(a.read_bytes()) != index["approval_sha256"]:
            raise ValueError("delivery approval has changed")
    for package in index["local_packages"]:
        folder = root/"local_packages"/safe_name(package["directory"])
        safe_descendant(folder,root)
        if files_at(folder) != package["files"]:
            raise ValueError(f"package bytes differ: {folder.name}")
        x = ET.parse(folder/"filelist.xml").getroot()
        if x.get("name") != package["name"] or x.get("steamworkshopid") not in {None, "", "0"}:
            raise ValueError("unexpected package name or Steam identity")
    return index


def data_default():
    candidates = [Path(os.environ[x])/APP_FOLDER for x in ("LOCALAPPDATA", "APPDATA")
                  if os.environ.get(x) and (Path(os.environ[x])/APP_FOLDER).is_dir()]
    if len(set(candidates)) != 1:
        raise ValueError("Barotrauma data folder missing or ambiguous. Supply --data-dir explicitly.")
    return candidates[0]


def steam_roots():
    if not WINDOWS:
        return []
    import winreg
    found=[]
    for hive,key in ((winreg.HKEY_CURRENT_USER,r"Software\Valve\Steam"),
                     (winreg.HKEY_LOCAL_MACHINE,r"SOFTWARE\WOW6432Node\Valve\Steam")):
        try:
            with winreg.OpenKey(hive,key) as h:
                for attr in ("SteamPath","InstallPath"):
                    try:
                        v,_=winreg.QueryValueEx(h,attr)
                        found.append(Path(v).absolute())
                        break
                    except OSError:
                        pass
        except OSError:
            pass
    libraries=set(found)
    for root in found:
        p=root/"steamapps"/"libraryfolders.vdf"
        if p.is_file():
            text=p.read_text(encoding="utf-8-sig")
            for v in re.findall(r'^\s*"path"\s+"([^"]+)"\s*$',text,re.M):
                libraries.add(Path(v.replace("\\\\","\\")).absolute())
    return [p/"steamapps" for p in sorted(libraries)]


def game_build_id(appmanifests, expected):
    got=set()
    for path in appmanifests:
        deny_link(path)
        if not path.is_file():
            continue
        raw=path.read_text(encoding="utf-8-sig")
        if not re.search(r'^\s*"appid"\s+"602960"\s*$',raw,re.M):
            raise ValueError("not Barotrauma Steam app manifest")
        value=re.findall(r'^\s*"buildid"\s+"([0-9]+)"\s*$',raw,re.M)
        if len(value)!=1:
            raise ValueError("Steam manifest build ID is ambiguous")
        got.add(value[0])
    if got!={expected}:
        raise ValueError("Steam client build does not match tested build, or cannot be verified")


def read_workshop(index, roots):
    dates = {}
    for item in index["workshop"]["items"]:
        wid = item["id"]
        expected = item.get("filelist_sha256")
        if not re.fullmatch(r"\d{1,20}", wid) or not expected or not SHA.fullmatch(expected):
            raise ValueError(f"missing version-bound Workshop evidence for {wid}")
        copies = []
        for base in roots:
            f = base/wid/"filelist.xml"
            safe_descendant(f,base)
            if f.is_file():
                file_sha = digest(f.read_bytes())
                if item["activation"]=="ACTIVE":
                    full_hash = item.get("tree_sha256")
                    if not full_hash or not SHA.fullmatch(full_hash) or tree_digest(files_at(f.parent))!=full_hash:
                        raise ValueError(f"installed active Workshop files differ from verified tree: {item['url']}")
                copies.append(file_sha)
        if not copies:
            raise ValueError(f"not downloaded: {item['url']}")
        if any(h != expected for h in copies):
            raise ValueError(f"installed filelist differs from verified version: {item['url']}")
        dates[wid] = expected
    return dates


def destination_plan(root, data, index):
    deny_link(data)
    if not data.is_dir() or not (data/"config_player.xml").is_file():
        raise ValueError("not an initialized Barotrauma data directory")
    safe_descendant(data/"config_player.xml",data)
    plan = []
    selected = {p["name"].casefold(): p["directory"] for p in index["local_packages"]}
    local = data/"LocalMods"
    safe_descendant(local,data)
    if local.exists():
        for d in local.iterdir():
            safe_descendant(d, data)
            meta = d/"filelist.xml"
            if not d.is_dir() or not meta.exists():
                continue
            safe_descendant(meta,data)
            try:
                name = (ET.parse(meta).getroot().get("name") or "").casefold()
            except ET.ParseError:
                if d.name.casefold() in {x.casefold() for x in selected.values()}:
                    raise ValueError(f"cannot read installed local package: {d.name}")
                continue
            if name in selected and selected[name] != d.name:
                raise ValueError(f"existing local package declares same name: {d.name}")
    for package in index["local_packages"]:
        directory = safe_name(package["directory"])
        src = root/"local_packages"/directory
        dst = local/directory
        safe_descendant(dst,data)
        if dst.exists():
            if files_at(dst) != package["files"]:
                raise ValueError(f"refusing to overwrite unknown or changed same-folder package: {directory}")
        else:
            plan.append(("dir",src,dst,package["files"]))
    profile_name = safe_name(index["profile_name"])
    dst = data/"ModLists"/profile_name
    safe_descendant(dst,data)
    if dst.exists() and (not dst.is_file() or digest(dst.read_bytes()) != index["profile_sha256"]):
        raise ValueError(f"refusing to overwrite changed same-name profile: {profile_name}")
    if not dst.exists():
        plan.append(("file",root/"profile"/profile_name,dst,index["profile_sha256"]))
    return plan


@contextlib.contextmanager
def lock(data):
    path = data/".qyz_preplay_install.lock"
    with path.open("xb") as f:
        f.write(b"QYZ install/rollback running; remove stale lock only after recovery.\n")
    try:
        yield
    finally:
        path.unlink()


def write_receipt(path, before):
    tmp = path.with_name("journal.pending")
    with tmp.open("wb") as f:
        f.write(json_bytes(before))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp,path)


def preflight(root, data, roots, appmanifests, *, check=game_running):
    """Read-only preview. DIAGNOSTIC_OK never means installer/write readiness."""
    index = read_bundle(root)
    if index["classification"] == "PREPLAY_CHECKED":
        demand_closed(check)
        game_build_id(appmanifests, index["steam_client_build_id"])
        read_workshop(index, roots)
    plan = destination_plan(root,data,index)
    return {"status": ("PRECHECK_PASS" if index["classification"] == "PREPLAY_CHECKED"
                       else "DIAGNOSTIC_OK_NOT_INSTALLABLE"),
            "profile_sha256": index["profile_sha256"],
            "additions": [dst.relative_to(data).as_posix() for _,_,dst,_ in plan],
            "game_settings_written": False}


def apply(root, data, roots, appmanifests, *, check=game_running):
    index = read_bundle(root)
    if index["classification"] != "PREPLAY_CHECKED":
        raise ValueError("diagnostic bundle: installation refused; use the plan/subscription list")
    demand_closed(check)
    game_build_id(appmanifests, index["steam_client_build_id"])
    read_workshop(index, roots)
    plan = destination_plan(root,data,index)
    if not plan:
        return "NO_CHANGE", None
    with lock(data):
        demand_closed(check)
        plan = destination_plan(root,data,index)
        if not plan:
            return "NO_CHANGE", None
        backup = data/"QYZ-Preplay-Backups"
        safe_descendant(backup,data)
        backup.mkdir(exist_ok=True)
        receipt_dir = Path(tempfile.mkdtemp(prefix="receipt-",dir=backup))
        receipt = receipt_dir/"rollback.json"
        before = {"schema":1, "profile_sha256":index["profile_sha256"],
                  "config_sha256_before":digest((data/"config_player.xml").read_bytes()), "created":[]}
        # Existing entries are accepted only if byte-identical and are never overwritten.
        # The journal records absent -> created; do not back up, overwrite or remove any existing entry.
        write_receipt(receipt,before)
        try:
            for kind, src, dst, identity in plan:
                demand_closed(check)
                safe_descendant(dst,data)
                dst.parent.mkdir(exist_ok=True)
                staged = receipt_dir/"payload-stage"
                if kind == "dir":
                    shutil.copytree(src,staged)
                    if files_at(staged) != identity:
                        raise ValueError("staged directory digest mismatch")
                    demand_closed(check)
                    if dst.exists() or dst.is_symlink():
                        raise ValueError("concurrent same-folder destination")
                    os.rename(staged,dst)  # Windows rename never replaces an existing destination.
                else:
                    shutil.copyfile(src,staged)
                    if digest(staged.read_bytes()) != identity:
                        raise ValueError("staged file digest mismatch")
                    demand_closed(check)
                    os.link(staged,dst)  # Atomic, never overwrite a file.
                    staged.unlink()
                before["created"].append({"kind":kind,"path":dst.relative_to(data).as_posix(),"identity":identity})
                write_receipt(receipt,before)
        except Exception as exc:
            raise RuntimeError(f"installation stopped; see rollback receipt {receipt}: {exc}") from exc
    return "INSTALLED", receipt


def rollback(root, data, receipt, *, check=game_running):
    demand_closed(check)
    receipt = receipt.absolute()
    safe_descendant(receipt,data)
    if not receipt.is_relative_to(data/"QYZ-Preplay-Backups") or receipt.name != "rollback.json":
        raise ValueError("not a QYZ rollback receipt")
    before = json.loads(receipt.read_text(encoding="utf-8"))
    index = read_bundle(root)
    if before["schema"] != 1 or before["profile_sha256"] != index["profile_sha256"]:
        raise ValueError("receipt does not belong to this bundle")
    owned = {f"LocalMods/{p['directory']}":("dir",p["files"]) for p in index["local_packages"]}
    owned[f"ModLists/{index['profile_name']}"] = ("file",index["profile_sha256"])
    with lock(data):
        for entry in reversed(before["created"]):
            value = (entry["kind"],entry["identity"])
            if owned.get(entry["path"]) != value:
                raise ValueError("unsafe rollback receipt")
            p = data/entry["path"]
            safe_descendant(p,data)
            if not p.exists():
                continue
            if value[0] == "dir":
                if files_at(p) != value[1]:
                    raise ValueError(f"modified since installation; preserving {p}")
                demand_closed(check)
                shutil.rmtree(p)
            else:
                if not p.is_file() or digest(p.read_bytes()) != value[1]:
                    raise ValueError(f"modified since installation; preserving {p}")
                demand_closed(check)
                p.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["plan", "install", "rollback"], nargs="?", default="plan")
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--check", action="store_true", help="read-only installer preflight; never copies or applies")
    parser.add_argument("--workshop-dir", action="append", type=Path, default=[],
                        help="Steam library steamapps/workshop/content/602960 (repeat per library)")
    parser.add_argument("--steam-appmanifest", action="append", type=Path, default=[])
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    root = Path(__file__).absolute().parent
    try:
        index = read_bundle(root)
        if args.check and args.action == "rollback":
            raise ValueError("--check is not a rollback")
        if args.action == "plan" and not args.check:
            print((root/"README_CN.md").read_text(encoding="utf-8"))
            return 0
        if not WINDOWS:
            raise ValueError("requires Windows")
        data = (args.data_dir or data_default()).absolute()
        if args.action == "install" or args.check:
            steam = steam_roots()
            roots = [p.absolute() for p in args.workshop_dir]
            roots += [s/"workshop"/"content"/"602960" for s in steam if (s/"workshop"/"content"/"602960").is_dir()]
            manifests = [p.absolute() for p in args.steam_appmanifest]
            manifests += [p/"appmanifest_602960.acf" for p in steam]
            for r in [p.absolute() for p in args.workshop_dir]:
                if r.name=="602960" and r.parent.name=="content" and r.parent.parent.name=="workshop":
                    manifests.append(r.parents[2]/"appmanifest_602960.acf")
            installed = data/"WorkshopMods"/"Installed"
            if installed.is_dir():
                roots.append(installed)
            roots = list(dict.fromkeys(roots))
            if args.check:
                print(json.dumps(preflight(root,data,roots,manifests),ensure_ascii=True,sort_keys=True))
                return 0
            status, receipt = apply(root,data,roots,manifests)
            print(status, str(receipt) if receipt else "")
        else:
            if not args.receipt:
                raise ValueError("rollback requires --receipt")
            rollback(root,data,args.receipt)
            print("ROLLBACK OK")
        return 0
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError, ET.ParseError) as exc:
        print(f"QYZ: {exc}",file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
