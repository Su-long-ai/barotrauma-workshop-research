#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json, os, pathlib, re, shutil, subprocess, sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

APP_ID="602960"

def sha256_file(path:pathlib.Path)->str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):
            h.update(b)
    return h.hexdigest()

def treehash(root:pathlib.Path)->str:
    h=hashlib.sha256()
    for f in sorted(x for x in root.rglob("*") if x.is_file()):
        h.update(f.relative_to(root).as_posix().encode())
        h.update(b"\0")
        with f.open("rb") as fh:
            for b in iter(lambda:fh.read(1024*1024),b""):
                h.update(b)
    return h.hexdigest()

def package_name(root:pathlib.Path)->str:
    fl=root/"filelist.xml"
    if not fl.is_file():
        matches=list(root.rglob("filelist.xml"))
        if len(matches)!=1:
            return ""
        fl=matches[0]
    try:
        return ET.parse(fl).getroot().attrib.get("name","")
    except Exception:
        return ""

def profile_tokens(path:pathlib.Path):
    raw=path.read_bytes().replace(b"\r\n",b"\n")
    tokens=[]
    for e in ET.fromstring(raw):
        tag=e.tag.split("}")[-1]
        if tag=="Vanilla": continue
        if tag=="Workshop": tokens.append(("Workshop",e.attrib["id"],e.attrib.get("name","")))
        elif tag=="Local": tokens.append(("Local",e.attrib["name"],e.attrib.get("name","")))
        else: raise RuntimeError(f"unsupported profile node: {tag}")
    return hashlib.sha256(raw).hexdigest(),tokens

def process_running(image:str)->bool:
    if os.name!="nt": return False
    try:
        p=subprocess.run(["tasklist","/FI",f"IMAGENAME eq {image}","/FO","CSV","/NH"],
                         capture_output=True,text=True,errors="replace",timeout=8)
        return image.lower() in (p.stdout or "").lower()
    except Exception:
        return False

def running_processes():
    return [x for x in ("Barotrauma.exe","DedicatedServer.exe") if process_running(x)]

def iter_package_roots(base:pathlib.Path):
    if not base.exists(): return
    seen=set()
    for fl in base.rglob("filelist.xml"):
        root=fl.parent
        key=str(root.resolve()).lower()
        if key in seen: continue
        seen.add(key)
        yield root

def build_package_index(roots, wanted_names):
    index={name:[] for name in wanted_names}
    for kind,base in roots:
        if not base.exists(): continue
        for root in iter_package_roots(base):
            name=package_name(root)
            if name in index:
                index[name].append((kind,root))
    return index

def resolve_support(name, expected, index):
    candidates=[]
    for kind,root in index.get(name,[]):
        actual=treehash(root)
        rec={"kind":kind,"path":str(root),"tree_sha256":actual,"exact":actual==expected}
        candidates.append(rec)
        if rec["exact"]:
            return rec,candidates
    return None,candidates

def resolve_runtime_workshop_filelist(wid, installed_root, raw_root):
    a=installed_root/wid/"filelist.xml"
    if a.is_file(): return a
    b=raw_root/wid/"filelist.xml"
    if b.is_file(): return b
    return None

def load_json(path): return json.loads(path.read_text(encoding="utf-8-sig"))

def default_paths(game_dir:pathlib.Path, repo:pathlib.Path, plan):
    steamapps=game_dir.parent.parent
    raw_workshop=steamapps/"workshop"/"content"/APP_ID
    installed=pathlib.Path(os.environ.get("LOCALAPPDATA",""))/"Daedalic Entertainment GmbH"/"Barotrauma"/"WorkshopMods"/"Installed"
    repo_roots=[repo/pathlib.PurePosixPath(x) for x in plan.get("repo_source_roots",[])]
    return {
        "raw_workshop":raw_workshop,
        "installed":installed,
        "localmods":game_dir/"LocalMods",
        "repo_roots":repo_roots,
        "config":game_dir/"config_player.xml",
        "state":game_dir/"QYZ_B1_R20_CLIENT_OVERLAY_STATE.json",
    }

