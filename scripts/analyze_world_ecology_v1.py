import csv, json, pathlib, sys, re, datetime, collections, xml.etree.ElementTree as ET

APPID="602960"
TARGET="1.15.34.1"
IDS=[
"2852411866","3218219821","3745737955","2518816103",
"2184257427","2772926011","2532991202","2907491279","2911529819","3449453992",
"2020332046","3696204435","2948537269","2936642208","2936649429",
"2544952900","2389600483","3245057161","2095211492","3245829510","3022590499","2814493175"
]
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
rootdir=steamlib/"steamapps"/"workshop"/"content"/APPID
repo_root=pathlib.Path(__file__).resolve().parents[1]
out=repo_root/"projects"/"world_exploration_2026-12-08"/"cloud_static_v1"
out.mkdir(parents=True,exist_ok=True)

FILETYPE_TAGS={
 "mission":{"mission","missionprefab"},"eventset":{"eventset","eventprefab"},"event":{"eventprefab"},
 "locationtypes":{"locationtype"},"locationtype":{"locationtype"},"faction":{"faction"},
 "character":{"character","characterprefab"},"item":{"item"},"itemassembly":{"itemassembly"},
 "levelobjectprefab":{"levelobjectprefab"},"wreck":{"wreck"},"beaconstation":{"beaconstation"},
 "outpostmodule":{"outpostmodule"},"ruinconfig":{"ruinconfig"},"ruin":{"ruin"}
}
DOMAIN_WORDS={
 "mission":["mission"],"events":["event"],"map_location":["location","map","biome","levelgen","levelgeneration","cave"],
 "wreck":["wreck","derelict"],"ruin":["ruin","artifact"],"outpost":["outpost","station"],
 "beacon":["beacon"],"ecology":["monster","creature","biology","flora","fauna","spawn"],"text":["text","localiz","language"]
}

