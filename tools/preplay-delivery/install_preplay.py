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
import stat
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

WINDOWS = os.name == "nt"
GAME_PROCS = {"barotrauma.exe", "barotrauma", "dedicatedserver.exe", "dedicatedserver"}
SHA = re.compile(r"[0-9a-f]{64}")
APP_FOLDER = Path("Daedalic Entertainment GmbH") / "Barotrauma"
MAX_DISCOVERY_FILELIST = 1024 * 1024
LUACS_ITEM = "2559634234"
LUACS_SETTINGS = "Config/SettingsShared.xml"
LUACS_BACKUP = "Config/SettingsShared.before_LOCAL_FINAL_GATE_20261208.xml"
UNSAFE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
RESERVED = re.compile(r"(?i)(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?")


def digest(raw): return hashlib.sha256(raw).hexdigest()


def json_bytes(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def safe_name(name):
    if not name or not name.strip(" .") or name.endswith((" ", ".")) or UNSAFE.search(name) or RESERVED.fullmatch(name):
        raise ValueError(f"unsafe filename {name!r}")
    return name


def is_reparse_stat(info):
    # Junctions are not symlinks on Windows, and pathlib.is_junction arrived in 3.12.
    # lstat avoids following the target and returns the Win32 attributes on 3.11 too.
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0)
                     & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def is_reparse(path):
    try:
        return is_reparse_stat(os.lstat(path))
    except FileNotFoundError:
        return False


def deny_link(path):
    if is_reparse(path):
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
            with path.open("rb") as handle:
                records[k] = hashlib.file_digest(handle,"sha256").hexdigest()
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


def explicit_xml_crlf(raw_files):
    """Return a second exact Windows checkout variant only for pure, literal XML."""
    if not raw_files or any(Path(k).suffix.lower()!=".xml" for k in raw_files):
        return {}
    result={}
    for name,raw in raw_files.items():
        if b"\x00" in raw or b"<!DOCTYPE" in raw.upper():
            return {}
        try:
            ET.fromstring(raw)
        except ET.ParseError:
            return {}
        win=raw.replace(b"\r\n",b"\n").replace(b"\n",b"\r\n")
        if raw.replace(b"\r\n",b"\n").count(b"\r"):
            return {}
        if ET.canonicalize(raw.decode("utf-8-sig"))!=ET.canonicalize(win.decode("utf-8-sig")):
            return {}
        result[name]=digest(win)
    return result


def read_cache_policy(raw, approval, index):
    """Optional exact asset exception. Only a hash-pinned same-input passing receipt may authorize."""
    if raw is None:
        return None
    if (set(raw) != {"schema","workshop_id","settings_path","settings_raw_sha256","settings_cache_sha256",
                    "backup_path","backup_sha256","runtime"}
            or raw["schema"] != 1 or raw["workshop_id"] != LUACS_ITEM
            or raw["settings_path"] != LUACS_SETTINGS or raw["backup_path"] != LUACS_BACKUP):
        raise ValueError("invalid or overbroad Workshop cache policy")
    if (not all(SHA.fullmatch(raw[k]) for k in ("settings_raw_sha256","settings_cache_sha256","backup_sha256"))
            or raw["settings_raw_sha256"]!=raw["backup_sha256"] or raw["settings_raw_sha256"]==raw["settings_cache_sha256"]):
        raise ValueError("cache policy lacks exact LuaCs settings/backup byte identities")
    r=raw["runtime"]
    if (r["status"]!="PASS" or r["source_commit"]!=index["source_commit"] or r["profile_sha256"]!=index["profile_sha256"]
            or set(r)!={"status","source_commit","profile_sha256","settings_sha256","evidence_url","evidence_sha256",
                           "evidence_checked_out_sha","source_payload_match"}
            or not re.fullmatch(r"[a-f0-9]{40}",r["evidence_checked_out_sha"]) or r["source_payload_match"] is not True
            or r["settings_sha256"]!=raw["settings_cache_sha256"] or not SHA.fullmatch(r["evidence_sha256"])
            or not re.fullmatch(r"https://github\.com/Su-long-ai/barotrauma-workshop-research/actions/runs/\d+(?:/artifacts/\d+)?",r["evidence_url"])):
        raise ValueError("LuaCs cache exception not backed by exact-profile runtime PASS")
    if (approval["source_commit"]!=index["source_commit"] or approval["profile_sha256"]!=index["profile_sha256"]
            or not any(x["id"]==LUACS_ITEM and x["activation"]=="ACTIVE" for x in index["workshop"]["items"])):
        raise ValueError("cache policy is outside the approved profile")
    return raw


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
        raw=a.read_bytes()
        if not index["approval_sha256"] or digest(raw) != index["approval_sha256"]:
            raise ValueError("delivery approval has changed")
        approval=json.loads(raw)
        policy=approval.get("workshop_cache_policy")
        if policy!=index.get("workshop_cache_policy"):
            raise ValueError("cache exception differs between approval and bundle")
        index["_cache_policy"]=read_cache_policy(policy,approval,index)
    for package in index["local_packages"]:
        folder = root/"local_packages"/safe_name(package["directory"])
        safe_descendant(folder,root)
        if files_at(folder) != package["files"]:
            raise ValueError(f"package bytes differ: {folder.name}")
        if package.get("accepted_existing_xml_crlf"):
            seen=explicit_xml_crlf({k:(folder/k).read_bytes() for k in package["files"]})
            if seen != package["accepted_existing_xml_crlf"]:
                raise ValueError("manifest claims an invalid XML-only CRLF variant")
        x = ET.parse(folder/"filelist.xml").getroot()
        if x.get("name") != package["name"] or x.get("steamworkshopid") not in {None, "", "0"}:
            raise ValueError("unexpected package name or Steam identity")
    return index


