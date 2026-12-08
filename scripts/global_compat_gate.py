#!/usr/bin/env python3
import argparse, collections, csv, datetime, fnmatch, hashlib, io, json, pathlib, re, subprocess, xml.etree.ElementTree as ET

ROOT=pathlib.Path(__file__).resolve().parents[1]
CFG_PATH=ROOT/"global_compat"/"COMBINATION_MATRIX_V1.json"

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def tn(tag):
    return str(tag).split("}")[-1]

def git(*args, check=True):
    p=subprocess.run(["git",*args],cwd=ROOT,text=True,encoding="utf-8",errors="replace",stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if check and p.returncode:
        raise RuntimeError("git "+" ".join(args)+" failed: "+p.stderr[-2000:])
    return p.stdout


def semantic_profile_sha256(path):
    root=ET.parse(path).getroot()
    payload={
        "root":{"tag":tn(root.tag),"attrs":sorted(root.attrib.items())},
        "entries":[{"tag":tn(e.tag),"attrs":sorted(e.attrib.items())} for e in list(root)]
    }
    raw=json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()

def entry_key(e):
    t=tn(e.tag)
    if t=="Vanilla": return "V:Vanilla"
    if t=="Workshop": return "W:"+e.attrib.get("id","")
    if t=="Local": return "L:"+e.attrib.get("name","")
    return None

def parse_profile(path):
    root=ET.parse(path).getroot()
    seq=[]; meta={}
    for e in list(root):
        k=entry_key(e)
        if not k: continue
        seq.append(k)
        meta.setdefault(k,{"tag":tn(e.tag),"attrs":dict(e.attrib)})
    return seq,meta

def topo_merge(sequences):
    graph=collections.defaultdict(set); indeg=collections.Counter(); rank={}; n=0
    for seq in sequences:
        for x in seq:
            if x not in rank: rank[x]=n; n+=1
            indeg.setdefault(x,0)
        for a,b in zip(seq,seq[1:]):
            if b not in graph[a]:
                graph[a].add(b); indeg[b]+=1
    ready=sorted((x for x in indeg if indeg[x]==0),key=lambda x:rank[x])
    out=[]
    while ready:
        x=ready.pop(0); out.append(x)
        for y in sorted(graph[x],key=lambda z:rank[z]):
            indeg[y]-=1
            if indeg[y]==0:
                ready.append(y); ready.sort(key=lambda z:rank[z])
    if len(out)!=len(indeg):
        stuck=sorted((x for x,d in indeg.items() if d>0),key=lambda x:rank[x])
        raise ValueError("ORDER_CONSTRAINT_CYCLE:"+",".join(stuck))
    return out


def _repo_local_package_meta():
    by_name={}
    for root in (ROOT/"projects/latest_unrestricted_cn_2026-12-07/local_support", ROOT/"global_compat/generated_support"):
        if not root.exists(): continue
        for fl in root.glob("*/filelist.xml"):
            try:
                r=ET.parse(fl).getroot()
                name=r.attrib.get("name","").strip()
                deps=[dict(e.attrib) for e in r.iter() if tn(e.tag).lower()=="dependency"]
                if name: by_name[name.lower()]={"name":name,"dependencies":deps,"path":str(fl.relative_to(ROOT))}
            except Exception:
                pass
    return by_name

def _last_workshop_dependency_meta():
    p=ROOT/"global_compat/content_results/CROSSROUTE_CONTENT_AUDIT_V1.json"
    if not p.exists(): return {}
    try:
        j=json.loads(p.read_text(encoding="utf-8"))
        return {wid:(m.get("meta") or {}).get("dependencies",[]) for wid,m in j.get("mods",{}).items()}
    except Exception:
        return {}

def stable_apply_dependency_order(order,allmeta):
    """Match Barotrauma's dependency-index constraints while preserving prior order as the tie-break."""
    rank={k:i for i,k in enumerate(order)}
    local_meta=_repo_local_package_meta()
    workshop_deps=_last_workshop_dependency_meta()
    name_to_key={}
    id_to_key={}
    for k in order:
        m=allmeta.get(k,{})
        attrs=m.get("attrs",{})
        name=(attrs.get("name") or "").strip()
        if name: name_to_key[name.lower()]=k
        if k.startswith("W:"): id_to_key[k[2:]]=k
        if k.startswith("L:"): name_to_key[k[2:].lower()]=k

    edges=collections.defaultdict(set); indeg={k:0 for k in order}; evidence=[]
    def split_names(raw):
        return [x.strip() for x in re.split(r"[,;]",raw or "") if x.strip()]
    for owner in order:
        deps=[]
        if owner.startswith("L:"):
            deps=local_meta.get(owner[2:].lower(),{}).get("dependencies",[])
        elif owner.startswith("W:"):
            deps=workshop_deps.get(owner[2:],[])
        for dep in deps:
            target=None; resolved_by=None
            for dep_id in re.findall(r"(?<!\d)\d{9,10}(?!\d)",dep.get("ids","") or ""):
                if dep_id in id_to_key:
                    target=id_to_key[dep_id]; resolved_by="id:"+dep_id; break
            if target is None:
                for dep_name in split_names(dep.get("names","")):
                    if dep_name.lower() in name_to_key:
                        target=name_to_key[dep_name.lower()]; resolved_by="name:"+dep_name; break
            if target is None or target==owner: continue
            rel=(dep.get("order") or "None").strip().lower()
            if rel=="below":
                before,after=target,owner
            elif rel=="above":
                before,after=owner,target
            else:
                continue
            if after not in edges[before]:
                edges[before].add(after); indeg[after]+=1
                evidence.append({"owner":owner,"dependency":target,"order":dep.get("order","None"),"resolved_by":resolved_by})

    ready=sorted((k for k,d in indeg.items() if d==0),key=lambda k:rank[k])
    out=[]
    while ready:
        x=ready.pop(0); out.append(x)
        for y in sorted(edges.get(x,()),key=lambda k:rank[k]):
            indeg[y]-=1
            if indeg[y]==0:
                ready.append(y); ready.sort(key=lambda k:rank[k])
    if len(out)!=len(order):
        stuck=[k for k in order if indeg[k]>0]
        raise ValueError("DEPENDENCY_ORDER_CYCLE:"+",".join(stuck))
    adjustments=[{"package":k,"from":rank[k],"to":i} for i,k in enumerate(out) if rank[k]!=i]
    return out,evidence,adjustments

def branch_inventory(cfg):
    base=cfg["base_branch"]; ignored=set(cfg.get("route_branch_ignore",[]))
    refs=git("for-each-ref","--format=%(refname:short)","refs/remotes/origin/").splitlines()
    branches=[]
    for ref in refs:
        if ref=="origin/HEAD": continue
        name=ref[7:] if ref.startswith("origin/") else ref
        if name in ignored: continue
        ahead=int((git("rev-list","--count",f"origin/{base}..{ref}",check=False).strip() or "0"))
        behind=int((git("rev-list","--count",f"{ref}..origin/{base}",check=False).strip() or "0"))
        if ahead and behind: relation="DIVERGED"
        elif ahead: relation="CLEAN_AHEAD"
        elif behind: relation="STALE_BEHIND"
        else: relation="IDENTICAL"
        changed=git("diff","--name-only",f"origin/{base}...{ref}",check=False).splitlines() if ahead else []
        status_counts=collections.Counter(); candidate_ids=set(); observed_ids=set(); evidence=[]

        def authoritative_path(path):
            low=path.lower(); name=pathlib.Path(path).name.lower()
            if low.startswith(".github/") or low.startswith("scripts/"):
                return False
            if any(x in low for x in ("/data/","/cloud_static","/results/","/workshop_snapshot","/browse_snapshot")):
                return False
            if "localization_closure" in low or name=="external_targets.csv":
                return False
            if pathlib.Path(path).suffix.lower() not in {".md",".csv",".json",".xml",".txt"}:
                return False
            explicit=bool(re.search(r"(candidate|recommend|rank|profile|status|summary|decision|matrix|player_subs|route_matrix)",name))
            small_readme=(name=="readme.md" and len(text)<120000)
            return explicit or small_readme


        for path in changed[:500]:
            low=path.lower()
            if pathlib.Path(path).suffix.lower() not in {".md",".csv",".json",".xml",".txt",".yml",".yaml",".py",".ps1"}:
                continue
            text=git("show",f"{ref}:{path}",check=False)
            if not text or len(text)>900000: continue
            found=set(re.findall(r"(?<!\d)(\d{9,10})(?!\d)",text))
            observed_ids.update(found)
            if not authoritative_path(path):
                continue
            if name.startswith("integration/"):
                # Aggregation branches intentionally carry other routes' artifacts; inventory them
                # but never double-count their copied decisions as independent promotion authority.
                continue

            selected_ids=set(); selected_statuses=[]
            suffix=pathlib.Path(path).suffix.lower()
            if suffix==".csv":
                try:
                    rows=list(csv.DictReader(io.StringIO(text.lstrip("\ufeff"))))
                    if rows:
                        keys={k.lower():k for k in rows[0].keys() if k}
                        idkey=next((keys[x] for x in ("workshopid","workshop_id","steamworkshopid","steam_workshop_id") if x in keys),None)
                        skeys=[keys[x] for x in ("decision","disposition","initialtier","recommendation","finalbucket","state","tier","status") if x in keys]
                        for row in rows:
                            status=" ".join(str(row.get(k,"")) for k in skeys)
                            m=re.search(r"\b(MAIN(?:_[A-Z_]+)?|OPTIONAL(?:_[A-Z_]+)?|EXPERIMENTAL(?:_[A-Z_]+)?|HOLD(?:_[A-Z_]+)?)\b",status,re.I)
                            if not m: continue
                            st=m.group(1).upper(); selected_statuses.append(st)
                            if idkey:
                                wid=str(row.get(idkey,"")).strip()
                                if re.fullmatch(r"\d{9,10}",wid): selected_ids.add(wid)
                except Exception:
                    pass
            elif suffix==".md":
                for line in text.splitlines():
                    m=re.search(r"\b(MAIN(?:_[A-Z_]+)?|OPTIONAL(?:_[A-Z_]+)?|EXPERIMENTAL(?:_[A-Z_]+)?|HOLD(?:_[A-Z_]+)?)\b",line,re.I)
                    if not m: continue
                    selected_statuses.append(m.group(1).upper())
                    selected_ids.update(re.findall(r"(?<!\d)(\d{9,10})(?!\d)",line))
            elif suffix==".json":
                # JSON summaries are evidence, not candidate promotion authority unless they carry explicit
                # status tokens near an ID; avoid treating large snapshots as decisions.
                for m in re.finditer(r'.{0,180}\b(MAIN(?:_[A-Z_]+)?|OPTIONAL(?:_[A-Z_]+)?|EXPERIMENTAL(?:_[A-Z_]+)?|HOLD(?:_[A-Z_]+)?)\b.{0,180}',text,re.I|re.S):
                    frag=m.group(0); selected_statuses.append(m.group(1).upper())
                    selected_ids.update(re.findall(r"(?<!\d)(\d{9,10})(?!\d)",frag))

            for st in selected_statuses:
                status_counts[st.split("_",1)[0]]+=1
            candidate_ids.update(selected_ids)
            if selected_statuses or selected_ids:
                evidence.append({"path":path,"statuses":sorted(set(selected_statuses)),"workshop_ids":sorted(selected_ids)[:120]})

        branches.append({
            "branch":name,"ref":ref,"relation_to_base":relation,
            "ahead_of_base":ahead,"behind_base":behind,"changed_files":len(changed),
            "status_mentions":dict(status_counts),
            "candidate_workshop_ids":sorted(candidate_ids),
            "observed_workshop_ids":sorted(observed_ids),
            "workshop_ids":sorted(candidate_ids),
            "evidence_files":evidence[:100]
        })
    return sorted(branches,key=lambda x:x["branch"])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",default="global_compat/results")
    ap.add_argument("--generate-only",action="store_true")
    args=ap.parse_args()
    cfg=json.loads(CFG_PATH.read_text(encoding="utf-8"))
    base=ROOT/cfg["base_dir"]
    idx=json.loads((base/cfg["profile_index"]).read_text(encoding="utf-8"))
    profiles={x["Key"]:x for x in idx["profiles"]}
    generated=ROOT/"global_compat"/"generated"; generated.mkdir(parents=True,exist_ok=True)
    outdir=ROOT/args.out; outdir.mkdir(parents=True,exist_ok=True)

    combos={}; failures=[]
    def build(name,sources,additions=None,generated_locals=None):
        seqs=[]; allmeta={}; source_paths=[]; additions=additions or []; generated_locals=generated_locals or []
        for key in sources:
            if key not in profiles: raise KeyError("UNKNOWN_PROFILE:"+key)
            p=base/profiles[key]["Profile"]
            seq,meta=parse_profile(p); seqs.append(seq); source_paths.append(str(p.relative_to(ROOT)))
            for k,v in meta.items(): allmeta.setdefault(k,v)
        order=topo_merge(seqs)
        replacements=cfg.get("local_replacements",{})
        if replacements:
            neworder=[]
            for k in order:
                if k.startswith("L:") and k[2:] in replacements:
                    newname=replacements[k[2:]]; nk="L:"+newname
                    allmeta[nk]={"tag":"Local","attrs":{"name":newname}}
                    if nk not in neworder: neworder.append(nk)
                elif k not in neworder:
                    neworder.append(k)
            order=neworder
        for add in additions:
            wid=str(add["id"]); k="W:"+wid
            if k not in allmeta:
                allmeta[k]={"tag":"Workshop","attrs":{"id":wid,"name":add.get("name",wid)}}
                order.append(k)
        for local_add in generated_locals:
            name_local=str(local_add["name"]); k="L:"+name_local
            if k not in allmeta:
                allmeta[k]={"tag":"Local","attrs":{"name":name_local}}
                order.append(k)
        for support in cfg.get("auto_local_support",[]):
            root_key="W:"+str(support["root_id"])
            local_key="L:"+support["name"]
            if root_key in order and local_key not in order:
                allmeta[local_key]={"tag":"Local","attrs":{"name":support["name"]}}
                order.append(local_key)

        # Explicit translation_bindings are authoritative over stale support inherited
        # from historical source profiles. Replace only local packages that declare a
        # dependency on the same Workshop root; never remove unrelated/local gameplay mods.
        local_repo_meta=_repo_local_package_meta()
        for root_id,desired_name in cfg.get("translation_bindings",{}).items():
            root_key="W:"+str(root_id)
            if root_key not in order:
                continue
            desired_meta=local_repo_meta.get(str(desired_name).lower())
            if not desired_meta:
                continue
            stale=[]
            for k in list(order):
                if not k.startswith("L:") or k=="L:"+str(desired_name):
                    continue
                pm=local_repo_meta.get(k[2:].lower(),{})
                deps=pm.get("dependencies",[])
                dep_ids=set()
                for dep in deps:
                    dep_ids.update(re.findall(r"(?<!\\d)\\d{9,10}(?!\\d)",dep.get("ids","") or ""))
                if str(root_id) in dep_ids:
                    stale.append(k)
            for k in stale:
                order.remove(k)
            desired_key="L:"+str(desired_name)
            if desired_key not in order:
                allmeta[desired_key]={"tag":"Local","attrs":{"name":str(desired_name)}}
                order.append(desired_key)

        order,dependency_order_edges,dependency_order_adjustments=stable_apply_dependency_order(order,allmeta)
        root=ET.Element("mods",{"name":"QYZ Global Compat "+name})
        for k in order:
            m=allmeta[k]; ET.SubElement(root,m["tag"],m["attrs"])
        tree=ET.ElementTree(root); ET.indent(tree,space="  ")
        fn=re.sub(r"[^A-Za-z0-9_.-]+","_",name)+".xml"
        tree.write(generated/fn,encoding="utf-8",xml_declaration=True)
        ids=[k[2:] for k in order if k.startswith("W:")]
        locals_=[k[2:] for k in order if k.startswith("L:")]
        hard=[]; warns=[]; s=set(ids)
        for a,b,why in cfg.get("forbidden_pairs",[]):
            if a in s and b in s: hard.append({"kind":"FORBIDDEN_PAIR","ids":[a,b],"reason":why})
        for a,why in cfg.get("forbidden_singletons",[]):
            if a in s: hard.append({"kind":"FORBIDDEN_SINGLETON","ids":[a],"reason":why})
        for a,b,why in cfg.get("warning_pairs",[]):
            if a in s and b in s: warns.append({"kind":"WARNING_PAIR","ids":[a,b],"reason":why})
        return {
            "name":name,"sources":sources,"workshop_additions":additions,"source_paths":source_paths,"generated_profile":str((generated/fn).relative_to(ROOT)),
            "entry_count":len(order),"workshop_count":len(ids),"local_count":len(locals_),
            "workshop_ids":ids,"local_packages":locals_,"dependency_order_edges":dependency_order_edges,
            "dependency_order_adjustments":dependency_order_adjustments,
            "hard_findings":hard,"warnings":warns,"pass":not hard
        }

    for name,spec in cfg["combinations"].items():
        try:
            if "sources" in spec:
                combos[name]=build(name,spec["sources"],spec.get("workshop_additions",[]),spec.get("generated_local_additions",[]))
            else:
                variants={}
                for vn,vspec in spec.get("variants",{}).items():
                    if isinstance(vspec,dict):
                        sources=vspec.get("sources",[])
                        additions=vspec.get("workshop_additions",[])
                        vr=build(name+"__"+vn,sources,additions)
                        vr["known_blockers"]=list(vspec.get("known_blockers",[]) or [])
                        variants[vn]=vr
                    else:
                        variants[vn]=build(name+"__"+vn,vspec)
                combos[name]={"name":name,"variants":variants,"pass":all(x["pass"] for x in variants.values())}
        except Exception as e:
            failures.append({"combination":name,"error":repr(e)})
            combos[name]={"name":name,"pass":False,"error":repr(e)}

    if args.generate_only:
        print(json.dumps({"generated_profiles":[
            rec.get("generated_profile") for rec in combos.values() if "variants" not in rec
        ] + [
            vr.get("generated_profile") for rec in combos.values() if "variants" in rec for vr in rec.get("variants",{}).values()
        ]},ensure_ascii=False,indent=2))
        return 0

    inventory=branch_inventory(cfg)
    fleet=next((x for x in inventory if x["branch"].startswith("fleet/")),None)
    gaps=[]
    configured_blockers={}
    for cname,spec in cfg.get("combinations",{}).items():
        blockers=list(spec.get("known_blockers",[]) or [])
        if blockers:
            configured_blockers[cname]=blockers
            for blocker in blockers:
                gaps.append({"kind":"CONFIGURED_COMBINATION_BLOCKER","combination":cname,**blocker})
    published_names={b["branch"] for b in inventory}
    route_publication={}
    for route,patterns in cfg.get("expected_route_branches",{}).items():
        matches=sorted(name for name in published_names if any(fnmatch.fnmatch(name,p) for p in patterns))
        route_publication[route]=matches
        if not matches:
            gaps.append({"kind":"ROUTE_BRANCH_NOT_PUBLISHED","route":route,"patterns":patterns})

    for b in inventory:
        if b["relation_to_base"]=="DIVERGED":
            gaps.append({"kind":"ROUTE_BRANCH_DIVERGED","branch":b["branch"],"ahead":b["ahead_of_base"],"behind":b["behind_base"],"detail":"do not merge blindly; rebase/cherry-pick route-owned commits onto current baseline"})
        elif b["relation_to_base"]=="STALE_BEHIND":
            gaps.append({"kind":"ROUTE_BRANCH_STALE","branch":b["branch"],"behind":b["behind_base"]})
    if fleet and fleet["ahead_of_base"]==0:
        gaps.append({"kind":"ROUTE_NOT_PUBLISHED","route":"FLEET","branch":fleet["branch"],"detail":"branch exists but is still identical to base"})
    runtime_path=base/"windows_runtime_v4"/"RESULT.json"
    runtime=json.loads(runtime_path.read_text(encoding="utf-8")) if runtime_path.exists() else {}
    accepted=set(runtime.get("profiles",{}))
    for key in profiles:
        if key not in accepted and key not in {"BETTER_HEALTH_UI","BAROTRAUMA_3D"}:
            gaps.append({"kind":"NO_STRICT_WINDOWS_RUNTIME","profile":key})

    current_profile_hashes={}
    for name,rec in combos.items():
        if "variants" in rec: continue
        pp=ROOT/rec["generated_profile"]
        if pp.exists(): current_profile_hashes[name]=semantic_profile_sha256(pp)

    composed_runtime_path=ROOT/"global_compat"/"runtime_results"/"RESULT.json"
    composed_runtime=json.loads(composed_runtime_path.read_text(encoding="utf-8")) if composed_runtime_path.exists() else {}
    runtime_records={(x.get("profile"),x.get("kind")):x for x in composed_runtime.get("records",[]) if x.get("profile") and x.get("kind")}
    for name in ("FULL","COMBAT","FLEET"):
        expected_hash=current_profile_hashes.get(name)
        wr=runtime_records.get((name,"windows"))
        rr=runtime_records.get((name,"round_start"))
        if not wr:
            gaps.append({"kind":"NO_WINDOWS_RUNTIME","combination":name})
        elif not wr.get("pass"):
            gaps.append({"kind":"WINDOWS_RUNTIME_FAILED","combination":name})
        elif not expected_hash or wr.get("profile_sha256")!=expected_hash:
            gaps.append({"kind":"STALE_WINDOWS_RUNTIME","combination":name,"expected_profile_sha256":expected_hash,"evidence_profile_sha256":wr.get("profile_sha256")})
        if not rr:
            gaps.append({"kind":"NO_ROUND_START_RUNTIME","combination":name})
        elif not rr.get("pass"):
            gaps.append({"kind":"ROUND_START_FAILED","combination":name})
        elif not expected_hash or rr.get("profile_sha256")!=expected_hash:
            gaps.append({"kind":"STALE_ROUND_START_RUNTIME","combination":name,"expected_profile_sha256":expected_hash,"evidence_profile_sha256":rr.get("profile_sha256")})

    content_path=ROOT/"global_compat"/"content_results"/"CROSSROUTE_CONTENT_AUDIT_V1.json"
    content_audit=json.loads(content_path.read_text(encoding="utf-8")) if content_path.exists() else {}
    content_profile_order=content_audit.get("profile_order",{})
    for name in ("FULL","COMBAT","FLEET"):
        pkey="global_compat/generated/"+name+".xml"
        audit_rec=content_profile_order.get(pkey)
        expected_hash=current_profile_hashes.get(name)
        if not audit_rec:
            gaps.append({"kind":"NO_CONTENT_PROFILE_ORDER_AUDIT","combination":name})
        elif audit_rec.get("profile_sha256")!=expected_hash:
            gaps.append({"kind":"STALE_CONTENT_PROFILE_ORDER_AUDIT","combination":name,
                         "expected_profile_sha256":expected_hash,"evidence_profile_sha256":audit_rec.get("profile_sha256")})
    hard_content=[x for x in content_audit.get("findings",[]) if x.get("severity")=="ERROR"]
    combo_ids={}
    for name,rec in combos.items():
        if "variants" not in rec:
            combo_ids[name]=set(rec.get("workshop_ids",[]))
    content_blockers=[]
    for finding in hard_content:
        ids=set(finding.get("mods",[]))
        key=str(finding.get("key",""))
        if re.fullmatch(r"\d{9,10}",key): ids.add(key)
        affected=sorted(name for name,mids in combo_ids.items() if ids & mids)
        item=dict(finding); item["affected_combinations"]=affected
        content_blockers.append(item)
        if affected:
            gaps.append({"kind":"CONTENT_AUDIT_BLOCKER","finding":finding.get("kind"),"mods":sorted(ids),"affected_combinations":affected})

    fleet_runtime_path=ROOT/"global_compat"/"fleet_runtime"/"RESULT.json"
    fleet_runtime=json.loads(fleet_runtime_path.read_text(encoding="utf-8")) if fleet_runtime_path.exists() else {}
    fleet_expected=list(cfg.get("combinations",{}).get("FLEET",{}).get("fleet_sub_probes",[]) or [])
    fleet_hash=current_profile_hashes.get("FLEET")
    fleet_records={x.get("submarine"):x for x in fleet_runtime.get("results",[]) if x.get("submarine")}
    fleet_runtime_ready=bool(
        fleet_expected and fleet_runtime.get("profile_sha256")==fleet_hash
        and all(name in fleet_records and fleet_records[name].get("pass") for name in fleet_expected)
    )

    candidate_runtime_path=ROOT/"global_compat"/"candidate_runtime"/"RESULT.json"
    candidate_runtime=json.loads(candidate_runtime_path.read_text(encoding="utf-8")) if candidate_runtime_path.exists() else {}
    candidate_records={x.get("variant"):x for x in candidate_runtime.get("results",[]) if x.get("variant")}

    evidence={"current_profile_hashes":current_profile_hashes,"configured_blockers":configured_blockers,"route_publication":route_publication,"baseline_windows_runtime":runtime,"composed_runtime":composed_runtime,"candidate_runtime":candidate_runtime,"fleet_runtime":fleet_runtime,"fleet_runtime_ready":fleet_runtime_ready,
              "content_audit_generated_utc":content_audit.get("generated_utc"),"content_blockers":content_blockers}

    promotion={}
    for name,rec in combos.items():
        if "variants" in rec:
            variant_states={}
            for vn,vr in rec.get("variants",{}).items():
                pp=ROOT/vr.get("generated_profile","")
                ph=semantic_profile_sha256(pp) if pp.exists() else None
                cr=candidate_records.get(vn)
                if cr and cr.get("profile_sha256")==ph:
                    runtime_status="PASS" if cr.get("pass") else "FAIL"
                elif cr:
                    runtime_status="STALE"
                else:
                    runtime_status="NOT_TESTED"
                blockers=vr.get("known_blockers",[])
                if vr.get("pass",False) and runtime_status=="PASS" and not blockers:
                    state="PROMOTABLE"
                elif vr.get("pass",False) and runtime_status=="PASS":
                    state="RUNTIME_PASS_GATED"
                else:
                    state="EXPERIMENTAL"
                variant_states[vn]={
                    "state":state,"static_pass":vr.get("pass",False),"runtime_status":runtime_status,
                    "profile_sha256":ph,"sources":vr.get("sources",[]),
                    "workshop_additions":vr.get("workshop_additions",[]),
                    "known_blockers":blockers,"generated_profile":vr.get("generated_profile")
                }
            promotion[name]={"state":"ISOLATED_EXPERIMENTAL","variants":variant_states}
            continue
        reasons=[]
        if not rec.get("pass",False): reasons.append("STATIC_FAIL")
        if name=="CORE":
            windows_ok=("NEUTRAL" in accepted); round_ok=True
            if not windows_ok: reasons.append("BASELINE_WINDOWS_EVIDENCE_MISSING")
        else:
            wr=runtime_records.get((name,"windows")); rr=runtime_records.get((name,"round_start"))
            expected_hash=current_profile_hashes.get(name)
            windows_ok=bool(wr and wr.get("pass") and expected_hash and wr.get("profile_sha256")==expected_hash)
            round_ok=bool(rr and rr.get("pass") and expected_hash and rr.get("profile_sha256")==expected_hash)
            if not windows_ok: reasons.append("WINDOWS_RUNTIME_NOT_PASSING_OR_STALE")
            if not round_ok: reasons.append("ROUND_START_NOT_PASSING_OR_STALE")
        blockers=[x for x in content_blockers if name in x.get("affected_combinations",[])]
        known_blockers=configured_blockers.get(name,[])
        content_order=content_profile_order.get("global_compat/generated/"+name+".xml")
        content_fresh=bool(content_order and content_order.get("profile_sha256")==current_profile_hashes.get(name))
        if blockers: reasons.append("CONTENT_BLOCKER")
        if known_blockers: reasons.append("KNOWN_ROUTE_BLOCKER")
        if name=="FLEET" and not fleet_runtime_ready: reasons.append("FLEET_VESSEL_ROUND_PROBES_MISSING_OR_STALE")
        if name in ("FULL","COMBAT","FLEET") and not content_fresh: reasons.append("CONTENT_ORDER_AUDIT_MISSING_OR_STALE")
        promotion[name]={
            "state":"READY" if not reasons else "BLOCKED",
            "static_pass":rec.get("pass",False),"windows_runtime_pass":windows_ok,
            "round_start_pass":round_ok,"content_blockers":blockers,
            "known_blockers":known_blockers,"reasons":reasons
        }

    report={"schema":1,"generated_utc":now(),"base_branch":cfg["base_branch"],"combinations":combos,
            "promotion":promotion,"route_branches":inventory,"gaps":gaps,"build_failures":failures,"evidence":evidence}
    report["pass"]=not failures and all(v.get("pass",False) for v in combos.values())
    (outdir/"GLOBAL_STATIC_AUDIT_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    (outdir/"ROUTE_BRANCH_INVENTORY_V1.json").write_text(json.dumps({"generated_utc":report["generated_utc"],"branches":inventory},ensure_ascii=False,indent=2),encoding="utf-8")

    lines=["# Global compatibility static audit v1","",f"Generated: {report['generated_utc']}","",
           f"Overall static gate: **{'PASS' if report['pass'] else 'FAIL'}**","","## Combination matrix",""]
    for name,rec in combos.items():
        if "variants" in rec:
            lines.append("- **"+name+"**: "+", ".join(k+"="+("PASS" if v["pass"] else "FAIL") for k,v in rec["variants"].items()))
        else:
            lines.append("- **"+name+"**: "+("PASS" if rec.get("pass") else "FAIL")+"; "+str(rec.get("workshop_count",0))+" Workshop + "+str(rec.get("local_count",0))+" local packages; sources="+",".join(rec.get("sources",[])))
    lines += ["","## Promotion state",""]
    for name,p in promotion.items():
        if p.get("state")=="ISOLATED_EXPERIMENTAL":
            lines.append("- **"+name+"**: ISOLATED_EXPERIMENTAL")
        else:
            lines.append("- **"+name+"**: "+p["state"]+"; reasons="+(",".join(p.get("reasons",[])) or "none"))
    lines += ["","## Route branch intake",""]
    if inventory:
        for b in inventory:
            lines.append("- "+b["branch"]+": ahead="+str(b["ahead_of_base"])+", changed_files="+str(b["changed_files"])+", candidate_ids="+str(len(b["workshop_ids"]))+", statuses="+json.dumps(b["status_mentions"],ensure_ascii=False))
    else:
        lines.append("- No route branches discovered beyond ignored baseline branches.")
    lines += ["","## Open adversarial gates",""]
    for g in gaps: lines.append("- "+json.dumps(g,ensure_ascii=False))
    (outdir/"GLOBAL_STATIC_AUDIT_V1.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps({"pass":report["pass"],"combinations":{k:v.get("pass") for k,v in combos.items()},"route_branches":len(inventory),"gaps":gaps},ensure_ascii=False,indent=2))
    return 0 if report["pass"] else 2

if __name__=="__main__":
    raise SystemExit(main())
