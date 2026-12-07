#!/usr/bin/env python3
import argparse,csv,collections,datetime,hashlib,json,os,pathlib,re,xml.etree.ElementTree as ET

APPID="602960"
SUSPICIOUS_TYPES={"IgnoresAccessChecksToAttribute","IsExternalInit","NullableAttribute","NullableContextAttribute"}

def tn(x): return str(x).split("}")[-1]
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()


def semantic_profile_sha256(path):
    root=ET.parse(path).getroot()
    payload={
        "root":{"tag":tn(root.tag),"attrs":sorted(root.attrib.items())},
        "entries":[{"tag":tn(e.tag),"attrs":sorted(e.attrib.items())} for e in list(root)]
    }
    raw=json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()

def filelist_meta(moddir):
    p=moddir/"filelist.xml"
    out={"name":moddir.name,"gameversion":"","modversion":"","dependencies":[],"requiresfreshsave":False,"filelist_exists":p.exists()}
    if not p.exists(): return out
    try:
        r=ET.parse(p).getroot()
        out.update({"name":r.attrib.get("name",moddir.name),"gameversion":r.attrib.get("gameversion",""),"modversion":r.attrib.get("modversion",""),"requiresfreshsave":str(r.attrib.get("requiresfreshsave","False")).lower()=="true"})
        for e in r.iter():
            if tn(e.tag).lower()=="dependency":
                out["dependencies"].append(dict(e.attrib))
    except Exception as e: out["filelist_error"]=repr(e)
    return out

def direct_definitions(root,path):
    rows=[]
    def add(e,override):
        ident=e.attrib.get("identifier") or e.attrib.get("Identifier")
        if ident:
            rows.append({"identifier":ident.lower(),"raw_identifier":ident,"tag":tn(e.tag).lower(),"override":bool(override),"file":path})
    add(root,False)
    for child in list(root):
        ct=tn(child.tag).lower()
        if ct=="override":
            for e in list(child): add(e,True)
        else:
            add(child,False)
    return rows


def harmony_semantics(txt,start):
    end=len(txt)
    nxt=re.search(r"\[\s*HarmonyPatch\b|HarmonyPatch\s*\(",txt[start+80:],re.I)
    if nxt: end=min(end,start+80+nxt.start())
    window=txt[start:end]
    kinds=[]
    for kind,pat in (
        ("Prefix",r"\bHarmonyPrefix\b|\b(?:public|private|protected|internal|static|\s)+\s*(?:bool|void)\s+Prefix\s*\("),
        ("Postfix",r"\bHarmonyPostfix\b|\b(?:public|private|protected|internal|static|\s)+\s*(?:bool|void)\s+Postfix\s*\("),
        ("Transpiler",r"\bHarmonyTranspiler\b|\bTranspiler\s*\("),
        ("Finalizer",r"\bHarmonyFinalizer\b|\bFinalizer\s*\("),
    ):
        if re.search(pat,window,re.I): kinds.append(kind)
    prefix_can_skip=bool(
        "Prefix" in kinds
        and re.search(r"\bbool\s+Prefix\s*\(",window,re.I)
        and re.search(r"\breturn\s+false\s*;",window,re.I)
    )
    priority=[]
    for m in re.finditer(r"HarmonyPriority\s*\(\s*([^\)]+)\)",window,re.I):
        priority.append(m.group(1).strip())
    return {"patch_types":kinds,"prefix_can_skip_original":prefix_can_skip,"priority":priority,"snippet":window[:1800]}