def resolve_all(repo,game_dir,plan):
    paths=default_paths(game_dir,repo,plan)
    comp=repo/pathlib.PurePosixPath(plan["product_composition"])
    lockp=repo/pathlib.PurePosixPath(plan["public_workshop_lock"])
    profile_sha,tokens=profile_tokens(comp)
    errors=[]
    if profile_sha!=plan["product_composition_sha256"]:
        errors.append(f"composition hash drift: {profile_sha}")
    if len(tokens)!=plan["expected_final_regular_package_count"]:
        errors.append(f"composition package count {len(tokens)}")
    lock=load_json(lockp)
    if lock.get("composition_sha256")!=profile_sha:
        errors.append("public lock composition hash mismatch")
    locked={str(x["id"]):x for x in lock.get("workshop",[])}
    workshop=[]
    for typ,key,name in tokens:
        if typ!="Workshop": continue
        row=locked.get(key)
        raw=paths["raw_workshop"]/key
        actual=treehash(raw) if raw.exists() else None
        runtime_fl=resolve_runtime_workshop_filelist(key,paths["installed"],paths["raw_workshop"])
        ok=bool(row and actual==row.get("tree_sha256") and runtime_fl is not None)
        workshop.append({
            "id":key,"name":name,"raw_root":str(raw),"actual_tree_sha256":actual,
            "expected_tree_sha256":row.get("tree_sha256") if row else None,
            "runtime_filelist":str(runtime_fl) if runtime_fl else None,"exact":ok
        })
        if not ok: errors.append(f"Workshop {key} exact payload/runtime filelist unavailable")
    if len(workshop)!=plan["expected_workshop_count"]:
        errors.append(f"workshop count {len(workshop)}")
    support_roots=[("steam_raw",paths["raw_workshop"]),("localmods",paths["localmods"])]
    support_roots += [("repo",x) for x in paths["repo_roots"]]
    supports=[]
    manifest={x["name"]:x["tree_sha256"] for x in plan["local_supports"]}
    support_index=build_package_index(support_roots,set(manifest))
    for typ,key,_ in tokens:
        if typ!="Local": continue
        expected=manifest.get(key)
        if not expected:
            supports.append({"name":key,"exact":False,"error":"missing support manifest entry"})
            errors.append(f"support manifest missing {key}")
            continue
        exact,cands=resolve_support(key,expected,support_index)
        supports.append({
            "name":key,"expected_tree_sha256":expected,"exact":exact is not None,
            "source":exact,"candidate_count":len(cands)
        })
        if exact is None: errors.append(f"exact support source unavailable: {key}")
    if len(supports)!=plan["expected_local_support_count"]:
        errors.append(f"support count {len(supports)}")
    return {
        "schema":"qyz.b1-r20-client-resolve.v1","game_dir":str(game_dir),
        "composition_sha256":profile_sha,"tokens":[f"W:{k}" if t=="Workshop" else f"L:{k}" for t,k,_ in tokens],
        "workshop":workshop,"supports":supports,"errors":errors,"pass":not errors,
        "paths":{k:(str(v) if not isinstance(v,list) else [str(x) for x in v]) for k,v in paths.items()}
    }

def path_to_token(path_text,game_dir):
    m=re.search(r"(?<!\d)(\d{9,10})(?!\d)",path_text)
    if m: return "W:"+m.group(1)
    p=pathlib.Path(path_text.replace("/",os.sep))
    if not p.is_absolute(): p=game_dir/p
    if not p.is_file(): raise RuntimeError(f"configured filelist missing: {p}")
    name=ET.parse(p).getroot().attrib.get("name","")
    if not name: raise RuntimeError(f"configured local package has no name: {p}")
    return "L:"+name

def current_config_tokens(config,game_dir):
    if not config.is_file(): return []
    root=ET.parse(config).getroot()
    reg=root.find("./contentpackages/regularpackages")
    if reg is None: return []
    return [path_to_token(x.attrib.get("path",""),game_dir) for x in reg.findall("package")]

