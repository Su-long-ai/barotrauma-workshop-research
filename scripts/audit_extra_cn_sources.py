import pathlib,sys,re,json,datetime,xml.etree.ElementTree as ET,collections

APPID="602960"
CASES={
 "COL":{
   "root":"3028141718",
   "sources":["3775883833","3539441507","3235897196"]
 },
 "EK_DEFINITIVE":{
   "root":"3454053631",
   "sources":["2861028841"]
 },
 "NTCS":{
   "root":"3744761298",
   "sources":["3850130219"]
 }
}
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
steamroot=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"latest_unrestricted_cn_2026-12-07"/"extra_cn_audit"
out.mkdir(parents=True,exist_ok=True)

def tn(t):return t.split("}")[-1]
def parse(p):
    try:return ET.parse(p)
    except:return None
def resolve(md,s):
    s=(s or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return md/pathlib.PurePosixPath(s)
def detect_lang(rr,path):
    b=(" ".join(str(v) for k,v in rr.attrib.items() if k.lower() in ("language","translatedname","name"))+" "+str(path)).lower()
    if any(x in b for x in ("simplified chinese","simplifiedchinese","schinese","简体","chinese/simplified","simplified_chinese")):return "zh"
    if any(x in b for x in ("traditional chinese","traditionalchinese","tchinese","繁体","繁體")):return "zh-hant"
    if "english" in b or "/en/" in b or "\\en\\" in b:return "en"
    return "unknown"
def collect(wid):
    md=steamroot/wid; rec={"meta":{"id":wid,"title":"","gameversion":"","modversion":"","downloaded":md.exists()},"langs":collections.defaultdict(dict),"files":[]}
    fl=parse(md/"filelist.xml")
    if not fl:return rec
    rr=fl.getroot()
    rec["meta"].update({"title":rr.attrib.get("name",""),"gameversion":rr.attrib.get("gameversion",""),"modversion":rr.attrib.get("modversion","")})
    for e in rr.iter():
        if tn(e.tag).lower()!="text" or not e.attrib.get("file"):continue
        p=resolve(md,e.attrib["file"]);tt=parse(p) if p.exists() else None
        if not tt:continue
        l=detect_lang(tt.getroot(),p)
        d={}
        for n in tt.getroot().iter():
            if n is tt.getroot() or len(list(n))>0:continue
            k=n.attrib.get("identifier") or tn(n.tag)
            d[k]="".join(n.itertext()).strip()
        rec["langs"][l].update(d)
        rec["files"].append({"file":str(p.relative_to(md)).replace("\\","/"),"lang":l,"entries":len(d)})
    rec["langs"]=dict(rec["langs"])
    return rec

cache={i:collect(i) for c in CASES.values() for i in [c["root"],*c["sources"]]}
report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"cases":{},"mods":{i:r["meta"] for i,r in cache.items()}}
for name,c in CASES.items():
    root=cache[c["root"]]
    en={}
    # Prefer explicit English; if root has only unknown text files, use them as source text too.
    en.update(root["langs"].get("en",{}))
    for k,v in root["langs"].get("unknown",{}).items():
        en.setdefault(k,v)
    rk=set(en); visible={k for k,v in en.items() if v.strip()}
    merged={};provenance={};sources={}
    for sid in c["sources"]:
        src=cache[sid];zh={}
        zh.update(src["langs"].get("zh",{}))
        # For a Chinese-only translation pack with unidentified language attrs, use unknown files containing Chinese chars.
        for k,v in src["langs"].get("unknown",{}).items():
            if re.search(r"[\u4e00-\u9fff]",v):zh.setdefault(k,v)
        zk=set(zh); overlap=rk&zk; vover=visible&zk
        add=0
        for k,v in zh.items():
            if k in rk and k not in merged:
                merged[k]=v;provenance[k]=sid;add+=1
        sources[sid]={
          "meta":src["meta"],"zh_keys":len(zk),"root_overlap":len(overlap),
          "root_visible_overlap":len(vover),
          "all_coverage":round(len(overlap)/len(rk),6) if rk else None,
          "visible_coverage":round(len(vover)/len(visible),6) if visible else None,
          "additional_over_previous":add
        }
    mk=set(merged);miss=sorted(visible-mk)
    report["cases"][name]={
      "root":root["meta"],"root_keys":len(rk),"root_visible_keys":len(visible),
      "sources":sources,
      "merged_covered":len(rk&mk),
      "merged_visible_covered":len(visible&mk),
      "merged_all_coverage":round(len(rk&mk)/len(rk),6) if rk else None,
      "merged_visible_coverage":round(len(visible&mk)/len(visible),6) if visible else None,
      "visible_missing_count":len(miss),
      "visible_missing_english":{k:en[k] for k in miss},
      "reused_entries":{k:{"source":provenance[k],"zh":merged[k]} for k in sorted(merged)}
    }
(out/"EXTRA_CN_AUDIT_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({name:{k:v for k,v in rec.items() if k not in ("visible_missing_english","reused_entries")} for name,rec in report["cases"].items()},ensure_ascii=False,indent=2))
