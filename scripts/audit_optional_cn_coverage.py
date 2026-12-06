import pathlib,sys,re,json,datetime,xml.etree.ElementTree as ET

APPID="602960"
CASES={
"BAROVERHAUL":{"root":"3279470465","patch":"3272104490"},
"TACTICAL_SONAR":{"root":"3755729681","patch":"3816533832"},
"BETTER_HEALTH_UI":{"root":"3231293294","patch":"3638836658"},
"BAROTRAUMA_3D":{"root":"3847199015","patch":"3850639038"},
"REAL_SONAR":{"root":"3846673823","builtin":True},
"EK_ARMORY":{"root":"2995424153","builtin":True},
"EK_GUNNERY":{"root":"3000949045","builtin":True},
"EK_UTILITIES":{"root":"3008781099","builtin":True},
}
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
steamroot=steamlib/"steamapps"/"workshop"/"content"/APPID
repo_root=pathlib.Path(__file__).resolve().parents[1]
out=repo_root/"projects"/"latest_unrestricted_cn_2026-12-07"/"optional_cn_coverage"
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
    if any(x in b for x in ("simplified chinese","simplifiedchinese","简体")):return "zh"
    if "english" in b:return "en"
    return "other"
def maps(wid):
    md=steamroot/wid
    result={"en":{},"zh":{}}
    fl=parse(md/"filelist.xml")
    if not fl:return result
    for e in fl.getroot().iter():
        if tn(e.tag).lower()!="text" or not e.attrib.get("file"):continue
        p=resolve(md,e.attrib["file"]);tt=parse(p) if p.exists() else None
        if not tt:continue
        l=lang(tt.getroot())
        if l not in result:continue
        for n in tt.getroot().iter():
            if n is tt.getroot() or len(list(n))>0:continue
            k=n.attrib.get("identifier") or tn(n.tag)
            result[l][k]="".join(n.itertext()).strip()
    return result
def metadata(wid):
    md=steamroot/wid;fl=parse(md/"filelist.xml")
    if not fl:return {}
    r=fl.getroot()
    return {"title":r.attrib.get("name",""),"gameversion":r.attrib.get("gameversion",""),"modversion":r.attrib.get("modversion","")}

report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"cases":{}}
for name,c in CASES.items():
    rm=maps(c["root"]);en=rm["en"];rk=set(en);visible={k for k,v in en.items() if v.strip()}
    if c.get("builtin"):
        zh=rm["zh"];source="builtin"
        srcmeta=metadata(c["root"])
    else:
        pm=maps(c["patch"]);zh=pm["zh"];source="patch"
        srcmeta=metadata(c["patch"])
    zk=set(zh)
    miss=sorted(rk-zk);vmiss=sorted(visible-zk)
    rec={
      "root_id":c["root"],"root":metadata(c["root"]),
      "zh_source":source,"zh_source_id":c["root"] if c.get("builtin") else c["patch"],
      "zh_source_meta":srcmeta,
      "root_en_keys":len(rk),"root_visible_en_keys":len(visible),"zh_keys":len(zk),
      "all_coverage":round(len(rk&zk)/len(rk),6) if rk else None,
      "visible_coverage":round(len(visible&zk)/len(visible),6) if visible else None,
      "missing_count":len(miss),"visible_missing_count":len(vmiss),
      "visible_missing_english":{k:en[k] for k in vmiss},
      "extra_zh_count":len(zk-rk)
    }
    report["cases"][name]=rec
(out/"OPTIONAL_CN_COVERAGE_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