def scan_mod(moddir,wid):
    meta=filelist_meta(moddir)
    defs=[]; hooks=[]; lua_patches=[]; harmony=[]; hotkeys=[]; shims=[]; parse_errors=[]; code_files=collections.Counter(); textlangs=set()
    for p in moddir.rglob("*"):
        if not p.is_file(): continue
        ext=p.suffix.lower(); rel=str(p.relative_to(moddir)).replace("\\","/")
        if ext==".xml":
            try:
                root=ET.parse(p).getroot()
                if rel.lower()!="filelist.xml":
                    defs.extend(direct_definitions(root,rel))
                if tn(root.tag).lower() in {"infotexts","text","texts"}:
                    lang=(root.attrib.get("language") or root.attrib.get("Language") or "").strip()
                    if lang: textlangs.add(lang)
            except Exception as e:
                parse_errors.append({"file":rel,"error":repr(e)})
        elif ext in {".lua",".cs"}:
            code_files[ext]+=1
            try: txt=p.read_text(encoding="utf-8",errors="ignore")
            except Exception: continue
            if ext==".lua":
                for m in re.finditer(r'Hook\.Add\s*\(\s*["\']([^"\']+)["\']\s*,\s*["\']([^"\']+)["\']',txt,re.I):
                    hooks.append({"event":m.group(1),"id":m.group(2),"file":rel})
                for m in re.finditer(r'Hook\.Patch\s*\(\s*["\']([^"\']+)["\']\s*,\s*["\']([^"\']+)["\']\s*,\s*["\']([^"\']+)["\']',txt,re.I):
                    window=txt[m.start():min(len(txt),m.start()+2200)]
                    hm=re.search(r'Hook\.HookMethodType\.([A-Za-z]+)',window)
                    method_type=hm.group(1) if hm else "Unknown"
                    lua_patches.append({
                        "id":m.group(1),"type":m.group(2),"method":m.group(3),
                        "target":m.group(2)+"."+m.group(3),
                        "hook_method_type":method_type,"file":rel,
                        "snippet":window[:1200]
                    })
                for line_no,line in enumerate(txt.splitlines(),1):
                    if not re.search(r"(keybind|hotkey|input|control|bind|shortcut)",line,re.I): continue
                    for km in re.finditer(r"Keys?\.([A-Za-z0-9_]+)",line):
                        key=km.group(1)
                        if key.lower() in {"none","unknown"}: continue
                        hotkeys.append({"key":key.upper(),"context":line.strip()[:180],"file":rel,"line":line_no})
            else:
                for m in re.finditer(r'HarmonyPatch\s*\(\s*typeof\s*\(\s*([^\)]+)\s*\)\s*,\s*["\']([^"\']+)["\']',txt,re.I):
                    harmony.append({"target":m.group(1).strip()+"."+m.group(2),"file":rel,**harmony_semantics(txt,m.start())})
                for m in re.finditer(r'HarmonyPatch\s*\(\s*typeof\s*\(\s*([^\)]+)\s*\)\s*,\s*nameof\s*\(\s*[^\.\)]+\.([^\)]+)\)',txt,re.I):
                    harmony.append({"target":m.group(1).strip()+"."+m.group(2).strip(),"file":rel,**harmony_semantics(txt,m.start())})
                for m in re.finditer(r'\[\s*HarmonyPatch\s*\(\s*["\']([^"\']+)["\']\s*,\s*["\']([^"\']+)["\']',txt,re.I):
                    harmony.append({"target":m.group(1)+"."+m.group(2),"file":rel,**harmony_semantics(txt,m.start())})
                for m in re.finditer(r'AccessTools\.Method\s*\(\s*typeof\s*\(\s*([^\)]+)\s*\)\s*,\s*(?:nameof\s*\([^\.\)]+\.([^\)]+)\)|["\']([^"\']+)["\'])',txt,re.I):
                    harmony.append({"target":m.group(1).strip()+"."+(m.group(2) or m.group(3)).strip(),"file":rel,**harmony_semantics(txt,m.start())})
                for name in SUSPICIOUS_TYPES:
                    if re.search(r'\b(class|struct)\s+'+re.escape(name)+r'\b',txt):
                        shims.append({"type":name,"file":rel})
    return {"id":wid,"meta":meta,"definitions":defs,"lua_hooks":hooks,"lua_patches":lua_patches,"harmony_targets":harmony,"hotkey_tokens":hotkeys[:200],
            "suspicious_shims":shims,"parse_errors":parse_errors,"code_files":dict(code_files),"text_languages":sorted(textlangs)}


def discover_local_packages():
    by_name={}
    roots=[
        pathlib.Path("projects/latest_unrestricted_cn_2026-12-07/local_support"),
        pathlib.Path("global_compat/generated_support"),
    ]
    for root in roots:
        if not root.exists(): continue
        for fl in root.glob("*/filelist.xml"):
            try:
                meta=filelist_meta(fl.parent)
                if meta.get("name"): by_name[meta["name"].lower()]={"dir":str(fl.parent),"meta":meta}
            except Exception:
                pass
    return by_name

