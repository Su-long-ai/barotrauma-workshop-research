import pathlib,sys,re,json,datetime,xml.etree.ElementTree as ET,collections

APPID="602960"; ROOT_ID="3822006749"
SOURCES=["3831027736","3847136078","3828292242","3761685843"]
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
steamroot=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"latest_unrestricted_cn_2026-12-07"/"kubek_cn_audit"
out.mkdir(parents=True,exist_ok=True)

def tn(t): return t.split("}")[-1]
def parse(p):
    try:return ET.parse(p)
    except:return None
def resolve(md,s):
    s=(s or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return md/pathlib.PurePosixPath(s)
def lang(rr):
    b=" ".join(str(v) for k,v in rr.attrib.items() if k.lower() in ("language","translatedname","name")).lower()
    if any(x in b for x in ("simplified chinese","simplifiedchinese","简体")):return "zh"
    if "english" in b:return "en"
    if "chinese" in b:return "zh"
    return "other"
def collect(wid):
    md=steamroot/wid; maps=collections.defaultdict(dict); meta={"title":"","gameversion":"","modversion":"","downloaded":md.exists()}
    fl=parse(md/"filelist.xml")
    if not fl:return meta,maps
    rr=fl.getroot(); meta.update({"title":rr.attrib.get("name",""),"gameversion":rr.attrib.get("gameversion",""),"modversion":rr.attrib.get("modversion","")})
    for e in rr.iter():
        if tn(e.tag).lower()!="text" or not e.attrib.get("file"):continue
        p=resolve(md,e.attrib["file"]); tt=parse(p) if p.exists() else None
        if not tt:continue
        l=lang(tt.getroot())
        for x in tt.getroot().iter():
            if x is tt.getroot() or len(list(x))>0:continue
            k=x.attrib.get("identifier") or tn(x.tag)
            maps[l][k]="".join(x.itertext()).strip()
    return meta,maps

root_meta,root=collect(ROOT_ID); en=root.get("en",{}); rk=set(en)
source_data={}
merged={}
provenance={}
for sid in SOURCES:
    meta,m=collect(sid); zh=m.get("zh",{})
    overlap=rk & set(zh)
    source_data[sid]={
      "meta":meta,"zh_keys":len(zh),"root_overlap":len(overlap),
      "coverage":round(len(overlap)/len(rk),6) if rk else None,
      "additional_over_previous":0
    }
    add=0
    for k,v in zh.items():
        if k in rk and k not in merged:
            merged[k]=v; provenance[k]=sid; add+=1
    source_data[sid]["additional_over_previous"]=add

mk=set(merged)
missing=sorted(k for k in rk-mk if en.get(k,"").strip())
report={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "root":root_meta,
 "root_keys":len(rk),
 "sources":source_data,
 "merged_covered":len(rk&mk),
 "merged_coverage":round(len(rk&mk)/len(rk),6) if rk else None,
 "visible_missing_count":len(missing),
 "visible_missing_english":{k:en[k] for k in missing},
 "reused_entries":{k:{"source":provenance[k],"zh":merged[k]} for k in sorted(merged)},
}
(out/"KUBEK_FORK_REUSE_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k not in ("visible_missing_english","reused_entries")},ensure_ascii=False,indent=2))
