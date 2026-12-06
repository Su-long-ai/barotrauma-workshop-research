import pathlib,sys,re,json,datetime,xml.etree.ElementTree as ET,collections

APPID="602960";ROOT_ID="3822006749";PATCH_ID="3831027736"
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
steamroot=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
base=repo/"projects"/"latest_unrestricted_cn_2026-12-07"
localdir=base/"local_support"/"QYZ_Kubek_CN_Delta_3.5.0"
out=base/"kubek_cn_audit"/"KUBEK_CN_DELTA_VALIDATION_V1.json"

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
    text_files=[]
    deps=[]
    for e in fl.iter():
        if tn(e.tag).lower()=="dependency":deps.append(dict(e.attrib))
        if tn(e.tag).lower()!="text" or not e.attrib.get("file"):continue
        p=resolve(md,e.attrib["file"]);rr=parse(p).getroot();l=lang(rr)
        if l not in d:continue
        text_files.append({"path":str(p.relative_to(md)).replace("\\","/"),"language":l})
        for n in rr.iter():
            if n is rr or len(list(n))>0:continue
            k=n.attrib.get("identifier") or tn(n.tag)
            if k in d[l]:
                raise RuntimeError(f"duplicate key within package {md.name}: {k}")
            d[l][k]="".join(n.itertext()).strip()
    return d,text_files,deps

root,_,_=maps(steamroot/ROOT_ID)
patch,_,_=maps(steamroot/PATCH_ID)
delta,files,deps=maps(localdir)
en=root["en"];old=patch["zh"];new=delta["zh"]
rk=set(en);ok=set(old);nk=set(new)
current_old=ok & rk
missing=rk-current_old
combined=current_old|nk
place_re=re.compile(r"\[[^\]]+\]")
placeholder_errors=[]
for k in sorted(nk):
    src=collections.Counter(place_re.findall(en.get(k,"")))
    dst=collections.Counter(place_re.findall(new.get(k,"")))
    if src!=dst:
        placeholder_errors.append({"key":k,"english":en.get(k,""),"chinese":new.get(k,""),"source":dict(src),"target":dict(dst)})
han=re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
no_han=[{"key":k,"chinese":new[k],"english":en.get(k,"")} for k in sorted(nk) if not han.search(new[k])]
identical=[{"key":k,"value":new[k]} for k in sorted(nk) if new[k]==en.get(k)]
dep_ids={x for d in deps for x in d.get("ids","").split(",") if x}
dep_order_ok=all(d.get("order")=="Below" for d in deps)
report={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "root_current_keys":len(rk),
 "old_patch_total_keys":len(ok),
 "old_patch_current_covered_keys":len(current_old),
 "expected_missing_keys":len(missing),
 "delta_keys":len(nk),
 "combined_current_covered_keys":len(rk & combined),
 "coverage_ratio":round(len(rk&combined)/len(rk),6) if rk else None,
 "missing_after_delta":sorted(rk-combined),
 "delta_overlap_old_current":sorted(nk&current_old),
 "delta_extra_not_root":sorted(nk-rk),
 "delta_missing_expected":sorted(missing-nk),
 "placeholder_errors":placeholder_errors,
 "delta_entries_without_han":no_han,
 "delta_entries_identical_to_english":identical,
 "text_files":files,
 "dependencies":deps,
 "dependency_ids":sorted(dep_ids),
 "dependency_order_ok":dep_order_ok,
}
report["pass"]=(
 len(rk)==298 and len(current_old)==140 and len(missing)==158 and len(nk)==158 and
 len(rk-combined)==0 and len(nk&current_old)==0 and len(nk-rk)==0 and len(missing-nk)==0 and
 not placeholder_errors and ROOT_ID in dep_ids and PATCH_ID in dep_ids and dep_order_ok and
 len(files)==10
)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
if not report["pass"]:raise SystemExit("KUBEK CN DELTA VALIDATION FAILED")
