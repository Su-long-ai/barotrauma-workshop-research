#!/usr/bin/env python3
"""Stage the proven 1.15.34.1 Linux VCE server rebuild into the DDA dependency closure.

This intentionally mutates only an ephemeral Workshop closure before profile
materialization so the normal identity builder hashes the exact tested bytes.
"""
import argparse,hashlib,json,pathlib,shutil,xml.etree.ElementTree as ET

PINNED_SOURCE_COMMIT="cb4a0fa1fbbb2f5f05ca02627489ca11bd3b030a"
TARGET_GAME="1.15.34.1"

def sha256(p:pathlib.Path)->str:
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()

def treehash(p:pathlib.Path)->str:
    h=hashlib.sha256()
    for f in sorted(x for x in p.rglob("*") if x.is_file()):
        h.update(f.relative_to(p).as_posix().encode());h.update(b"\0")
        with f.open("rb") as fh:
            for b in iter(lambda:fh.read(1024*1024),b""): h.update(b)
    return h.hexdigest()

def copy(src:pathlib.Path,dst:pathlib.Path,copies:list[str]):
    dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(src,dst)
    copies.append(str(dst))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--workshop-root",required=True)
    ap.add_argument("--server-root",required=True)
    ap.add_argument("--rebuilt-dll",required=True)
    ap.add_argument("--source-commit",default=PINNED_SOURCE_COMMIT)
    ap.add_argument("--target-game",default=TARGET_GAME)
    ap.add_argument("--out",required=True)
    a=ap.parse_args()

    ws=pathlib.Path(a.workshop_root)
    server=pathlib.Path(a.server_root)
    built=pathlib.Path(a.rebuilt_dll)
    out=pathlib.Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    if a.source_commit != PINNED_SOURCE_COMMIT:
        raise SystemExit(f"refusing non-pinned VCE source {a.source_commit}")
    if a.target_game != TARGET_GAME:
        raise SystemExit(f"refusing target game {a.target_game}")
    if not built.is_file(): raise SystemExit(f"rebuilt VCE DLL missing: {built}")

    vce=ws/"3606054332";dda=ws/"3159849099"
    if not (vce/"filelist.xml").is_file(): raise SystemExit("VCE Workshop root missing")
    if not (dda/"filelist.xml").is_file(): raise SystemExit("DDA Workshop root missing")

    copies=[]
    vce_target=vce/"bin"/"Linux"/"Server"/"VanillaComponentsExpandedServer.dll"
    copy(built,vce_target,copies)
    copy(built,server/"VanillaComponentsExpandedServer.dll",copies)

    built_deps=built.with_suffix(".deps.json")
    if built_deps.is_file():
        copy(built_deps,vce_target.with_suffix(".deps.json"),copies)
        copy(built_deps,server/"VanillaComponentsExpandedServer.deps.json",copies)

    plugin_infos=list(dda.rglob("PluginInfo.xml"))
    if not plugin_infos: raise SystemExit("DDA PluginInfo.xml missing")
    server_dirs=set()
    for pi in plugin_infos:
        copy(built,pi.parent/"VanillaComponentsExpandedServer.dll",copies)
        if built_deps.is_file(): copy(built_deps,pi.parent/"VanillaComponentsExpandedServer.deps.json",copies)
        try:
            root=ET.parse(pi).getroot()
            for mi in root.iter():
                if mi.tag.split("}")[-1].lower()!="mainassemblyinfo": continue
                platforms=mi.attrib.get("platforms","")
                targets=mi.attrib.get("targets","")
                if "Linux" not in platforms or "Server" not in targets: continue
                apath=mi.attrib.get("assemblypath","")
                rel=apath.replace("%ModDir%/","").replace("%ModDir%\\","")
                if rel: server_dirs.add((dda/pathlib.Path(rel)).parent)
        except Exception as e:
            raise SystemExit(f"failed parsing {pi}: {e}")

    deps_patches=[]
    for d in sorted(server_dirs):
        copy(built,d/"VanillaComponentsExpandedServer.dll",copies)
        if built_deps.is_file(): copy(built_deps,d/"VanillaComponentsExpandedServer.deps.json",copies)
        deps_file=d/"Deep-Diving-ArmoryServer.deps.json"
        if not deps_file.is_file(): continue
        jd=json.loads(deps_file.read_text(encoding="utf-8-sig"))
        tf=next(iter(jd.get("targets",{})),None)
        if not tf: raise SystemExit(f"DDA deps target missing: {deps_file}")
        target=jd["targets"][tf]
        main_key=next((k for k in target if k.startswith("Deep-Diving-ArmoryServer/")),None)
        if not main_key: raise SystemExit(f"DDA deps main target missing: {deps_file}")
        target[main_key].setdefault("dependencies",{})["VanillaComponentsExpandedServer"]="1.0.0"
        target["VanillaComponentsExpandedServer/1.0.0"]={"runtime":{"VanillaComponentsExpandedServer.dll":{}}}
        jd.setdefault("libraries",{})["VanillaComponentsExpandedServer/1.0.0"]={
            "type":"project","serviceable":False,"sha512":""
        }
        deps_file.write_text(json.dumps(jd,indent=2),encoding="utf-8")
        deps_patches.append({
            "path":str(deps_file.relative_to(dda)).replace("\\","/"),
            "target_framework":tf,
            "main_key":main_key,
            "added_dependency":"VanillaComponentsExpandedServer/1.0.0"
        })

    report={
        "pass":bool(plugin_infos and server_dirs and deps_patches),
        "source_commit":a.source_commit,
        "target_game":a.target_game,
        "rebuilt_dll":str(built),
        "rebuilt_dll_sha256":sha256(built),
        "vce_target":str(vce_target),
        "plugin_info_count":len(plugin_infos),
        "dda_server_dirs":[str(x.relative_to(dda)).replace("\\","/") for x in sorted(server_dirs)],
        "deps_patches":deps_patches,
        "copy_destinations":copies,
        "vce_tree_sha256_after_stage":treehash(vce),
        "dda_tree_sha256_after_stage":treehash(dda)
    }
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=True,indent=2))
    if not report["pass"]: raise SystemExit(2)

if __name__=="__main__": main()
