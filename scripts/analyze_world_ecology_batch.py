import csv,json,pathlib,sys,re,datetime,collections,os,xml.etree.ElementTree as ET
APPID="602960"; TARGET="1.15.34.1"
DEFAULT_IDS=["2852411866","3218219821","3745737955","2518816103","2184257427","2772926011","2532991202","2907491279","2911529819","3449453992","2020332046","3696204435","2948537269","2936642208","2936649429","2544952900","2389600483","3245057161","2095211492","3245829510","3022590499","2814493175"]
IDS=[x for x in os.environ.get("WORLD_IDS","").split(",") if x] or DEFAULT_IDS
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
rootdir=steamlib/"steamapps"/"workshop"/"content"/APPID
repo_root=pathlib.Path(__file__).resolve().parents[1]
out=repo_root/pathlib.Path(os.environ.get("WORLD_OUT","projects/world_exploration_2026-12-08/cloud_static_batch"));out.mkdir(parents=True,exist_ok=True)
FILETYPE_TAGS={"item":{"item"},"mission":{"mission","missionprefab"},"missions":{"mission","missionprefab"},"eventset":{"eventset","eventprefab"},"randomevents":{"eventset","eventprefab"},"character":{"character","characterprefab"},"faction":{"faction"},"factions":{"faction"},"locationtype":{"locationtype"},"locationtypes":{"locationtype"},"structure":{"structure"},"itemassembly":{"itemassembly"},"levelobjectprefab":{"levelobjectprefab"},"levelobjectprefabs":{"levelobjectprefab"},"wreck":{"wreck"},"beaconstation":{"beaconstation"},"outpostmodule":{"outpostmodule"}}
CONTAINERS={"items","itemprefabs","missions","missionprefabs","eventsets","randomevents","characters","characterprefabs","factions","locationtypes","structures","itemassemblies","levelobjects","levelobjectprefabs","wrecks","beaconstations","outpostmodules","override","overrides"}
DOMAINS={"mission":["mission"],"events":["event"],"map_location":["location","map","biome","levelgen","levelgeneration","cave"],"wreck":["wreck","derelict"],"ruin":["ruin","artifact"],"outpost":["outpost","station"],"beacon":["beacon"],"ecology":["monster","creature","biology","flora","fauna","spawn"],"text":["text","localiz","language"]}
def tag(t):return t.split("}")[-1] if isinstance(t,str) else str(t)
def parse(p):
    try:
        if p.stat().st_size>40*1024*1024:return None,"too_large"
        return ET.parse(p),""
    except Exception as e:return None,repr(e)
def resolve(d,s):
    s=(s or "").replace("\\","/");s=re.sub(r"^%ModDir%/?","",s,flags=re.I);return d/pathlib.PurePosixPath(s)
def lang(root):
    b=" ".join(str(v) for v in root.attrib.values()).lower()
    if any(x in b for x in ("simplifiedchinese","simplified chinese","schinese","简体")):return "zh-Hans"
    if any(x in b for x in ("traditionalchinese","traditional chinese","tchinese","繁体")):return "zh-Hant"
    if "english" in b:return "en"
    if "chinese" in b:return "zh"
    return "unknown"

mods={};definitions=collections.defaultdict(list);override_records=[]
for wid in IDS:
    d=rootdir/wid
    r={"WorkshopId":wid,"Downloaded":d.exists(),"Title":"","ModVersion":"","GameVersion":"","FileCount":0,"SizeMiB":0.0,"XMLFiles":0,"LuaFiles":0,"DLLFiles":0,"CSFiles":0,"OverrideRoots":0,"ExplicitOverrideAttrs":0,"TopLevelDefinitions":0,"Domains":collections.Counter(),"Languages":collections.Counter(),"ContentTypes":collections.Counter(),"Errors":[]}
    if not d.exists():r["Errors"].append("download_missing");mods[wid]=r;continue
    files=[p for p in d.rglob("*") if p.is_file()];r["FileCount"]=len(files);r["SizeMiB"]=round(sum(p.stat().st_size for p in files)/1048576,2)
    r["LuaFiles"]=sum(p.suffix.lower()==".lua" for p in files);r["DLLFiles"]=sum(p.suffix.lower()==".dll" for p in files);r["CSFiles"]=sum(p.suffix.lower()==".cs" for p in files)
    ftypes=collections.defaultdict(set);texts=set()
    for fl in [p for p in files if p.name.lower()=="filelist.xml"]:
        t,e=parse(fl)
        if not t:r["Errors"].append("filelist:"+e);continue
        rr=t.getroot();r["Title"]=r["Title"] or rr.attrib.get("name","");r["ModVersion"]=r["ModVersion"] or rr.attrib.get("modversion","");r["GameVersion"]=r["GameVersion"] or rr.attrib.get("gameversion","")
        for el in rr.iter():
            low=tag(el.tag).lower();sf=el.attrib.get("file")
            if sf:
                p=resolve(d,sf);ftypes[p].add(low);r["ContentTypes"][low]+=1
                if low=="text":texts.add(p)
                blob=(low+" "+str(p).lower())
                for dom,words in DOMAINS.items():
                    if any(w in blob for w in words):r["Domains"][dom]+=1
    for tp in texts:
        if not tp.exists():continue
        t,e=parse(tp)
        if t:r["Languages"][lang(t.getroot())]+=sum(1 for el in t.getroot().iter() if el is not t.getroot() and len(list(el))==0)
    for fp in [p for p in files if p.suffix.lower()==".xml"]:
        r["XMLFiles"]+=1;t,e=parse(fp)
        if not t:continue
        rel=str(fp.relative_to(d)).replace("\\","/");allowed=set()
        for ft in ftypes.get(fp,set()):allowed|=FILETYPE_TAGS.get(ft,set())
        def walk(el,parent="",depth=0,under_override=False):
            low=tag(el.tag).lower(); ident=el.attrib.get("identifier","")
            root_override=(low=="override")
            attr_override=str(el.attrib.get("override","")).lower() in ("true","1","yes")
            if root_override:
                r["OverrideRoots"]+=1;override_records.append({"WorkshopId":wid,"Title":r["Title"],"File":rel,"Kind":"OverrideRoot","Tag":tag(el.tag),"Identifier":ident,"Depth":depth})
            if attr_override:
                r["ExplicitOverrideAttrs"]+=1;override_records.append({"WorkshopId":wid,"Title":r["Title"],"File":rel,"Kind":"OverrideAttr","Tag":tag(el.tag),"Identifier":ident,"Depth":depth})
            isdef=bool(ident and low in allowed and (depth==0 or parent.lower() in CONTAINERS) and depth<=2)
            if isdef:
                r["TopLevelDefinitions"]+=1
                definitions[ident].append({"WorkshopId":wid,"Title":r["Title"],"File":rel,"Tag":tag(el.tag),"UnderOverride":under_override or root_override,"ExplicitOverride":attr_override})
            for ch in list(el):walk(ch,tag(el.tag),depth+1,under_override or root_override or attr_override)
        walk(t.getroot())
    r["Domains"]=dict(r["Domains"]);r["Languages"]=dict(r["Languages"]);r["ContentTypes"]=dict(r["ContentTypes"]);mods[wid]=r