def split_dep_names(raw):
    return [x.strip() for x in re.split(r"[,;]",raw or "") if x.strip()]

def audit_profile_order(profile_path,mods,local_packages):
    root=ET.parse(profile_path).getroot()
    entries=[]
    for e in root:
        kind=tn(e.tag)
        if kind=="Workshop":
            wid=e.attrib.get("id","")
            meta=mods.get(wid,{}).get("meta",{})
            entries.append({"kind":"Workshop","id":wid,"name":meta.get("name") or e.attrib.get("name",wid),"meta":meta})
        elif kind=="Local":
            name=e.attrib.get("name","")
            local=local_packages.get(name.lower(),{})
            entries.append({"kind":"Local","id":"","name":name,"meta":local.get("meta",{})})
    by_id={e["id"]:i for i,e in enumerate(entries) if e["id"]}
    by_name={e["name"].lower():i for i,e in enumerate(entries) if e["name"]}
    findings=[]; edges=[]

    for owner_index,entry in enumerate(entries):
        meta=entry.get("meta") or {}
        for dep in meta.get("dependencies",[]):
            dep_ids=re.findall(r"(?<!\d)\d{9,10}(?!\d)",dep.get("ids","") or "")
            dep_names=split_dep_names(dep.get("names",""))
            dep_index=None; resolved_by=None
            for dep_id in dep_ids:
                if dep_id in by_id:
                    dep_index=by_id[dep_id]; resolved_by="id:"+dep_id; break
            if dep_index is None:
                for dep_name in dep_names:
                    if dep_name.lower() in by_name:
                        dep_index=by_name[dep_name.lower()]; resolved_by="name:"+dep_name; break
            optional=str(dep.get("isoptional","False")).lower()=="true"
            order=(dep.get("order") or "None").strip().lower()
            owner_key=entry["id"] or entry["name"]
            if dep_index is None:
                if not optional:
                    findings.append({
                        "severity":"ERROR","kind":"PROFILE_MISSING_REQUIRED_DEPENDENCY",
                        "key":owner_key,"profile":str(profile_path),"owner_index":owner_index,
                        "dependency_ids":dep_ids,"dependency_names":dep_names
                    })
                continue

            dep_entry=entries[dep_index]
            dep_key=dep_entry["id"] or dep_entry["name"]
            if order=="below":
                # Official Barotrauma semantics: dependency must have a lower EnabledPackages index.
                edges.append((dep_index,owner_index,owner_key,dep_key,"Below"))
                if not dep_index < owner_index:
                    findings.append({
                        "severity":"ERROR","kind":"PROFILE_DEPENDENCY_ORDER_VIOLATION",
                        "key":owner_key,"profile":str(profile_path),"order":"Below",
                        "owner_index":owner_index,"dependency_index":dep_index,
                        "dependency":dep_key,"resolved_by":resolved_by,
                        "expected":"dependency_index < owner_index"
                    })
            elif order=="above":
                # Official Barotrauma semantics: dependency must have a higher EnabledPackages index.
                edges.append((owner_index,dep_index,owner_key,dep_key,"Above"))
                if not dep_index > owner_index:
                    findings.append({
                        "severity":"ERROR","kind":"PROFILE_DEPENDENCY_ORDER_VIOLATION",
                        "key":owner_key,"profile":str(profile_path),"order":"Above",
                        "owner_index":owner_index,"dependency_index":dep_index,
                        "dependency":dep_key,"resolved_by":resolved_by,
                        "expected":"dependency_index > owner_index"
                    })

    graph=collections.defaultdict(set); indeg=collections.Counter()
    for i in range(len(entries)): indeg[i]=0
    for a,b,owner,dep,order in edges:
        if b not in graph[a]:
            graph[a].add(b); indeg[b]+=1
    ready=[i for i in range(len(entries)) if indeg[i]==0]; sorted_count=0
    while ready:
        x=ready.pop(0); sorted_count+=1
        for y in sorted(graph[x]):
            indeg[y]-=1
            if indeg[y]==0: ready.append(y)
    if sorted_count!=len(entries):
        findings.append({
            "severity":"ERROR","kind":"PROFILE_DEPENDENCY_ORDER_CYCLE",
            "key":str(profile_path),"profile":str(profile_path),
            "stuck":[entries[i]["id"] or entries[i]["name"] for i,d in indeg.items() if d>0]
        })
    return {
        "profile":str(profile_path),"profile_sha256":semantic_profile_sha256(profile_path),
        "entries":[{"index":i,"kind":e["kind"],"id":e["id"],"name":e["name"]} for i,e in enumerate(entries)],
        "order_edges":[{"before_index":a,"after_index":b,"owner":owner,"dependency":dep,"order":order} for a,b,owner,dep,order in edges],
        "findings":findings,
        "pass":not any(x["severity"]=="ERROR" for x in findings)
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("steamlib")
    ap.add_argument("--targets",required=True)
    ap.add_argument("--out",default="global_compat/content_results")
    ap.add_argument("--profiles",nargs="*",default=[])
    a=ap.parse_args()
    ids=[x.strip() for x in pathlib.Path(a.targets).read_text().splitlines() if x.strip()]
    root=pathlib.Path(a.steamlib)/"steamapps"/"workshop"/"content"/APPID
    outdir=pathlib.Path(a.out);outdir.mkdir(parents=True,exist_ok=True)
    mods={};missing=[]
    for wid in ids:
        d=root/wid
        if not d.exists(): missing.append(wid);continue
        mods[wid]=scan_mod(d,wid)

    defs=collections.defaultdict(list); hooks=collections.defaultdict(list); lua_patch_ids=collections.defaultdict(list); lua_patch_targets=collections.defaultdict(list); harmonies=collections.defaultdict(list); shims=collections.defaultdict(list)
    for wid,m in mods.items():
        for d in m["definitions"]: defs[(d["identifier"],d["tag"])].append({"mod":wid,**d})
        for h in m["lua_hooks"]: hooks[(h["event"].lower(),h["id"].lower())].append({"mod":wid,**h})
        for h in m.get("lua_patches",[]):
            lua_patch_ids[h["id"].lower()].append({"mod":wid,**h})
            lua_patch_targets[h["target"].lower()].append({"mod":wid,**h})
        for h in m["harmony_targets"]: harmonies[h["target"].lower()].append({"mod":wid,**h})
        for x in m["suspicious_shims"]: shims[x["type"]].append({"mod":wid,**x})

    findings=[]
    for (ident,tag),rows in defs.items():
        owners=sorted(set(x["mod"] for x in rows))
        if len(owners)<2: continue
        overrides=[x for x in rows if x["override"]]
        non=[x for x in rows if not x["override"]]
        if len(non)>=2:
            sev="ERROR";kind="DUPLICATE_NON_OVERRIDE_DEFINITION"
        elif len(overrides)>=2:
            sev="WARN";kind="MULTI_OVERRIDE_CHAIN"
        else:
            sev="INFO";kind="OVERRIDE_BASE_INTERSECTION"
        findings.append({"severity":sev,"kind":kind,"key":ident,"tag":tag,"mods":owners,"evidence":rows[:12]})
    for key,rows in hooks.items():
        owners=sorted(set(x["mod"] for x in rows))
        if len(owners)>1:
            findings.append({"severity":"WARN","kind":"LUA_HOOK_ID_COLLISION","key":key[0]+"::"+key[1],"mods":owners,"evidence":rows[:12]})
    for key,rows in lua_patch_ids.items():
        owners=sorted(set(x["mod"] for x in rows))
        if len(owners)>1:
            findings.append({"severity":"WARN","kind":"LUA_PATCH_ID_COLLISION","key":key,"mods":owners,"evidence":rows[:12]})
    for key,rows in lua_patch_targets.items():
        owners=sorted(set(x["mod"] for x in rows))
        if len(owners)>1:
            findings.append({"severity":"WARN","kind":"LUA_PATCH_SHARED_TARGET","key":key,"mods":owners,
                             "hook_method_types":sorted(set(x.get("hook_method_type","Unknown") for x in rows)),
                             "evidence":rows[:12]})
    for key,rows in harmonies.items():
        # Only concrete Harmony registrations count as active owners. AccessTools/MethodInfo
        # references with no Prefix/Postfix/Transpiler/Finalizer are still retained as INFO
        # evidence because optional bridges may reference a target without installing a patch.
        active=[x for x in rows if x.get("patch_types")]
        refs=[x for x in rows if not x.get("patch_types")]
        owners=sorted(set(x["mod"] for x in active))
        if len(owners)>1:
            kinds=sorted(set(k for x in active for k in x.get("patch_types",[])))
            skip_owners=sorted(set(x["mod"] for x in active if x.get("prefix_can_skip_original")))
            transpiler_owners=sorted(set(x["mod"] for x in active if "Transpiler" in x.get("patch_types",[])))
            if len(skip_owners)>=2 or (skip_owners and transpiler_owners):
                sev="WARN"; kind="HARMONY_SHARED_TARGET_HIGH_RISK"
            elif transpiler_owners:
                sev="WARN"; kind="HARMONY_SHARED_TARGET_TRANSPILER"
            elif kinds and set(kinds)<= {"Postfix"}:
                sev="INFO"; kind="HARMONY_SHARED_TARGET_POSTFIX_ONLY"
            else:
                sev="WARN"; kind="HARMONY_SHARED_TARGET"
            findings.append({"severity":sev,"kind":kind,"key":key,"mods":owners,
                             "patch_types":kinds,"skip_original_owners":skip_owners,
                             "transpiler_owners":transpiler_owners,"evidence":active[:12]})
        refmods=sorted(set(x["mod"] for x in refs))
        if refs and any(m not in owners for m in refmods) and (owners or len(refmods)>1):
            findings.append({"severity":"INFO","kind":"HARMONY_TARGET_REFERENCE_ONLY","key":key,
                             "active_mods":owners,"reference_mods":refmods,"evidence":refs[:12]})

    keymap=collections.defaultdict(list)
    for wid,m in mods.items():
        for h in m["hotkey_tokens"]:
            if h.get("key"): keymap[h["key"]].append({"mod":wid,**h})
    for key,rows in keymap.items():
        owners=sorted(set(x["mod"] for x in rows))
        if len(owners)>1:
            findings.append({"severity":"WARN","kind":"EXPLICIT_HOTKEY_COLLISION","key":key,"mods":owners,"evidence":rows[:16]})

    high_risk_tags={
        "eventset":"events","randomevent":"events","scriptedevent":"events",
        "locationtype":"worldgen","locationtypechange":"worldgen","outpostgenerationparams":"worldgen",
        "wreck":"worldgen","wreckai":"worldgen",
        "mission":"missions","monstermission":"missions","salvagemission":"missions","outpostdestroymission":"missions",
        "job":"jobs","jobvariant":"jobs"
    }
    system_owners=collections.defaultdict(lambda:collections.defaultdict(list))
    for wid,m in mods.items():
        for d in m["definitions"]:
            cat=high_risk_tags.get(d["tag"])
            if cat: system_owners[cat][wid].append(d)
    for cat,owners_map in system_owners.items():
        owners=sorted(k for k,v in owners_map.items() if v)
        if len(owners)>1:
            evidence=[]
            for wid in owners:
                evidence.append({"mod":wid,"definition_count":len(owners_map[wid]),
                                 "override_count":sum(1 for x in owners_map[wid] if x["override"]),
                                 "sample":[x["raw_identifier"] for x in owners_map[wid][:8]]})
            findings.append({"severity":"WARN","kind":"SYSTEM_STACK_OVERLAP","key":cat,"mods":owners,"evidence":evidence})
    for key,rows in shims.items():
        owners=sorted(set(x["mod"] for x in rows))
        if len(rows)>1:
            findings.append({"severity":"ERROR","kind":"DUPLICATE_CSHARP_COMPAT_SHIM","key":key,"mods":owners,"evidence":rows[:12]})

    targetset=set(ids)
    dep_findings=[]; dep_edges=[]
    for wid,m in mods.items():
        for d in m["meta"].get("dependencies",[]):
            if str(d.get("isoptional","False")).lower()=="true": continue
            raw=(d.get("ids") or "").strip()
            deps=re.findall(r"(?<!\d)\d{9,10}(?!\d)",raw)
            for dep in deps:
                dep_edges.append({"owner":wid,"dependency":dep,"order":d.get("order","None")})
                if dep not in targetset:
                    dep_findings.append({"severity":"ERROR","kind":"MISSING_REQUIRED_DEPENDENCY","owner":wid,"dependency":dep,"order":d.get("order","None")})

    graph=collections.defaultdict(set)
    for e in dep_edges:
        if e["dependency"] in mods: graph[e["owner"]].add(e["dependency"])
    cycles=[]; state={}; stack=[]
    def dfs(v):
        state[v]=1; stack.append(v)
        for y in sorted(graph.get(v,())):
            if state.get(y,0)==0: dfs(y)
            elif state.get(y)==1:
                i=stack.index(y); cyc=stack[i:]+[y]
                key=tuple(cyc)
                if key not in cycles: cycles.append(key)
        stack.pop(); state[v]=2
    for v in sorted(mods):
        if state.get(v,0)==0: dfs(v)
    for cyc in cycles:
        dep_findings.append({"severity":"ERROR","kind":"REQUIRED_DEPENDENCY_CYCLE","key":" -> ".join(cyc),"mods":sorted(set(cyc))})
    findings.extend(dep_findings)

    # Compare current downloaded package metadata with the last accepted active snapshot.
    snapshot_path=pathlib.Path("projects/latest_unrestricted_cn_2026-12-07/profiles/ACTIVE_WORKSHOP_SNAPSHOT_WINDOWS_V2.json")
    matrix_path=pathlib.Path("global_compat/COMBINATION_MATRIX_V1.json")
    snapshot={}; bindings={}; binding_versions={}; binding_evidence={}
    if snapshot_path.exists():
        try: snapshot=json.loads(snapshot_path.read_text(encoding="utf-8")).get("mods",{})
        except Exception: snapshot={}
    if matrix_path.exists():
        try:
            matrix_cfg=json.loads(matrix_path.read_text(encoding="utf-8"))
            bindings=matrix_cfg.get("translation_bindings",{})
            binding_versions=matrix_cfg.get("translation_binding_versions",{})
            binding_evidence=matrix_cfg.get("translation_binding_evidence",{})
        except Exception:
            bindings={}; binding_versions={}; binding_evidence={}
    for wid,m in mods.items():
        old=snapshot.get(wid)
        if old:
            ov=str(old.get("modversion","")); nv=str(m["meta"].get("modversion",""))
            og=str(old.get("gameversion","")); ng=str(m["meta"].get("gameversion",""))
            if ov and nv and ov!=nv:
                findings.append({"severity":"WARN","kind":"SNAPSHOT_MODVERSION_DRIFT","key":wid,"mods":[wid],"old":ov,"new":nv})
            if og and ng and og!=ng:
                findings.append({"severity":"INFO","kind":"SNAPSHOT_GAMEVERSION_DRIFT","key":wid,"mods":[wid],"old":og,"new":ng})
        local_name=bindings.get(wid)
        if local_name:
            mm=re.search(r"(\d+(?:\.\d+){1,4})\s*$",local_name)
            nv=str(m["meta"].get("modversion",""))
            bound=str(binding_versions.get(wid) or (mm.group(1) if mm else ""))
            if bound and nv and bound!=nv:
                findings.append({"severity":"ERROR","kind":"TRANSLATION_BINDING_UNREVALIDATED_DRIFT","key":wid,"mods":[wid],
                                 "root_version":nv,"local_support":local_name,"bound_version":bound})
            ev=binding_evidence.get(wid)
            if ev:
                ep=pathlib.Path(ev)
                try:
                    ej=json.loads(ep.read_text(encoding="utf-8"))
                    if not ej.get("pass"):
                        findings.append({"severity":"ERROR","kind":"TRANSLATION_BINDING_EVIDENCE_FAILED","key":wid,"mods":[wid],"evidence_path":ev})
                except Exception as exc:
                    findings.append({"severity":"ERROR","kind":"TRANSLATION_BINDING_EVIDENCE_MISSING","key":wid,"mods":[wid],
                                     "evidence_path":ev,"error":repr(exc)})

    for wid,m in mods.items():
        if m["meta"].get("requiresfreshsave"):
            findings.append({
                "severity":"WARN","kind":"REQUIRES_FRESH_SAVE","key":wid,"mods":[wid],
                "name":m["meta"].get("name"),"gameversion":m["meta"].get("gameversion")
            })

    # High-signal package health used by route promotion.
    for wid,m in mods.items():
        if m["parse_errors"]:
            findings.append({"severity":"WARN","kind":"XML_PARSE_ERRORS","key":wid,"mods":[wid],"count":len(m["parse_errors"]),"evidence":m["parse_errors"][:8]})
        # A registered Chinese text path missing from package is a concrete localization blocker.
        fl=(root/wid/"filelist.xml")
        if fl.exists():
            txt=fl.read_text(errors="ignore")
            for path in re.findall(r'file\s*=\s*["\']([^"\']*(?:chinese|simplified)[^"\']*)["\']',txt,re.I):
                p=(root/wid/path.replace("%ModDir%/","").replace("%ModDir%\\",""))
                if not p.exists():
                    findings.append({"severity":"WARN","kind":"MISSING_REGISTERED_CN_FILE","key":path,"mods":[wid]})

    local_packages=discover_local_packages()
    profile_order={}
    for pstr in a.profiles:
        pp=pathlib.Path(pstr)
        if not pp.exists():
            findings.append({"severity":"ERROR","kind":"PROFILE_FILE_MISSING","key":pstr,"mods":[]})
            continue
        audit=audit_profile_order(pp,mods,local_packages)
        profile_order[pstr]=audit
        findings.extend(audit["findings"])

    # Reuse route-owned decompile/behavior evidence for binary or indirect patch surfaces
    # that cannot be recovered from Workshop source text alone.
    assertion_path=pathlib.Path("global_compat/EXTERNAL_PATCH_ASSERTIONS_V1.json")
    external_assertions=[]
    if assertion_path.exists():
        try:
            external_assertions=json.loads(assertion_path.read_text(encoding="utf-8")).get("assertions",[])
        except Exception as exc:
            findings.append({"severity":"ERROR","kind":"EXTERNAL_ASSERTION_FILE_INVALID","key":str(assertion_path),"mods":[],"error":repr(exc)})
    downloaded=set(mods)
    for arow in external_assertions:
        amods=[str(x) for x in arow.get("mods",[])]
        if not amods or not set(amods).issubset(downloaded):
            continue
        coenabled=[]
        for pstr,audit in profile_order.items():
            pids={str(e.get("id")) for e in audit.get("entries",[]) if e.get("id")}
            if set(amods).issubset(pids):
                coenabled.append(pstr)
        active=bool(coenabled)
        findings.append({
            "severity":arow.get("severity","WARN") if active else "INFO",
            "kind":"EXTERNAL_"+arow.get("kind","PATCH_ASSERTION") if active else "EXTERNAL_ASSERTION_NOT_COENABLED",
            "key":arow.get("target",""),
            "mods":amods,
            "relationship":arow.get("relationship",""),
            "coenabled_profiles":coenabled,
            "evidence":arow.get("evidence",[])
        })

    summary=collections.Counter(x["severity"] for x in findings)
    report={"schema":1,"generated_utc":now(),"source_commit":os.environ.get("GITHUB_SHA",""),"targets":ids,"downloaded":sorted(mods),"missing_downloads":missing,
            "mods":mods,"dependency_edges":dep_edges,"dependency_cycles":[list(x) for x in cycles],"profile_order":profile_order,"findings":findings,"summary":dict(summary)}
    report["pass"]=not missing and summary["ERROR"]==0
    (outdir/"CROSSROUTE_CONTENT_AUDIT_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")

    with (outdir/"FINDINGS_V1.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["severity","kind","key","mods","detail"])
        w.writeheader()
        for x in findings:
            w.writerow({"severity":x["severity"],"kind":x["kind"],"key":x.get("key",""),"mods":";".join(x.get("mods",[])),
                        "detail":json.dumps({k:v for k,v in x.items() if k not in {"severity","kind","key","mods"}},ensure_ascii=False)})
    print(json.dumps({"pass":report["pass"],"targets":len(ids),"downloaded":len(mods),"missing":missing,"summary":dict(summary)},ensure_ascii=False,indent=2))
    raise SystemExit(0 if report["pass"] else 2)

if __name__=="__main__": main()
