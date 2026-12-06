import pathlib,sys,re,json,datetime,xml.etree.ElementTree as ET

APPID="602960"
CASES={
"BetterHealthUI":{"root":"3231293294","upstream":"3638836658","local":"QYZ_BetterHealthUI_CN_Delta_2.3.0.2"},
"EK_Armory":{"root":"2995424153","upstream":None,"local":"QYZ_EK_Armory_CN_Delta_1.0.83"},
"EK_Gunnery":{"root":"3000949045","upstream":None,"local":"QYZ_EK_Gunnery_CN_Delta_1.0.39"},
"EK_Utilities":{"root":"3008781099","upstream":None,"local":"QYZ_EK_Utilities_CN_Delta_1.0.50"},
}
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
steamroot=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
base=repo/"projects"/"latest_unrestricted_cn_2026-12-07"
out=base/"local_support"/"OPTIONAL_VALIDATION_V1.json"

def tn(t):return t.split("}")[-1]
def parse(p):return ET.parse(p)
def resolve(md,s):
    s=(s or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return md/pathlib.PurePosixPath(s)
def lang(rr):
    b=" ".join(str(v) for k,v in rr.attrib.items() if k.lower() in ("language","translatedname","name")).lower()
    if any(x in b for x in ("simplified chinese","simplifiedchinese","简体")):return "zh"
    if "english" in b:return "en"
    return "other"
def maps(md):
    d={"en":{},"zh":{}}
    fl=parse(md/"filelist.xml").getroot()
    for e in fl.iter():
        if tn(e.tag).lower()!="text" or not e.attrib.get("file"):continue
        p=resolve(md,e.attrib["file"])
        if not p.exists():continue
        rr=parse(p).getroot();l=lang(rr)
        if l not in d:continue
        for n in rr.iter():
            if n is rr or len(list(n))>0:continue
            k=n.attrib.get("identifier") or tn(n.tag)
            d[l][k]="".join(n.itertext()).strip()
    return d
def deps(md):
    rr=parse(md/"filelist.xml").getroot()
    return [dict(n.attrib) for n in rr.iter() if tn(n.tag).lower()=="dependency"]

report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"cases":{},"pass":True}
for name,c in CASES.items():
    rootmaps=maps(steamroot/c["root"]); en=rootmaps["en"]; built=rootmaps["zh"]
    up={}
    if c["upstream"]: up=maps(steamroot/c["upstream"])["zh"]
    localdir=base/"local_support"/c["local"]; delta=maps(localdir)["zh"]; ds=deps(localdir)
    rk=set(en);visible={k for k,v in en.items() if v.strip()}; existing=set(built)|set(up); combined=existing|set(delta)
    overlap=set(delta)&existing
    dep_ids={x for d in ds for x in d.get("ids","").split(",") if x}
    expected={c["root"]}|({c["upstream"]} if c["upstream"] else set())
    rec={
      "root_keys":len(rk),"visible_root_keys":len(visible),
      "builtin_zh_keys":len(built),"upstream_zh_keys":len(up),"local_delta_keys":len(delta),
      "visible_coverage":round(len(visible&combined)/len(visible),6) if visible else None,
      "visible_missing":sorted(visible-combined),
      "delta_overlap_existing":sorted(overlap),
      "delta_extra_not_root":sorted(set(delta)-rk),
      "dependencies":ds,
      "dependency_ids":sorted(dep_ids),
    }
    rec["pass"]=(not rec["visible_missing"] and not overlap and not rec["delta_extra_not_root"] and expected.issubset(dep_ids)
                 and all(d.get("order")=="Below" for d in ds))
    report["cases"][name]=rec;report["pass"] &= rec["pass"]
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
if not report["pass"]: raise SystemExit("OPTIONAL DELTA VALIDATION FAILED")