def data_default(steamapps):
    """The Windows Steam install contains config_player.xml, LocalMods and ModLists;
    AppData commonly contains only WorkshopMods. Never guess the latter as the install.
    """
    official=[]
    for steam in steamapps:
        acf=steam/"appmanifest_602960.acf"
        if not acf.is_file():
            continue
        deny_link(acf)
        raw=acf.read_text(encoding="utf-8-sig")
        value=re.findall(r'^\s*"installdir"\s+"([^"]+)"\s*$',raw,re.M)
        if len(value)!=1:
            raise ValueError("Steam manifest installation directory is ambiguous")
        candidate=steam/"common"/safe_name(value[0])
        if (candidate/"Barotrauma.exe").is_file() and (candidate/"config_player.xml").is_file():
            official.append(candidate)
    matches=list(dict.fromkeys(official))
    if not matches:
        # Compatibility only when there actually is an initialized config there.
        matches=list(dict.fromkeys(Path(os.environ[x])/APP_FOLDER for x in ("LOCALAPPDATA","APPDATA")
            if os.environ.get(x) and (Path(os.environ[x])/APP_FOLDER/"config_player.xml").is_file()))
    if len(matches)!=1:
        raise ValueError("Barotrauma config directory missing or ambiguous. Supply --data-dir explicitly.")
    return matches[0]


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


def filelist_structure(path):
    deny_link(path)
    with path.open("rb") as handle:
        raw=handle.read(MAX_DISCOVERY_FILELIST+1)
    if len(raw)>MAX_DISCOVERY_FILELIST or b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
        raise ValueError("unsafe Workshop filelist for scoped equivalence")
    if b"\x00" in raw:
        raise ValueError("only UTF-8 Workshop filelists are supported for equivalence")
    return ET.fromstring(raw.decode("utf-8-sig"))


def atom(text):
    return text if text and text.strip() else ""


def child_signature(e):
    return (e.tag,tuple(sorted(e.attrib.items())),atom(e.text),atom(e.tail),tuple(child_signature(x) for x in e))


