import pathlib,sys,re,json,datetime,collections,xml.etree.ElementTree as ET

APPID="602960"
PROFILES={
"NTCS":["3744761298","3850130219"],
"VWO":["2954637344"],
"BAROVERHAUL":["3279470465","3272104490"],
"KUBEK":["3822006749"],
"SONAR_REAL":["3846673823"],
"SONAR_TACTICAL":["3755729681","3816533832"],
"HEALTH_UI":["3231293294","3638836658"],
"BARO_3D":["3847199015","3850639038"],
"EK_DEFINITIVE":["3454053631"],
"EK_REMASTERED":["2995424153","3000949045","3008781099"],
"COL":["3028141718"],
}
IDS=list(dict.fromkeys(x for xs in PROFILES.values() for x in xs))
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
root=steamlib/"steamapps"/"workshop"/"content"/APPID
repo_root=pathlib.Path(__file__).resolve().parents[1]
out=repo_root/"projects"/"latest_unrestricted_cn_2026-12-07"/"optional_file_audit"
out.mkdir(parents=True,exist_ok=True)

def tn(t):return t.split("}")[-1]
def parse(p):
    try:return ET.parse(p)
    except:return None
def resolve(md,s):
    s=(s or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return md/pathlib.PurePosixPath(s)
def lang(rr):
    b=" ".join(str(v) for k,v in rr.attrib.items() if k.lower() in ("language","translatedname","name")).lower()
    if any(x in b for x in ("simplified chinese","simplifiedchinese","简体")):return "zh-Hans"
    if "traditional" in b or "繁體" in b or "繁体" in b:return "zh-Hant"
    if "english" in b:return "en"
    if "chinese" in b:return "zh"
    return "unknown"

mods={}
for wid in IDS:
    md=root/wid
    files=[p for p in md.rglob("*") if p.is_file()] if md.exists() else []
    rec={"id":wid,"downloaded":md.exists(),"title":"","modversion":"","gameversion":"","size_bytes":sum(p.stat().st_size for p in files),
         "file_count":len(files),"lua":sum(p.suffix.lower()==".lua" for p in files),
         "dll":sum(p.suffix.lower()==".dll" for p in files),"cs":sum(p.suffix.lower()==".cs" for p in files),
         "plugininfo":sum(p.name.lower()=="plugininfo.xml" for p in files),
         "dependencies":[],"filelist_tags":collections.Counter(),"languages":collections.Counter(),"text_entries":collections.Counter(),
         "errors":[]}
    fl=md/"filelist.xml"
    tr=parse(fl) if fl.exists() else None
    if not tr:
        rec["errors"].append("filelist_missing_or_parse_failed");mods[wid]=rec;continue
    rr=tr.getroot();rec["title"]=rr.attrib.get("name","");rec["modversion"]=rr.attrib.get("modversion","");rec["gameversion"]=rr.attrib.get("gameversion","")
    for e in rr.iter():
        tag=tn(e.tag);rec["filelist_tags"][tag]+=1
        if tag.lower()=="dependency":rec["dependencies"].append(dict(e.attrib))
        if tag.lower()=="text" and e.attrib.get("file"):
            p=resolve(md,e.attrib["file"])
            tt=parse(p) if p.exists() else None
            if not tt:continue
            l=lang(tt.getroot());rec["languages"][l]+=1
            n=0
            for x in tt.getroot().iter():
                if x is tt.getroot() or len(list(x))>0:continue
                n+=1
            rec["text_entries"][l]+=n
    rec["filelist_tags"]=dict(rec["filelist_tags"])
    rec["languages"]=dict(rec["languages"])
    rec["text_entries"]=dict(rec["text_entries"])
    mods[wid]=rec

summary={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"profiles":{},"mods":mods}
for p,ids in PROFILES.items():
    summary["profiles"][p]={
      "ids":ids,
      "downloaded":sum(bool(mods[i]["downloaded"]) for i in ids),
      "dependencies":[{"id":i,"title":mods[i]["title"],"dependencies":mods[i]["dependencies"]} for i in ids if mods[i]["dependencies"]],
      "gameversions":[{"id":i,"title":mods[i]["title"],"gameversion":mods[i]["gameversion"],"modversion":mods[i]["modversion"]} for i in ids],
      "languages":[{"id":i,"title":mods[i]["title"],"languages":mods[i]["languages"],"text_entries":mods[i]["text_entries"]} for i in ids],
    }
(out/"OPTIONAL_FILE_AUDIT_V1.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False,indent=2))
