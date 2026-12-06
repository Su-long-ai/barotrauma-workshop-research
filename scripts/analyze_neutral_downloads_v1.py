import csv, json, pathlib, sys, os, re, datetime, collections, xml.etree.ElementTree as ET

APPID="602960"
TARGET="1.15.34.1"
IDS=[
"3073925793","3736991687","2559634234","3848036735","3621263586","3623124595",
"2811300302","3783463427","3702794488","2518816103","3218219821","2772926011",
"2389600483","2544952900","2764968387","2852411866"
]
PAIRINGS={
"Barotraumatic":{"root":"2518816103","patch":"3073925793"},
"Enhanced Armaments":{"root":"2764968387","patch":"3736991687"},
}
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
rootdir=steamlib/"steamapps"/"workshop"/"content"/APPID
repo_root=pathlib.Path(__file__).resolve().parents[1]
out=repo_root/"projects"/"latest_unrestricted_cn_2026-12-07"/"cloud_static_v1"
out.mkdir(parents=True,exist_ok=True)

def norm_tag(tag):
    return tag.split("}")[-1] if isinstance(tag,str) else str(tag)

def safe_parse(path):
    try:
        if path.stat().st_size>25*1024*1024:return None,"too_large"
        return ET.parse(path), ""
    except Exception as e:
        return None,repr(e)