def equivalent_extracted_filelist(raw_path, cached_path, wid, updated):
    """Exact child tree and resource paths, only observed official InstallMod metadata."""
    src, dst=filelist_structure(raw_path), filelist_structure(cached_path)
    if src.tag!=dst.tag or src.tag.casefold()!="contentpackage" or atom(src.text)!=atom(dst.text):
        return False
    if [child_signature(x) for x in src]!=[child_signature(x) for x in dst]:
        return False
    src_attr,dst_attr=dict(src.attrib),dict(dst.attrib)
    known={"name","steamworkshopid","corepackage","modversion","gameversion","expectedhash","altnames","installtime"}
    if dst_attr.keys()-known or src_attr.keys()-(known|{"AccentColor","path"}):
        return False
    for k in ("name","modversion","gameversion","expectedhash"):
        if (src_attr.get(k) or "") != (dst_attr.get(k) or ""):
            return False
    if src_attr.get("steamworkshopid") not in {None,"",wid} or dst_attr.get("steamworkshopid")!=wid:
        return False
    before=src_attr.get("corepackage","false").casefold()
    after=dst_attr.get("corepackage","").casefold()
    if before not in {"true","false"} or before!=after:
        return False
    clock=dst_attr.get("installtime","")
    if not isinstance(updated,int) or clock != str(updated) or not re.fullmatch(r"[1-9][0-9]{8,11}",clock):
        return False
    if src_attr.get("altnames") != dst_attr.get("altnames"):
        if not dst_attr.get("altnames"):
            return False
        # Engine derives a single alias from the source legacy Mods/<basename> path or declared package name.
        legacy=(src_attr.get("path") or "").replace(chr(92),"/").split("/")
        expected=legacy[1] if len(legacy)>1 and legacy[0]=="Mods" else src_attr.get("name")
        if src_attr.get("altnames") or dst_attr["altnames"]!=expected or "," in expected or "，" in expected:
            return False
    return True


def verified_extracted_tree(raw, installed, wid, raw_map, policy, active, update):
    f=installed/"filelist.xml"
    check_tree=files_at(installed) if active else None
    old_hash=raw_map.get("filelist.xml") or digest((raw/"filelist.xml").read_bytes())
    current_hash=(check_tree or {}).get("filelist.xml") or digest(f.read_bytes())
    if old_hash!=current_hash and not equivalent_extracted_filelist(raw/"filelist.xml",f,wid,update):
        raise ValueError("unapproved extracted filelist/resource metadata")
    if not active:
        return "SUBSCRIBE_ONLY_FILELIST_CHECKED"
    earlier={k:v for k,v in raw_map.items() if k!="filelist.xml"}
    actual={k:v for k,v in check_tree.items() if k!="filelist.xml"}
    if actual==earlier:
        return "FILELIST_ONLY_VERIFIED" if old_hash!=current_hash else "RAW_EXACT_BYTES"
    if policy and wid==LUACS_ITEM:
        if earlier.get(LUACS_SETTINGS)!=policy["settings_raw_sha256"] or LUACS_BACKUP in earlier:
            raise ValueError("LuaCs raw settings differ from the policy's exact source")
        special={**earlier,LUACS_SETTINGS:policy["settings_cache_sha256"],LUACS_BACKUP:policy["backup_sha256"]}
        if actual==special:
            return "LUA_SETTINGS_EXACT_RUNTIME_BOUND"
    missing=sorted(earlier.keys()-actual.keys())
    extra=sorted(actual.keys()-earlier.keys())
    changed=sorted(k for k in earlier.keys()&actual.keys() if earlier[k]!=actual[k])
    # Output bounded package-relative path differences, never files or absolute user paths.
    raise ValueError(f"extracted assets not verified (changed={changed[:5]}, added={extra[:5]}, missing={missing[:5]})")


def read_workshop(index, roots, installed_roots=()):
    rows, errors = {}, []
    for item in index["workshop"]["items"]:
        wid=item["id"]
        if not re.fullmatch(r"\d{1,20}",wid) or not SHA.fullmatch(item.get("filelist_sha256","")):
            errors.append(f"{wid}: missing exact raw filelist approval")
            continue
        is_active=item["activation"]=="ACTIVE"
        references=[]
        outcomes=[]
        for base in roots:
            f=base/wid/"filelist.xml"
            safe_descendant(f,base)
            if not f.is_file():
                continue
            sha=digest(f.read_bytes())
            if sha!=item["filelist_sha256"]:
                errors.append(f"{wid}: downloaded raw filelist changed")
                continue
            m=files_at(f.parent) if is_active else {"filelist.xml":sha}
            if is_active and tree_digest(m)!=item.get("tree_sha256"):
                errors.append(f"{wid}: downloaded raw assets changed (verified tree mismatch)")
                continue
            references.append((f.parent,m))
        if not references:
            errors.append(f"{wid}: missing verified original download ({item['url']})")
            continue
        p,map0=references[0]
        for target_root in installed_roots:
            f=target_root/wid/"filelist.xml"
            safe_descendant(f,target_root)
            if not f.is_file():
                continue
            try:
                outcomes.append(verified_extracted_tree(p,f.parent,wid,map0,index.get("_cache_policy"),is_active,item.get("steam_updated_unix")))
            except (ValueError,OSError,ET.ParseError,TypeError) as exc:
                errors.append(f"{wid}: {exc}")
        rows[wid]={"raw_verified":True,"extracted_findings":outcomes,
                   "extracted_observed":bool(outcomes),"activation":item["activation"]}
    if errors:
        raise ValueError("; ".join(errors))
    return rows


