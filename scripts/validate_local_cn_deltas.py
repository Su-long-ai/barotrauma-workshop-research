import pathlib,sys,re,json,datetime,xml.etree.ElementTree as ET

APPID="602960"
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
repo_root=pathlib.Path(__file__).resolve().parents[1]
steamroot=steamlib/"steamapps"/"workshop"/"content"/APPID
base=repo_root/"projects"/"latest_unrestricted_cn_2026-12-07"
out=base/"local_support"/"VALIDATION_V1.json"

def tag(t): return t.split("}")[-1]
def parse(p): return ET.parse(p)
def resolve(md,s):
    s=(s or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return md/pathlib.PurePosixPath(s)
def lang_map_from_mod(md, wanted):
    fl=parse(md/"filelist.xml").getroot()
    result={}
    for el in fl.iter():
        if tag(el.tag).lower()!="text" or not el.attrib.get("file"): continue
        p=resolve(md,el.attrib["file"])
        if not p.exists(): continue
        rr=parse(p).getroot()
        blob=" ".join(str(v) for k,v in rr.attrib.items() if k.lower() in ("language","translatedname","name")).lower()
        is_en="english" in blob
        is_zh=any(x in blob for x in ("simplified chinese","simplifiedchinese","简体"))
        if wanted=="en" and not is_en: continue
        if wanted=="zh" and not is_zh: continue
        for n in rr.iter():
            if n is rr or len(list(n))>0: continue
            k=n.attrib.get("identifier") or tag(n.tag)
            result[k]="".join(n.itertext()).strip()
    return result
def local_map(path):
    rr=parse(path).getroot();d={}
    for n in rr.iter():
        if n is rr or len(list(n))>0: continue
        k=n.attrib.get("identifier") or tag(n.tag)
        d[k]="".join(n.itertext()).strip()
    return d
def dependencies(path):
    rr=parse(path).getroot();out=[]
    for n in rr.iter():
        if tag(n.tag).lower()=="dependency":out.append(dict(n.attrib))
    return out

cases={
"EA":{
 "root":steamroot/"2764968387","patch":steamroot/"3736991687",
 "local_dir":base/"local_support"/"QYZ_EA_CN_Delta_1.45",
 "expected_root":"2764968387","expected_patch":"3736991687"
},
"Barotraumatic":{
 "root":steamroot/"2518816103","patch":steamroot/"3073925793",
 "local_dir":base/"local_support"/"QYZ_BT_CN_Delta_1.0.282",
 "expected_root":"2518816103","expected_patch":"3073925793"
}}
report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"cases":{},"pass":True}
for name,c in cases.items():
    en=lang_map_from_mod(c["root"],"en")
    up=lang_map_from_mod(c["patch"],"zh")
    delta=local_map(c["local_dir"]/"Texts"/"SimplifiedChinese.xml")
    visible={k for k,v in en.items() if v.strip()}
    allkeys=set(en)
    u=set(up)|set(delta)
    overlap=set(up)&set(delta)
    dep=dependencies(c["local_dir"]/"filelist.xml")
    dep_ids={x for d in dep for x in d.get("ids","").split(",") if x}
    dep_orders={d.get("order") for d in dep}
    rec={
      "root_keys":len(allkeys),"visible_root_keys":len(visible),
      "upstream_patch_keys":len(up),"local_delta_keys":len(delta),
      "delta_overlap_with_upstream_count":len(overlap),"delta_overlap_with_upstream":sorted(overlap),
      "all_key_coverage":round(len(allkeys&u)/len(allkeys),6) if allkeys else None,
      "visible_key_coverage":round(len(visible&u)/len(visible),6) if visible else None,
      "all_missing":sorted(allkeys-u),
      "visible_missing":sorted(visible-u),
      "delta_extra_not_in_root":sorted(set(delta)-allkeys),
      "dependencies":dep,
      "dependency_ids":sorted(dep_ids),
      "dependency_orders":sorted(x for x in dep_orders if x),
    }
    rec["pass"]=(
      len(rec["visible_missing"])==0 and
      len(rec["delta_extra_not_in_root"])==0 and
      len(overlap)==0 and
      c["expected_root"] in dep_ids and c["expected_patch"] in dep_ids and
      dep_orders=={"Below"}
    )
    report["cases"][name]=rec
    report["pass"]=report["pass"] and rec["pass"]

out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
if not report["pass"]:
    raise SystemExit("LOCAL DELTA VALIDATION FAILED")