def normtag(t): return t.split("}")[-1] if isinstance(t,str) else str(t)
def resolve(moddir,s):
    s=(s or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return moddir/pathlib.PurePosixPath(s)
def parse(p):
    try:
        if p.stat().st_size>40*1024*1024: return None,"too_large"
        return ET.parse(p),""
    except Exception as e:return None,repr(e)
def lang(root):
    blob=" ".join(str(v) for v in root.attrib.values()).lower()
    if any(x in blob for x in ["simplifiedchinese","simplified chinese","schinese","简体"]): return "zh-Hans"
    if any(x in blob for x in ["traditionalchinese","traditional chinese","tchinese","繁体"]): return "zh-Hant"
    if "english" in blob:return "en"
    if "chinese" in blob:return "zh"
    return "unknown"

mods={}
defs=collections.defaultdict(list)
override_rows=[]

for wid in IDS:
    d=rootdir/wid
    r={"WorkshopId":wid,"Downloaded":d.exists(),"Title":"","ModVersion":"","GameVersion":"",
       "FileCount":0,"SizeMiB":0.0,"XMLFiles":0,"LuaFiles":0,"DLLFiles":0,"CSFiles":0,
       "Overrides":0,"DefinitionIds":0,"Domains":collections.Counter(),"Languages":collections.Counter(),
       "ContentTypes":collections.Counter(),"Errors":[]}
    if not d.exists():
        r["Errors"].append("download_missing");mods[wid]=r;continue
    files=[p for p in d.rglob("*") if p.is_file()]
    r["FileCount"]=len(files); r["SizeMiB"]=round(sum(p.stat().st_size for p in files)/1048576,2)
    r["LuaFiles"]=sum(p.suffix.lower()==".lua" for p in files)
    r["DLLFiles"]=sum(p.suffix.lower()==".dll" for p in files)
    r["CSFiles"]=sum(p.suffix.lower()==".cs" for p in files)

    filetypes=collections.defaultdict(set); textpaths=set()
    for fl in [p for p in files if p.name.lower()=="filelist.xml"]:
        t,e=parse(fl)
        if not t: r["Errors"].append("filelist:"+e);continue
        rr=t.getroot()
        r["Title"]=r["Title"] or rr.attrib.get("name","")
        r["ModVersion"]=r["ModVersion"] or rr.attrib.get("modversion","")
        r["GameVersion"]=r["GameVersion"] or rr.attrib.get("gameversion","")
        for el in rr.iter():
            tag=normtag(el.tag).lower()
            if el.attrib.get("file"):
                p=resolve(d,el.attrib["file"]);filetypes[p].add(tag);r["ContentTypes"][tag]+=1
                if tag=="text":textpaths.add(p)
                low=str(p).lower()
                for dom,words in DOMAIN_WORDS.items():
                    if any(w in tag or w in low for w in words):r["Domains"][dom]+=1

    for tp in textpaths:
        if not tp.exists(): continue
        t,e=parse(tp)
        if not t: continue
        rr=t.getroot(); k=lang(rr)
        entries=sum(1 for el in rr.iter() if el is not rr and len(list(el))==0)
        r["Languages"][k]+=entries

    for fp in [p for p in files if p.suffix.lower()==".xml"]:
        r["XMLFiles"]+=1
        t,e=parse(fp)
        if not t: continue
        rel=str(fp.relative_to(d)).replace("\\","/")
        allowed=set()
        for ft in filetypes.get(fp,set()):allowed|=FILETYPE_TAGS.get(ft,set())
        def walk(el,parent=""):
            tag=normtag(el.tag); low=tag.lower()
            ov=(low=="override" or parent.lower() in {"override","overrides"} or str(el.attrib.get("override","")).lower() in {"true","1","yes"})
            if ov:
                r["Overrides"]+=1
                override_rows.append({"WorkshopId":wid,"Title":r["Title"],"File":rel,"Tag":tag,"Identifier":el.attrib.get("identifier",""),"Parent":parent})
            ident=el.attrib.get("identifier")
            if ident and low in allowed:
                r["DefinitionIds"]+=1
                defs[ident].append({"WorkshopId":wid,"Title":r["Title"],"File":rel,"Tag":tag,"Override":ov})
            for ch in list(el):walk(ch,tag)
        walk(t.getroot())
    r["Domains"]=dict(r["Domains"]);r["Languages"]=dict(r["Languages"]);r["ContentTypes"]=dict(r["ContentTypes"])
    mods[wid]=r

pair=collections.defaultdict(lambda:{"SharedIds":0,"OverrideSharedIds":0,"Examples":[]})
for ident,occ in defs.items():
    by=collections.defaultdict(list)
    for o in occ:by[o["WorkshopId"]].append(o)
    ids=sorted(by)
    if len(ids)<2:continue
    for i in range(len(ids)):
        for j in range(i+1,len(ids)):
            a,b=ids[i],ids[j];key=(a,b);pair[key]["SharedIds"]+=1
            if any(x["Override"] for x in by[a]+by[b]):pair[key]["OverrideSharedIds"]+=1
            if len(pair[key]["Examples"])<20:pair[key]["Examples"].append(ident)

rows=[]
for wid in IDS:
    r=mods[wid]
    rows.append({
      "WorkshopId":wid,"Title":r["Title"],"Downloaded":r["Downloaded"],"ModVersion":r["ModVersion"],
      "GameVersion":r["GameVersion"],"ExactTargetMatch":r["GameVersion"]==TARGET,
      "FileCount":r["FileCount"],"SizeMiB":r["SizeMiB"],"XMLFiles":r["XMLFiles"],
      "LuaFiles":r["LuaFiles"],"DLLFiles":r["DLLFiles"],"CSFiles":r["CSFiles"],
      "DefinitionIds":r["DefinitionIds"],"Overrides":r["Overrides"],
      "Domains":json.dumps(r["Domains"],ensure_ascii=False,sort_keys=True),
      "Languages":json.dumps(r["Languages"],ensure_ascii=False,sort_keys=True),
      "ContentTypes":json.dumps(r["ContentTypes"],ensure_ascii=False,sort_keys=True),
      "Errors":"; ".join(r["Errors"])
    })
with (out/"WORLD_MOD_STATIC_SUMMARY.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

prows=[]
for (a,b),v in pair.items():
    prows.append({"A":a,"ATitle":mods[a]["Title"],"B":b,"BTitle":mods[b]["Title"],**v,"Examples":";".join(v["Examples"])})
prows.sort(key=lambda x:(-x["OverrideSharedIds"],-x["SharedIds"],x["A"],x["B"]))
with (out/"WORLD_PAIRWISE_COLLISIONS.csv").open("w",encoding="utf-8-sig",newline="") as f:
    fields=["A","ATitle","B","BTitle","SharedIds","OverrideSharedIds","Examples"]
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(prows)
with (out/"WORLD_OVERRIDES.csv").open("w",encoding="utf-8-sig",newline="") as f:
    fields=["WorkshopId","Title","File","Tag","Identifier","Parent"]
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(override_rows)

audit={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"target_gameversion":TARGET,
       "requested":len(IDS),"downloaded":sum(bool(mods[x]["Downloaded"]) for x in IDS),
       "missing":[x for x in IDS if not mods[x]["Downloaded"]],"mods":mods,"pairwise":prows[:200]}
(out/"WORLD_STATIC_AUDIT_V1.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"requested":audit["requested"],"downloaded":audit["downloaded"],"missing":audit["missing"],
                  "top_pairs":prows[:20]},ensure_ascii=False,indent=2))