pairs=collections.defaultdict(lambda:{"SharedTopLevelIds":0,"SharedIdsWithOverride":0,"Examples":[]})
for ident,occ in definitions.items():
    by=collections.defaultdict(list)
    for o in occ:by[o["WorkshopId"]].append(o)
    ks=sorted(by)
    for i in range(len(ks)):
      for j in range(i+1,len(ks)):
        a,b=ks[i],ks[j];v=pairs[(a,b)];v["SharedTopLevelIds"]+=1
        if any(x["UnderOverride"] or x["ExplicitOverride"] for x in by[a]+by[b]):v["SharedIdsWithOverride"]+=1
        if len(v["Examples"])<30:v["Examples"].append(ident)
prows=[]
for (a,b),v in pairs.items():prows.append({"A":a,"ATitle":mods[a]["Title"],"B":b,"BTitle":mods[b]["Title"],**v,"Examples":";".join(v["Examples"])})
prows.sort(key=lambda x:(-x["SharedIdsWithOverride"],-x["SharedTopLevelIds"],x["A"],x["B"]))

rows=[]
for wid in IDS:
    r=mods[wid]
    rows.append({"WorkshopId":wid,"Title":r["Title"],"Downloaded":r["Downloaded"],"ModVersion":r["ModVersion"],"GameVersion":r["GameVersion"],"ExactTargetMatch":r["GameVersion"]==TARGET,"FileCount":r["FileCount"],"SizeMiB":r["SizeMiB"],"XMLFiles":r["XMLFiles"],"LuaFiles":r["LuaFiles"],"DLLFiles":r["DLLFiles"],"CSFiles":r["CSFiles"],"TopLevelDefinitions":r["TopLevelDefinitions"],"OverrideRoots":r["OverrideRoots"],"ExplicitOverrideAttrs":r["ExplicitOverrideAttrs"],"Domains":json.dumps(r["Domains"],ensure_ascii=False,sort_keys=True),"Languages":json.dumps(r["Languages"],ensure_ascii=False,sort_keys=True),"ContentTypes":json.dumps(r["ContentTypes"],ensure_ascii=False,sort_keys=True),"Errors":"; ".join(r["Errors"])})
with (out/"WORLD_MOD_STATIC_SUMMARY_V2.csv").open("w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
with (out/"WORLD_PAIRWISE_TOPLEVEL_COLLISIONS_V2.csv").open("w",encoding="utf-8-sig",newline="") as f:
    fs=["A","ATitle","B","BTitle","SharedTopLevelIds","SharedIdsWithOverride","Examples"];w=csv.DictWriter(f,fieldnames=fs);w.writeheader();w.writerows(prows)
with (out/"WORLD_OVERRIDE_ROOTS_V2.csv").open("w",encoding="utf-8-sig",newline="") as f:
    fs=["WorkshopId","Title","File","Kind","Tag","Identifier","Depth"];w=csv.DictWriter(f,fieldnames=fs);w.writeheader();w.writerows(override_records)
audit={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"target_gameversion":TARGET,"requested":len(IDS),"downloaded":sum(bool(mods[x]["Downloaded"]) for x in IDS),"missing":[x for x in IDS if not mods[x]["Downloaded"]],"mods":mods,"pairwise":prows[:300]}
(out/"WORLD_STATIC_AUDIT_V2.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"requested":audit["requested"],"downloaded":audit["downloaded"],"missing":audit["missing"],"top_pairs":prows[:30]},ensure_ascii=False,indent=2))
