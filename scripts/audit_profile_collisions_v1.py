import pathlib,sys,re,json,datetime,xml.etree.ElementTree as ET,collections

APPID="602960"
BASE=[
"3073925793","3736991687","2559634234","3848036735","3621263586","3623124595",
"2811300302","3783463427","3702794488","2518816103","3218219821","2772926011",
"2389600483","2544952900","2764968387","2852411866"
]
EA_REMOVE={"3736991687","2764968387"}
PROFILES={
"BASE_V3":BASE,
"NTCS":[x for x in BASE if x not in EA_REMOVE]+["3744761298","3850130219"],
"VWO":[x for x in BASE if x not in EA_REMOVE]+["2954637344"],
"BAROVERHAUL":BASE+["3279470465","3272104490"],
"KUBEK":BASE+["3822006749"],
"SONAR_REAL":BASE+["3846673823"],
"SONAR_TACTICAL":BASE+["3755729681","3816533832"],
"HEALTH_UI":BASE+["3231293294","3638836658"],
"BARO_3D":BASE+["3847199015","3850639038"],
"EK_DEFINITIVE":[x for x in BASE if x not in EA_REMOVE]+["3454053631"],
"EK_REMASTERED":[x for x in BASE if x not in EA_REMOVE]+["2995424153","3000949045","3008781099"],
"COL":[x for x in BASE if x not in EA_REMOVE]+["3028141718"],
}
IDS=list(dict.fromkeys(i for xs in PROFILES.values() for i in xs))
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
root=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"latest_unrestricted_cn_2026-12-07"/"profile_collision_audit"
out.mkdir(parents=True,exist_ok=True)

DEF_TAGS={
 "item","affliction","afflictionprefab","character","characterprefab","humanprefab",
 "mission","missionprefab","eventprefab","eventset","job","talent","talenttree",
 "faction","locationtype","structure","itemassembly","levelobjectprefab","upgradeprefab",
 "wreck","beaconstation","outpostmodule","npcset","mapcreature","traitor","randommission"
}
IGNORE_FILELIST_TAGS={"text","lua","csharp","uistyle","sounds","sprite","serverexecutable","clientexecutable"}

def tn(t):return t.split("}")[-1]
def parse(p):
    try:return ET.parse(p)
    except:return None
def resolve(md,s):
    s=(s or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return md/pathlib.PurePosixPath(s)

mods={}
for wid in IDS:
    md=root/wid
    rec={"id":wid,"title":"","gameversion":"","modversion":"","active_xml":[],"defs":[],"errors":[]}
    fl=parse(md/"filelist.xml")
    if not fl:
        rec["errors"].append("filelist missing/parse");mods[wid]=rec;continue
    rr=fl.getroot()
    rec["title"]=rr.attrib.get("name","");rec["gameversion"]=rr.attrib.get("gameversion","");rec["modversion"]=rr.attrib.get("modversion","")
    active=[]
    for e in rr.iter():
        tag=tn(e.tag).lower()
        f=e.attrib.get("file")
        if not f or tag in IGNORE_FILELIST_TAGS:continue
        p=resolve(md,f)
        if p.suffix.lower()==".xml" and p.exists():active.append((tag,p))
    seen=set()
    for kind,p in active:
        key=str(p)
        if key in seen:continue
        seen.add(key)
        tr=parse(p)
        if not tr:continue
        rel=str(p.relative_to(md)).replace("\\","/")
        rec["active_xml"].append({"kind":kind,"file":rel})
        for el in tr.getroot().iter():
            tag=tn(el.tag).lower(); ident=el.attrib.get("identifier")
            if not ident or tag not in DEF_TAGS:continue
            ov=(str(el.attrib.get("override","")).lower() in ("true","1","yes")) or tag=="override"
            rec["defs"].append({"identifier":ident,"tag":tag,"file":rel,"override":ov})
    mods[wid]=rec

def collisions(ids):
    occ=collections.defaultdict(list)
    for wid in ids:
        for d in mods.get(wid,{}).get("defs",[]):
            occ[d["identifier"]].append({"id":wid,"title":mods[wid]["title"],**d})
    rows=[]
    for ident,xs in occ.items():
        wids=sorted(set(x["id"] for x in xs))
        if len(wids)<2:continue
        rows.append({
          "identifier":ident,
          "mods":wids,
          "occurrences":xs,
          "any_override":any(x["override"] for x in xs)
        })
    rows.sort(key=lambda r:(not r["any_override"],r["identifier"]))
    return rows

base=collisions(PROFILES["BASE_V3"])
base_keys={r["identifier"] for r in base}
report={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "mods":{k:{x:v for x,v in rec.items() if x!="defs"} for k,rec in mods.items()},
 "base_collision_count":len(base),
 "base_collisions":base,
 "profiles":{}
}
for name,ids in PROFILES.items():
    cs=collisions(ids)
    new=[x for x in cs if x["identifier"] not in base_keys]
    report["profiles"][name]={
      "mod_count":len(ids),
      "collision_count":len(cs),
      "new_collision_count":len(new),
      "new_collisions":new,
    }
(out/"PROFILE_COLLISION_AUDIT_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({
 "base_collision_count":len(base),
 "profiles":{k:{"collision_count":v["collision_count"],"new_collision_count":v["new_collision_count"],
                 "new_ids":[x["identifier"] for x in v["new_collisions"]]}
             for k,v in report["profiles"].items()}
},ensure_ascii=False,indent=2))