def safe_leaf(i,name):
    clean=re.sub(r"[^A-Za-z0-9_.-]+","_",name).strip("_")[:90]
    return f"{i:02d}_{clean or 'support'}"

def ensure_stopped():
    p=running_processes()
    if p: raise RuntimeError("refusing mutation while running: "+", ".join(p))

def status(repo,game_dir,plan):
    resolved=resolve_all(repo,game_dir,plan)
    paths=default_paths(game_dir,repo,plan)
    current=current_config_tokens(paths["config"],game_dir)
    resolved["current_config_tokens"]=current
    resolved["current_config_exact"]=current==resolved["tokens"]
    resolved["state_present"]=paths["state"].exists()
    resolved["running_processes"]=running_processes()
    resolved["safe_to_mutate"]=not resolved["running_processes"]
    return resolved

def prepare(repo,game_dir,plan):
    ensure_stopped()
    paths=default_paths(game_dir,repo,plan)
    if paths["state"].exists(): raise RuntimeError(f"overlay state already exists: {paths['state']}")
    if not paths["config"].is_file(): raise RuntimeError(f"config missing: {paths['config']}")
    resolved=resolve_all(repo,game_dir,plan)
    if not resolved["pass"]: raise RuntimeError("payload resolution failed: "+"; ".join(resolved["errors"]))
    stamp=datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    backup=game_dir/"_QYZ_Backup"/f"b1-r20-client-{stamp}"
    staging=paths["localmods"]/f"_QYZ_B1_R20_CLIENT_{stamp}"
    backup.mkdir(parents=True,exist_ok=False)
    staging.mkdir(parents=True,exist_ok=False)
    shutil.copy2(paths["config"],backup/"config_player.xml")
    staged={}
    try:
        for i,s in enumerate(resolved["supports"],1):
            src=pathlib.Path(s["source"]["path"])
            dst=staging/safe_leaf(i,s["name"])
            shutil.copytree(src,dst)
            actual=treehash(dst)
            if actual!=s["expected_tree_sha256"]:
                raise RuntimeError(f"staged support hash mismatch: {s['name']} {actual}")
            staged[s["name"]]={"path":str(dst),"tree_sha256":actual}
        state={
            "schema":"qyz.b1-r20-client-overlay-state.v1","prepared_utc":datetime.now(timezone.utc).isoformat(),
            "composition_sha256":resolved["composition_sha256"],"config_path":str(paths["config"]),
            "config_backup":str(backup/"config_player.xml"),"config_sha256":sha256_file(paths["config"]),
            "backup_root":str(backup),"staging_root":str(staging),"staged_supports":staged,
            "tokens":resolved["tokens"],"activated":False
        }
        paths["state"].write_text(json.dumps(state,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        return {"schema":"qyz.b1-r20-client-prepare.v1","pass":True,"mutated_config":False,
                "backup_root":str(backup),"staging_root":str(staging),"staged_support_count":len(staged),
                "composition_sha256":resolved["composition_sha256"]}
    except Exception:
        shutil.rmtree(staging,ignore_errors=True)
        shutil.rmtree(backup,ignore_errors=True)
        raise

def activate(repo,game_dir,plan):
    ensure_stopped()
    paths=default_paths(game_dir,repo,plan)
    if not paths["state"].is_file(): raise RuntimeError("run Prepare first")
    state=load_json(paths["state"])
    if state.get("activated"): return {"schema":"qyz.b1-r20-client-activate.v1","pass":True,"already_activated":True}
    if sha256_file(paths["config"])!=state["config_sha256"]:
        raise RuntimeError("config_player.xml changed after Prepare")
    resolved=resolve_all(repo,game_dir,plan)
    if not resolved["pass"]: raise RuntimeError("public/source payload drift after Prepare: "+"; ".join(resolved["errors"]))
    staged=state["staged_supports"]
    for s in plan["local_supports"]:
        rec=staged.get(s["name"])
        if not rec: raise RuntimeError(f"staged support missing: {s['name']}")
        actual=treehash(pathlib.Path(rec["path"]))
        if actual!=s["tree_sha256"]: raise RuntimeError(f"staged support drift: {s['name']}")
    workshop_filelist={x["id"]:x["runtime_filelist"] for x in resolved["workshop"]}
    root=ET.parse(paths["config"])
    cfg=root.getroot()
    reg=cfg.find("./contentpackages/regularpackages")
    if reg is None: raise RuntimeError("config contentpackages/regularpackages missing")
    for child in list(reg): reg.remove(child)
    comp=repo/pathlib.PurePosixPath(plan["product_composition"])
    _,tokens=profile_tokens(comp)
    for typ,key,_ in tokens:
        if typ=="Workshop":
            fl=workshop_filelist.get(key)
            if not fl: raise RuntimeError(f"runtime Workshop filelist missing: {key}")
            value=pathlib.Path(fl).as_posix()
        else:
            fl=pathlib.Path(staged[key]["path"])/"filelist.xml"
            if not fl.is_file(): raise RuntimeError(f"staged filelist missing: {key}")
            try: value=fl.relative_to(game_dir).as_posix()
            except ValueError: value=fl.as_posix()
        ET.SubElement(reg,"package",{"path":value,"enabled":"true"})
    tmp=paths["config"].with_suffix(".qyz-r20.tmp")
    ET.indent(root,space="  ")
    root.write(tmp,encoding="utf-8",xml_declaration=True)
    os.replace(tmp,paths["config"])
    current=current_config_tokens(paths["config"],game_dir)
    if current!=state["tokens"]:
        shutil.copy2(state["config_backup"],paths["config"])
        raise RuntimeError("activated config token order mismatch; original config restored")
    state["activated"]=True
    state["activated_utc"]=datetime.now(timezone.utc).isoformat()
    state["activated_config_sha256"]=sha256_file(paths["config"])
    paths["state"].write_text(json.dumps(state,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return {"schema":"qyz.b1-r20-client-activate.v1","pass":True,"final_regular_packages":len(current),
            "composition_sha256":state["composition_sha256"],"activated_config_sha256":state["activated_config_sha256"]}

def rollback(repo,game_dir,plan):
    ensure_stopped()
    paths=default_paths(game_dir,repo,plan)
    if not paths["state"].is_file():
        return {"schema":"qyz.b1-r20-client-rollback.v1","pass":True,"mutated":False,"reason":"NO_STATE"}
    state=load_json(paths["state"])
    backup=pathlib.Path(state["config_backup"])
    if not backup.is_file(): raise RuntimeError(f"config backup missing: {backup}")
    shutil.copy2(backup,paths["config"])
    shutil.rmtree(state.get("staging_root",""),ignore_errors=True)
    paths["state"].unlink()
    return {"schema":"qyz.b1-r20-client-rollback.v1","pass":True,"mutated":True,
            "restored_config_sha256":sha256_file(paths["config"])}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("action",choices=("status","prepare","activate","rollback"))
    ap.add_argument("--game-dir",default=r"D:\steam\steamapps\common\Barotrauma")
    ap.add_argument("--plan",default="")
    args=ap.parse_args()
    repo=pathlib.Path(__file__).resolve().parents[1]
    plan_path=pathlib.Path(args.plan) if args.plan else repo/"docs/preplay/client_acceptance/B1_R20_CLIENT_OVERLAY.json"
    plan=load_json(plan_path)
    game=pathlib.Path(args.game_dir)
    try:
        if args.action=="status": out=status(repo,game,plan)
        elif args.action=="prepare": out=prepare(repo,game,plan)
        elif args.action=="activate": out=activate(repo,game,plan)
        else: out=rollback(repo,game,plan)
        print(json.dumps(out,ensure_ascii=False,indent=2))
        return 0 if out.get("pass",False) else 2
    except Exception as e:
        print(json.dumps({"schema":"qyz.b1-r20-client-overlay-error.v1","action":args.action,
                          "pass":False,"error":f"{type(e).__name__}: {e}"},ensure_ascii=False,indent=2))
        return 2

if __name__=="__main__":
    raise SystemExit(main())