def scoped_link_target(link, scanned_roots):
    """Read link metadata; never resolve arbitrary or chained targets."""
    try:
        raw=os.readlink(link)
    except OSError:
        return None,"UNREADABLE_REPARSE"
    if os.name=="nt":
        for prefix in ("\\\\?\\","\\??\\"):
            if raw.startswith(prefix):
                raw=raw[len(prefix):]
                break
        if raw.startswith(("\\\\","\\??\\")) or (re.match(r"^[A-Za-z]:",raw) and not re.match(r"^[A-Za-z]:[\\/]",raw)):
            return None,"NONLOCAL_REPARSE"
    target=Path(raw)
    if not target.is_absolute():
        target=link.parent/target
    target=Path(os.path.abspath(target))
    scope=next((p for p in scanned_roots if target!=p and target.is_relative_to(p)),None)
    if scope is None:
        return None,"OUTSIDE_KNOWN_GAME_ROLES"
    try:
        for node in reversed((target,*target.parents)):
            meta=node.lstat()
            if is_reparse_stat(meta):
                return None,"CHAINED_OR_UNSAFE_REPARSE"
            if not stat.S_ISDIR(meta.st_mode):
                return None,"CONFIRMED_NOT_PACKAGE_DIRECTORY"
    except FileNotFoundError:
        return None,"CONFIRMED_MISSING_TARGET"
    except OSError:
        return None,"IN_SCOPE_TARGET_UNREADABLE"
    try:
        m=target/"filelist.xml"
        info=m.lstat()
        if is_reparse_stat(info):
            return None,"CHAINED_OR_UNSAFE_REPARSE"
        if not stat.S_ISREG(info.st_mode):
            return None,"IN_SCOPE_FILELIST_NOT_REGULAR"
        return m,None
    except FileNotFoundError:
        return None,"CONFIRMED_NO_FILELIST"
    except OSError:
        return None,"IN_SCOPE_FILELIST_UNREADABLE"


def authorized_project_roots(paths):
    """Explicit opt-in; no inferred sibling/user-directory privileges."""
    result=[]
    for p in paths:
        if not p.is_absolute() or p.name.casefold()!="baro_mod_sources":
            raise ValueError("only the verified game-specific baro_mod_sources root is accepted")
        if not p.is_dir():
            raise ValueError("explicit game-specific readonly project root does not exist")
        for node in (p,*p.parents):
            deny_link(node)
        result.append(p)
    return tuple(dict.fromkeys(result))


def read_discovery_names(path):
    """Read the supported identity fields only, capped and without XML declarations with entities."""
    deny_link(path)
    with path.open("rb") as handle:
        raw=handle.read(MAX_DISCOVERY_FILELIST+1)
    if len(raw)>MAX_DISCOVERY_FILELIST:
        raise ValueError("filelist size exceeds identity-only scan limit")
    text=raw.decode("utf-8-sig")
    if chr(0) in text or "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
        raise ValueError("unsafe XML identity declaration")
    p=ET.fromstring(text)
    if p.tag.rsplit("}",1)[-1].casefold()!="contentpackage":
        raise ValueError("unknown package identity")
    name=(p.get("name") or "").strip().casefold()
    identities={name} if name else set()
    identities.update(a.strip().casefold() for a in re.split(r"[,，]",p.get("altnames") or "") if a.strip())
    for e in p.iter():
        if e.tag.rsplit("}",1)[-1].lower() in {"packagealias","modalias"}:
            value=(e.get("name") or (e.text or "")).strip().casefold()
            if value:
                identities.add(value)
    return identities


