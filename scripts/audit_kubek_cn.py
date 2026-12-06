import pathlib,sys,re,json,datetime,xml.etree.ElementTree as ET,collections

APPID="602960"; ROOT_ID="3822006749"; PATCH_ID="3831027736"
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
steamroot=steamlib/"steamapps"/"workshop"/"content"/APPID
repo_root=pathlib.Path(__file__).resolve().parents[1]
out=repo_root/"projects"/"latest_unrestricted_cn_2026-12-07"/"kubek_cn_audit"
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
    if "english" in b:return "en"
    if "chinese" in b:return "zh"
    return "unknown"
def collect(wid):
    md=steamroot/wid
    files=[p for p in md.rglob("*") if p.is_file()] if md.exists() else []
    rec={"id":wid,"title":"","gameversion":"","modversion":"","dependencies":[],"langs":collections.defaultdict(dict),
         "text_files":[],"cs_files":[],"lua_files":[],"json_files":[],"file_count":len(files),"size_bytes":sum(p.stat().st_size for p in files)}
    fl=parse(md/"filelist.xml")
    if fl:
        rr=fl.getroot();rec["title"]=rr.attrib.get("name","");rec["gameversion"]=rr.attrib.get("gameversion","");rec["modversion"]=rr.attrib.get("modversion","")
        for e in rr.iter():
            if tn(e.tag).lower()=="dependency":rec["dependencies"].append(dict(e.attrib))
            if tn(e.tag).lower()=="text" and e.attrib.get("file"):
                p=resolve(md,e.attrib["file"])
                tt=parse(p) if p.exists() else None
                if not tt:continue
                l=lang(tt.getroot());d={}
                for x in tt.getroot().iter():
                    if x is tt.getroot() or len(list(x))>0:continue
                    k=x.attrib.get("identifier") or tn(x.tag)
                    d[k]="".join(x.itertext()).strip()
                rec["langs"][l].update(d)
                rec["text_files"].append({"file":str(p.relative_to(md)).replace("\\","/"),"language":l,"entries":len(d)})
    for p in files:
        rel=str(p.relative_to(md)).replace("\\","/")
        if p.suffix.lower()==".cs":rec["cs_files"].append(rel)
        elif p.suffix.lower()==".lua":rec["lua_files"].append(rel)
        elif p.suffix.lower()==".json":rec["json_files"].append(rel)
    rec["langs"]=dict(rec["langs"])
    return rec

root=collect(ROOT_ID);patch=collect(PATCH_ID)
en=root["langs"].get("en",{})
builtin=root["langs"].get("zh-Hans",{}) or root["langs"].get("zh",{})
pzh=patch["langs"].get("zh-Hans",{}) or patch["langs"].get("zh",{})
rk=set(en);pk=set(pzh);bk=set(builtin)
missing=sorted(rk-pk)
visible_missing=[k for k in missing if en.get(k,"").strip()]

# Scan code for likely user-facing string literals; this is heuristic, not a translation verdict.
def code_strings(wid):
    md=steamroot/wid
    out=[]
    string_re=re.compile(r'(?<![A-Za-z0-9_])["\']([^"\'\n]{4,140})["\']')
    skip=re.compile(r'^[A-Za-z0-9_.:/\\{}<>\[\](),+*?=!\-]+$')
    for p in md.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in (".cs",".lua"):continue
        try:
            txt=p.read_text(encoding="utf-8",errors="ignore")
        except:continue
        for m in string_re.finditer(txt):
            s=m.group(1).strip()
            if skip.match(s):continue
            if any(x in s.lower() for x in ("http://","https://","identifier","filepath")):continue
            if re.search(r"[A-Za-z]{3}",s):
                out.append({"file":str(p.relative_to(md)).replace("\\","/"),"text":s})
    # unique
    seen=set();uniq=[]
    for x in out:
        key=(x["file"],x["text"])
        if key not in seen:seen.add(key);uniq.append(x)
    return uniq

strings=code_strings(ROOT_ID)
report={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "root":{"id":ROOT_ID,"title":root["title"],"gameversion":root["gameversion"],"modversion":root["modversion"],
         "dependencies":root["dependencies"],"text_files":root["text_files"],"cs_files":root["cs_files"],"lua_files":root["lua_files"]},
 "patch":{"id":PATCH_ID,"title":patch["title"],"gameversion":patch["gameversion"],"modversion":patch["modversion"],
          "dependencies":patch["dependencies"],"text_files":patch["text_files"]},
 "coverage":{
   "root_en_keys":len(rk),"root_builtin_zh_keys":len(bk),"patch_zh_keys":len(pk),
   "patch_covered_root_keys":len(rk&pk),
   "patch_coverage":round(len(rk&pk)/len(rk),6) if rk else None,
   "missing_count":len(missing),"visible_missing_count":len(visible_missing),
   "visible_missing_english":{k:en[k] for k in visible_missing},
   "patch_extra_count":len(pk-rk)
 },
 "code_string_candidates_count":len(strings),
 "code_string_candidates":strings[:1200]
}
(out/"KUBEK_CN_AUDIT_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="code_string_candidates"},ensure_ascii=False,indent=2))
print("CODE_STRING_CANDIDATES",len(strings))
