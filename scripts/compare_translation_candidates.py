import pathlib,sys,re,json,datetime,xml.etree.ElementTree as ET
APPID="602960"
CASES={
"KUBEK":{"root":"3822006749","patches":["3831027736","3828292242","3847136078"]},
"COL":{"root":"3028141718","patches":["3235897196","3775883833","3539441507","3488541575"]},
"EK_DEFINITIVE":{"root":"3454053631","patches":["2885103456","2861028841"]},
}
IDS=list(dict.fromkeys([v["root"] for v in CASES.values()]+[p for v in CASES.values() for p in v["patches"]]))
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
sr=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"latest_unrestricted_cn_2026-12-07"/"translation_compare"
out.mkdir(parents=True,exist_ok=True)

def tn(t):return t.split("}")[-1]
def parse(p):
    try:return ET.parse(p)
    except:return None
def resolve(md,s):
    s=(s or "").replace("\\","/");s=re.sub(r"^%ModDir%/?","",s,flags=re.I);return md/pathlib.PurePosixPath(s)
def lang(rr):
    b=" ".join(str(v) for k,v in rr.attrib.items() if k.lower() in ("language","translatedname","name")).lower()
    if any(x in b for x in ("simplified chinese","simplifiedchinese","简体","schinese")):return "zh"
    if "traditional" in b or "繁體" in b or "繁体" in b:return "zht"
    if "english" in b:return "en"
    return "other"
def collect(wid):
    md=sr/wid;res={"id":wid,"title":"","modversion":"","gameversion":"","en":{},"zh":{},"zht":{},"other":{},"text_files":[]}
    fl=parse(md/"filelist.xml")
    if not fl:return res
    rr=fl.getroot();res["title"]=rr.attrib.get("name","");res["modversion"]=rr.attrib.get("modversion","");res["gameversion"]=rr.attrib.get("gameversion","")
    for e in rr.iter():
        if tn(e.tag).lower()!="text" or not e.attrib.get("file"):continue
        p=resolve(md,e.attrib["file"]);tt=parse(p) if p.exists() else None
        if not tt:continue
        l=lang(tt.getroot());d=res[l]
        n=0
        for x in tt.getroot().iter():
            if x is tt.getroot() or len(list(x))>0:continue
            k=x.attrib.get("identifier") or tn(x.tag);v="".join(x.itertext()).strip()
            d[k]=v;n+=1
        res["text_files"].append({"file":str(p.relative_to(md)).replace("\\","/"),"language":l,"entries":n})
    return res

mods={i:collect(i) for i in IDS}
report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"cases":{},"mods":{}}
for i,m in mods.items():
    report["mods"][i]={k:m[k] for k in ("id","title","modversion","gameversion","text_files")}
    report["mods"][i]["en_keys"]=len(m["en"]);report["mods"][i]["zh_keys"]=len(m["zh"])
for name,c in CASES.items():
    root=mods[c["root"]];en=root["en"];rk=set(en);visible={k for k,v in en.items() if v.strip()}
    rows=[]
    for pid in c["patches"]:
        p=mods[pid];zk=set(p["zh"])
        rows.append({
          "patch_id":pid,"title":p["title"],"modversion":p["modversion"],"gameversion":p["gameversion"],
          "zh_keys":len(zk),"covered_all":len(rk&zk),"covered_visible":len(visible&zk),
          "all_coverage":round(len(rk&zk)/len(rk),6) if rk else None,
          "visible_coverage":round(len(visible&zk)/len(visible),6) if visible else None,
          "visible_missing_count":len(visible-zk),
          "visible_missing_english":{k:en[k] for k in sorted(visible-zk)},
          "extra_zh_count":len(zk-rk)
        })
    rows.sort(key=lambda x:(x["covered_visible"],x["covered_all"],x["zh_keys"]),reverse=True)
    # Compute union of top candidates for diagnostic only, not automatic stacking.
    union=set()
    for pid in c["patches"]:union|=set(mods[pid]["zh"])
    report["cases"][name]={
      "root_id":c["root"],"root_title":root["title"],"root_modversion":root["modversion"],"root_gameversion":root["gameversion"],
      "root_en_keys":len(rk),"root_visible_keys":len(visible),
      "patches":rows,
      "all_patch_union_visible_coverage":round(len(visible&union)/len(visible),6) if visible else None,
      "all_patch_union_missing_count":len(visible-union),
    }
(out/"TRANSLATION_CANDIDATE_COMPARISON_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"cases":report["cases"],"mods":report["mods"]},ensure_ascii=False,indent=2))
