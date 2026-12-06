import pathlib,sys,re,json,datetime,xml.etree.ElementTree as ET,collections

APPID="602960"
CASES={
 "EA":{"root":"2764968387","upstream":"3736991687","local":"QYZ_EA_CN_Delta_1.45","root_ids":["2764968387","3736991687"]},
 "BT":{"root":"2518816103","upstream":"3073925793","local":"QYZ_BT_CN_Delta_1.0.282","root_ids":["2518816103","3073925793"]},
 "BHU":{"root":"3231293294","upstream":"3638836658","local":"QYZ_BetterHealthUI_CN_Delta_2.3.0.2","root_ids":["3231293294","3638836658"]},
 "EK_ARMORY":{"root":"2995424153","upstream":None,"local":"QYZ_EK_Armory_CN_Delta_1.0.83","root_ids":["2995424153"]},
 "EK_GUNNERY":{"root":"3000949045","upstream":None,"local":"QYZ_EK_Gunnery_CN_Delta_1.0.39","root_ids":["3000949045"]},
 "EK_UTILITIES":{"root":"3008781099","upstream":None,"local":"QYZ_EK_Utilities_CN_Delta_1.0.50","root_ids":["3008781099"]},
 "KUBEK":{"root":"3822006749","upstream":"3847136078","local":"QYZ_Kubek_CN_Delta_3.5.0","root_ids":["3822006749","3847136078"]},
 "COL":{"root":"3028141718","upstream":"3775883833","local":"QYZ_COL_CN_Delta_1.2","root_ids":["3028141718","3775883833"],"include_unknown_root":True},
 "NTCS":{"root":"3744761298","upstream":"3850130219","local":"QYZ_NTCS_CN_Delta_2.0.18","root_ids":["3744761298","3850130219"],"include_unknown_root":True},
}
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
steamroot=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
support=repo/"projects"/"latest_unrestricted_cn_2026-12-07"/"local_support"
out=support/"ALL_VALIDATION_V2.json"

def tn(t):return t.split("}")[-1]
def parse(p):
    try:return ET.parse(p)
    except Exception:return None
def resolve(md,s):
    s=(s or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return md/pathlib.PurePosixPath(s)
def detect_lang(rr,path):
    b=(" ".join(str(v) for k,v in rr.attrib.items() if k.lower() in ("language","translatedname","name"))+" "+str(path)).lower()
    if any(x in b for x in ("simplified chinese","simplifiedchinese","schinese","简体","chinese/simplified")):return "zh"
    if "english" in b:return "en"
    return "unknown"
def text_maps_dir(md):
    res=collections.defaultdict(dict);fl=parse(md/"filelist.xml")
    if not fl:return res
    for e in fl.getroot().iter():
        if tn(e.tag).lower()!="text" or not e.attrib.get("file"):continue
        p=resolve(md,e.attrib["file"]); tt=parse(p) if p.exists() else None
        if not tt:continue
        l=detect_lang(tt.getroot(),p)
        for n in tt.getroot().iter():
            if n is tt.getroot() or len(list(n))>0:continue
            k=n.attrib.get("identifier") or tn(n.tag)
            res[l][k]="".join(n.itertext()).strip()
    return res
def meta(md):
    fl=parse(md/"filelist.xml")
    if not fl:return {}
    r=fl.getroot()
    return {"name":r.attrib.get("name",""),"modversion":r.attrib.get("modversion",""),"gameversion":r.attrib.get("gameversion",""),
            "dependencies":[dict(x.attrib) for x in r.iter() if tn(x.tag).lower()=="dependency"]}
def expected_dependency_ids(localmeta):
    return [x.get("ids","") for x in localmeta.get("dependencies",[]) if x.get("isoptional","False").lower()!="true"]

def placeholders(s):
    s=s or ""
    pats=[
      r"\[[A-Za-z0-9_.:-]+\]",
      r"\{[A-Za-z0-9_.:-]+\}",
      r"%[0-9.]*[sdifq]",
      r"‖(?:color:[^‖]+|end)‖",
    ]
    out=[]
    for p in pats: out.extend(re.findall(p,s))
    return sorted(out)

report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"cases":{}}
overall=True
for name,c in CASES.items():
    rootdir=steamroot/c["root"]; rootmap=text_maps_dir(rootdir)
    en=dict(rootmap.get("en",{}))
    if c.get("include_unknown_root"):
        for k,v in rootmap.get("unknown",{}).items():en.setdefault(k,v)
    visible={k for k,v in en.items() if v.strip()}
    basezh=dict(rootmap.get("zh",{}))
    upstream={}
    if c.get("upstream"):
        um=text_maps_dir(steamroot/c["upstream"])
        upstream.update(um.get("zh",{}))
        # Chinese-only packs sometimes omit proper language metadata.
        for k,v in um.get("unknown",{}).items():
            if re.search(r"[\u4e00-\u9fff]",v):upstream.setdefault(k,v)
    ldir=support/c["local"]; lm=text_maps_dir(ldir)
    localzh=dict(lm.get("zh",{}))
    if not localzh:
        for k,v in lm.get("unknown",{}).items():
            if re.search(r"[\u4e00-\u9fff]",v):localzh[k]=v
    existing=set(basezh)|set(upstream); lk=set(localzh)
    combined=existing|lk
    missing=sorted(visible-combined)
    overlap=sorted(lk&existing)
    extra=sorted(lk-set(en))
    localmeta=meta(ldir)
    deps=localmeta.get("dependencies",[])
    dep_ids=set(expected_dependency_ids(localmeta))
    expected=set(c["root_ids"])
    dep_order_ok=all(x.get("order")=="Below" for x in deps if x.get("ids") in expected)
    deps_ok=expected.issubset(dep_ids) and dep_order_ok
    placeholder_errors=[]
    english_residue=[]
    for k,v in localzh.items():
        src=en.get(k,"")
        if placeholders(src)!=placeholders(v):
            placeholder_errors.append({"key":k,"source":placeholders(src),"translation":placeholders(v),"source_text":src,"translation_text":v})
        if re.search(r"[A-Za-z]{3,}",v) and not re.search(r"[\u3400-\u9fff]",v):
            english_residue.append({"key":k,"value":v})
    ok=(not missing and not overlap and not extra and deps_ok and not placeholder_errors)
    overall=overall and ok
    report["cases"][name]={
      "root":meta(rootdir),"upstream":meta(steamroot/c["upstream"]) if c.get("upstream") else None,
      "local":localmeta,"visible_root_keys":len(visible),"existing_zh_keys":len(existing),
      "local_delta_keys":len(lk),"combined_visible_coverage":round(len(visible&combined)/len(visible),6) if visible else None,
      "visible_missing":missing,"delta_overlap_existing":overlap,"delta_extra_not_root":extra,
      "dependency_ids":sorted(dep_ids),"expected_dependency_ids":sorted(expected),"dependency_order_ok":dep_order_ok,
      "placeholder_errors":placeholder_errors,
      "english_residue":english_residue,
      "pass":ok
    }
report["pass"]=overall
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"pass":overall,"cases":{k:{"coverage":v["combined_visible_coverage"],"missing":len(v["visible_missing"]),"overlap":len(v["delta_overlap_existing"]),"extra":len(v["delta_extra_not_root"]),"placeholder_errors":len(v["placeholder_errors"]),"english_residue":len(v["english_residue"]),"deps_ok":v["dependency_ids"]==v["expected_dependency_ids"] and v["dependency_order_ok"],"pass":v["pass"]} for k,v in report["cases"].items()}},ensure_ascii=False,indent=2))
if not overall: raise SystemExit(2)