def destination_plan(root, data, index, roots=(), project_roots=()):
    deny_link(data)
    if not data.is_dir() or not (data/"config_player.xml").is_file():
        raise ValueError("not an initialized Barotrauma config directory")
    safe_descendant(data/"config_player.xml",data)
    additions,blockers=[],[]
    reused=[]
    local=data/"LocalMods"
    safe_descendant(local,data)
    dlc=data/"DLC"
    safe_descendant(dlc,data)
    explicit=authorized_project_roots(project_roots)
    scopes=list(dict.fromkeys([local,dlc,data/"WorkshopMods"/"Installed",*roots,*explicit]))
    index_names={p["name"].casefold():p for p in index["local_packages"]}
    names={}
    reparse={"scanned":0,"in_scope_readonly":0,"inactive_verified":{},"explicit_project_root_count":len(explicit),"unresolved":{}}
    for package_source in (local,dlc):
        if not package_source.exists():
            continue
        for item in sorted(package_source.iterdir()):
            meta=item/"filelist.xml"
            linked=is_reparse(item)
            if linked:
                reparse["scanned"]+=1
                meta,reason=scoped_link_target(item,scopes)
                if reason:
                    state=("inactive_verified" if reason in {"CONFIRMED_NOT_PACKAGE_DIRECTORY","CONFIRMED_MISSING_TARGET","CONFIRMED_NO_FILELIST"} else "unresolved")
                    counts=reparse[state]
                    counts[reason]=counts.get(reason,0)+1
                    continue
            else:
                safe_descendant(item,data)
                if not item.is_dir():
                    continue
                if is_reparse(meta):
                    unresolved=reparse["unresolved"]
                    unresolved["FILELIST_REPARSE"]=unresolved.get("FILELIST_REPARSE",0)+1
                    continue
                try:
                    meta_info=meta.lstat()
                    if not stat.S_ISREG(meta_info.st_mode):
                        continue
                except FileNotFoundError:
                    continue
                except OSError:
                    unresolved=reparse["unresolved"]
                    unresolved["FILELIST_UNREADABLE"]=unresolved.get("FILELIST_UNREADABLE",0)+1
                    continue
            try:
                for identity in read_discovery_names(meta):
                    if identity in index_names:
                        names.setdefault(identity,[]).append(item)
                if linked:
                    reparse["in_scope_readonly"]+=1
            except (ET.ParseError,OSError,ValueError,UnicodeError):
                unresolved=reparse["unresolved"]
                unresolved["FILELIST_UNPARSEABLE"]=unresolved.get("FILELIST_UNPARSEABLE",0)+1
    if reparse["unresolved"] and index_names:
        blockers.append("cannot prove selected local package names are unique: unresolved local paths were not opened")
    for package in index["local_packages"]:
        directory=safe_name(package["directory"])
        src=root/"local_packages"/directory
        dst=local/directory
        # Never install via a link, even when its direct read-only target was in scope.
        if is_reparse(dst):
            blockers.append(f"selected target is an existing reparse point: {directory}")
            continue
        safe_descendant(dst,data)
        matching=names.get(package["name"].casefold(),[])
        if any(p!=dst for p in matching):
            blockers.append(f"existing local package declares same name or alias: {directory}")
            continue
        if dst.exists():
            if not dst.is_dir():
                blockers.append(f"refusing to overwrite non-directory: {directory}")
                continue
            observed=files_at(dst)
            if observed==package["files"]:
                reused.append({"directory":directory,"status":"RAW_EXACT_BYTES","tree_sha256":tree_digest(observed)})
            elif package.get("accepted_existing_xml_crlf") and observed==package["accepted_existing_xml_crlf"]:
                reused.append({"directory":directory,"status":"EXPLICIT_XML_CRLF_NO_WRITE","tree_sha256":tree_digest(observed)})
            else:
                blockers.append(f"refusing to overwrite unknown or changed same-folder package: {directory}")
        else:
            additions.append(("dir",src,dst,package["files"]))
    profile_name=safe_name(index["profile_name"])
    dst=data/"ModLists"/profile_name
    safe_descendant(dst,data)
    if dst.exists() and (not dst.is_file() or digest(dst.read_bytes()) != index["profile_sha256"]):
        blockers.append(f"refusing to overwrite changed same-name profile: {profile_name}")
    if not dst.exists():
        additions.append(("file",root/"profile"/profile_name,dst,index["profile_sha256"]))
    return additions,blockers,reused,reparse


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