def resolve_mod_path(moddir,s):
    s=(s or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return moddir/pathlib.PurePosixPath(s)

def lang_kind(root):
    attrs={k.lower():v for k,v in root.attrib.items()}
    val=" ".join(str(v) for k,v in attrs.items() if k in ("language","translatedname","name")).lower()
    if any(x in val for x in ("simplifiedchinese","simplified chinese","schinese","简体","chinese (simplified)")):
        return "zh-Hans"
    if "english" in val:return "en"
    if "chinese" in val:return "zh"
    return val[:80] or "unknown"

mods={}
identifier_occ=collections.defaultdict(list)

# Only treat identifier= on actual prefab/definition elements as collision candidates.
# Reference elements such as RequiredSkill/RequiredItem also use identifier= and are not definitions.
DEFINITION_TAGS={
 "affliction","afflictionprefab","characterprefab","humanprefab",
 "missionprefab","eventprefab","eventset","job","talent","talenttree",
 "faction","locationtype","structure","itemassembly","levelobjectprefab","upgradeprefab",
 "wreck","beaconstation","outpostmodule","npcset","mapcreature"
}
DEFINITION_PARENTS={
 "items","itemprefabs","afflictions","characters","characterprefabs","missions","missionprefabs",
 "events","eventprefabs","eventsets","jobs","talents","talenttrees","factions","locationtypes","structures",
 "itemassemblies","levelobjects","upgrades","npcsets","override","overrides"
}
FILETYPE_DEFINITION_TAGS={
 "item":{"item"},
 "affliction":{"affliction","afflictionprefab"},
 "character":{"character","characterprefab"},
 "mission":{"mission","missionprefab"},
 "eventset":{"eventset","eventprefab"},
 "job":{"job"},
 "talent":{"talent"},
 "talenttree":{"talenttree"},
 "faction":{"faction"},
 "structure":{"structure"},
 "itemassembly":{"itemassembly"},
 "levelobjectprefab":{"levelobjectprefab"},
 "upgrade":{"upgradeprefab"},
 "upgrademodule":{"upgradeprefab"},
 "npcset":{"npcset"},
}

for wid in IDS:
    moddir=rootdir/wid
    rec={
      "workshop_id":wid,"downloaded":moddir.exists(),"title":"","modversion":"","gameversion":"",
      "steamworkshopid":"","file_count":0,"size_bytes":0,"xml_files":0,"xml_parse_errors":0,
      "lua_files":0,"dll_files":0,"cs_files":0,"plugininfo_files":0,
      "filelist_references":[],"dependency_order_hints":[],"languages":collections.defaultdict(lambda:{"files":0,"entries":0,"identifiers":[]}),
      "identifier_count":0,"override_count":0,"errors":[]
    }
    if not moddir.exists():
        rec["errors"].append("download_missing"); mods[wid]=rec; continue
    files=[p for p in moddir.rglob("*") if p.is_file()]
    rec["file_count"]=len(files)
    rec["size_bytes"]=sum(p.stat().st_size for p in files)
    rec["lua_files"]=sum(p.suffix.lower()==".lua" for p in files)
    rec["dll_files"]=sum(p.suffix.lower()==".dll" for p in files)
    rec["cs_files"]=sum(p.suffix.lower()==".cs" for p in files)
    rec["plugininfo_files"]=sum(p.name.lower()=="plugininfo.xml" for p in files)

    filelists=[p for p in files if p.name.lower()=="filelist.xml"]
    text_paths=set()
    file_types=collections.defaultdict(set)
    for fp in filelists:
        tree,err=safe_parse(fp)
        if not tree:
            rec["errors"].append(f"filelist:{fp.relative_to(moddir)}:{err}");continue
        r=tree.getroot()
        if not rec["title"]:rec["title"]=r.attrib.get("name","")
        if not rec["modversion"]:rec["modversion"]=r.attrib.get("modversion","")
        if not rec["gameversion"]:rec["gameversion"]=r.attrib.get("gameversion","")
        if not rec["steamworkshopid"]:rec["steamworkshopid"]=r.attrib.get("steamworkshopid","")
        for el in r.iter():
            tag=norm_tag(el.tag)
            attrs=dict(el.attrib)
            low_tag=tag.lower()
            if attrs.get("file"):
                rp=resolve_mod_path(moddir,attrs["file"])
                file_types[rp].add(low_tag)
                rec["filelist_references"].append({"tag":tag,"file":attrs["file"]})
                if low_tag=="text":
                    text_paths.add(rp)
            blob=(tag+" "+json.dumps(attrs,ensure_ascii=False)).lower()
            if any(k in blob for k in ("depend","loadorder","load order","required","steamworkshopid","workshopid","before","after")):
                rec["dependency_order_hints"].append({"tag":tag,"attrs":attrs})

    for tp in sorted(text_paths):
        if not tp.exists():continue
        tree,err=safe_parse(tp)
        if not tree:continue
        rr=tree.getroot(); lk=lang_kind(rr)
        ids=[]
        # Localization entries may be direct children or nested inside <Override>.
        # Use leaf element tags (or identifier= when present) as the text key.
        for el in rr.iter():
            if el is rr or len(list(el))>0:
                continue
            key=el.attrib.get("identifier") or norm_tag(el.tag)
            if key:ids.append(key)
        d=rec["languages"][lk]
        d["files"]+=1;d["entries"]+=len(ids);d["identifiers"].extend(ids)

    # Parse content XML for identifier collisions and overrides.
    for fp in files:
        if fp.suffix.lower()!=".xml":continue
        rec["xml_files"]+=1
        tree,err=safe_parse(fp)
        if not tree:
            if err!="too_large":rec["xml_parse_errors"]+=1
            continue
        rel=str(fp.relative_to(moddir)).replace("\\","/")
        def walk(el,parent_tag=""):
            tag=norm_tag(el.tag)
            low=tag.lower()
            ident=el.attrib.get("identifier")
            ov=str(el.attrib.get("override","")).lower() in ("true","1","yes") or low=="override" or parent_tag.lower() in ("override","overrides")
            if ov:rec["override_count"]+=1
            # Content XML can contain scoped references using the same tags as prefabs
            # (for example <Character identifier="bandit"> inside a Mission file).
            # Only treat an identifier as global when the filelist declares this file
            # as the matching prefab content type.
            allowed=set()
            for ftype in file_types.get(fp,set()):
                allowed.update(FILETYPE_DEFINITION_TAGS.get(ftype,set()))
            is_definition = (
                ident and low in allowed and parent_tag.lower() in DEFINITION_PARENTS
            )
            if is_definition:
                rec["identifier_count"]+=1
                identifier_occ[ident].append({
                  "workshop_id":wid,"title":rec["title"],"file":rel,"tag":tag,"parent":parent_tag,
                  "override":ov,"is_text":fp in text_paths or "/text" in rel.lower()
                })
            for ch in list(el):
                walk(ch,tag)
        walk(tree.getroot(),"")

    rec["languages"]={k:{"files":v["files"],"entries":v["entries"],"identifiers":sorted(set(v["identifiers"]))}
                      for k,v in rec["languages"].items()}
    # de-duplicate hints
    seen=set();h=[]
    for x in rec["dependency_order_hints"]:
        key=json.dumps(x,sort_keys=True,ensure_ascii=False)
        if key not in seen:seen.add(key);h.append(x)
    rec["dependency_order_hints"]=h
    mods[wid]=rec

# Collision candidates: non-text identifier appears in more than one mod.
collisions=[]
for ident,occ in identifier_occ.items():
    wids=sorted(set(x["workshop_id"] for x in occ))
    nontext=[x for x in occ if not x["is_text"]]
    nwids=sorted(set(x["workshop_id"] for x in nontext))
    if len(nwids)>=2:
        collisions.append({
          "identifier":ident,"mods":";".join(nwids),"occurrences":len(nontext),
          "any_override":any(x["override"] for x in nontext),
          "details":json.dumps(nontext,ensure_ascii=False)
        })
collisions.sort(key=lambda x:(not x["any_override"],-x["occurrences"],x["identifier"]))
with (out/"NON_TEXT_IDENTIFIER_COLLISIONS.csv").open("w",encoding="utf-8-sig",newline="") as f:
    fields=["identifier","mods","occurrences","any_override","details"]
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(collisions)

# Text coverage helpers.
def lang_ids(wid,preferred,fallback_union=True):
    rec=mods.get(wid,{})
    langs=rec.get("languages",{})
    for key in preferred:
        if key in langs:return set(langs[key]["identifiers"]),key
    if not fallback_union:
        return set(),"missing"
    u=set()
    for d in langs.values():u.update(d["identifiers"])
    return u,"union"

coverage={}
for name,p in PAIRINGS.items():
    root_ids,root_lang=lang_ids(p["root"],["en"],fallback_union=False)
    builtin_ids,builtin_lang=lang_ids(p["root"],["zh-Hans","zh"],fallback_union=False)
    patch_ids,patch_lang=lang_ids(p["patch"],["zh-Hans","zh"],fallback_union=False)
    inter=root_ids & patch_ids
    missing=sorted(root_ids-patch_ids)
    extra=sorted(patch_ids-root_ids)
    binter=root_ids & builtin_ids
    bmissing=sorted(root_ids-builtin_ids)
    coverage[name]={
      "root_id":p["root"],"patch_id":p["patch"],"root_language":root_lang,
      "builtin_zh_language":builtin_lang,"patch_language":patch_lang,
      "root_text_keys":len(root_ids),
      "root_builtin_zh_keys":len(builtin_ids),
      "root_builtin_zh_covered_keys":len(binter),
      "root_builtin_zh_coverage_ratio":round(len(binter)/len(root_ids),6) if root_ids else None,
      "root_builtin_zh_missing_count":len(bmissing),
      "root_builtin_zh_missing":bmissing[:1000],
      "patch_text_keys":len(patch_ids),
      "patch_covered_root_keys":len(inter),
      "patch_coverage_ratio":round(len(inter)/len(root_ids),6) if root_ids else None,
      "patch_missing_root_keys_count":len(missing),"patch_missing_root_keys":missing[:1000],
      "patch_extra_keys_count":len(extra),"patch_extra_keys":extra[:1000],
    }

# Mod summary table.
rows=[]
for wid in IDS:
    r=mods[wid]
    rows.append({
      "WorkshopId":wid,"Title":r["title"],"Downloaded":r["downloaded"],"ModVersion":r["modversion"],
      "GameVersion":r["gameversion"],"TargetGameVersion":TARGET,"ExactTargetMatch":r["gameversion"]==TARGET,
      "FileCount":r["file_count"],"SizeMiB":round(r["size_bytes"]/1048576,2),
      "XMLFiles":r["xml_files"],"LuaFiles":r["lua_files"],"DLLFiles":r["dll_files"],"CSFiles":r["cs_files"],
      "PluginInfoFiles":r["plugininfo_files"],"Identifiers":r["identifier_count"],"Overrides":r["override_count"],
      "Languages":"; ".join(f"{k}:{v['entries']}" for k,v in sorted(r["languages"].items())),
      "DependencyOrderHints":json.dumps(r["dependency_order_hints"],ensure_ascii=False),
      "Errors":"; ".join(r["errors"])
    })
with (out/"MOD_STATIC_SUMMARY.csv").open("w",encoding="utf-8-sig",newline="") as f:
    fields=list(rows[0].keys());w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

summary={
  "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
  "target_gameversion":TARGET,
  "requested":len(IDS),
  "downloaded":sum(mods[x]["downloaded"] for x in IDS),
  "missing_downloads":[x for x in IDS if not mods[x]["downloaded"]],
  "exact_gameversion_matches":sum(mods[x]["gameversion"]==TARGET for x in IDS),
  "mods":mods,
  "text_coverage":coverage,
  "non_text_collision_identifiers":len(collisions),
}
(out/"STATIC_AUDIT_V1.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({
  "requested":summary["requested"],"downloaded":summary["downloaded"],
  "missing":summary["missing_downloads"],"exact_gameversion_matches":summary["exact_gameversion_matches"],
  "text_coverage":coverage,"non_text_collision_identifiers":len(collisions)
},ensure_ascii=False,indent=2))