def preflight(root, data, roots, appmanifests, *, check=game_running, project_roots=(), installed_roots=()):
    """Read-only preview. DIAGNOSTIC_OK never means installer/write readiness."""
    index = read_bundle(root)
    if index["classification"] == "PREPLAY_CHECKED":
        demand_closed(check)
        game_build_id(appmanifests, index["steam_client_build_id"])
        workshop_report=read_workshop(index, roots, installed_roots)
    else:
        workshop_report={}
    plan,blockers,reused,reparse = destination_plan(root,data,index,(*roots,*installed_roots),project_roots)
    return {"status": ("BLOCKED" if blockers else "PRECHECK_PASS" if index["classification"] == "PREPLAY_CHECKED"
                       else "DIAGNOSTIC_OK_NOT_INSTALLABLE"),
            "profile_sha256": index["profile_sha256"],
            "addition_candidates": [dst.relative_to(data).as_posix() for _,_,dst,_ in plan],
            "additions": [dst.relative_to(data).as_posix() for _,_,dst,_ in plan] if not blockers else [],
            "blockers": blockers,"existing_packages_untouched":reused,"local_reparse":reparse,
            "workshop":workshop_report,"game_settings_written": False}


def apply(root, data, roots, appmanifests, *, check=game_running, project_roots=(), installed_roots=()):
    index = read_bundle(root)
    if index["classification"] != "PREPLAY_CHECKED":
        raise ValueError("diagnostic bundle: installation refused; use the plan/subscription list")
    demand_closed(check)
    game_build_id(appmanifests, index["steam_client_build_id"])
    read_workshop(index, roots, installed_roots)
    plan,blockers,_,_ = destination_plan(root,data,index,(*roots,*installed_roots),project_roots)
    if blockers:
        raise ValueError("; ".join(blockers))
    if not plan:
        return "NO_CHANGE", None
    with lock(data):
        demand_closed(check)
        plan,blockers,_,_ = destination_plan(root,data,index,(*roots,*installed_roots),project_roots)
        if blockers:
            raise ValueError("; ".join(blockers))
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
    parser.add_argument("--readonly-project-root", action="append", type=Path, default=[],
                        help="explicit game-specific baro_mod_sources root for size-bounded link/identity inspection only")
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
        steam = steam_roots() if (not args.data_dir or not args.check) else []
        data = (args.data_dir or data_default(steam)).absolute()
        if args.action == "install" or args.check:
            roots = [p.absolute() for p in args.workshop_dir]
            roots += [s/"workshop"/"content"/"602960" for s in steam if (s/"workshop"/"content"/"602960").is_dir()]
            manifests = [p.absolute() for p in args.steam_appmanifest]
            manifests += [p/"appmanifest_602960.acf" for p in steam]
            for r in [p.absolute() for p in args.workshop_dir]:
                if r.name=="602960" and r.parent.name=="content" and r.parent.parent.name=="workshop":
                    manifests.append(r.parents[2]/"appmanifest_602960.acf")
            installed_roots=[]
            installed = data/"WorkshopMods"/"Installed"
            if installed.is_dir():
                installed_roots.append(installed)
            if steam or not args.check or index["classification"]=="PREPLAY_CHECKED":
                for env in ("LOCALAPPDATA","APPDATA"):
                    if os.environ.get(env):
                        cache=Path(os.environ[env])/APP_FOLDER/"WorkshopMods"/"Installed"
                        if cache.is_dir():
                            installed_roots.append(cache)
            roots = list(dict.fromkeys(roots))
            installed_roots=list(dict.fromkeys(installed_roots))
            if args.check:
                report=preflight(root,data,roots,manifests,project_roots=args.readonly_project_root,installed_roots=installed_roots)
                print(json.dumps(report,ensure_ascii=True,sort_keys=True))
                return 2 if report["status"]=="BLOCKED" else 0
            status, receipt = apply(root,data,roots,manifests,project_roots=args.readonly_project_root,installed_roots=installed_roots)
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
