import pathlib,sys,re,json,datetime,xml.etree.ElementTree as ET,collections

APPID="602960"
IDS=["2518816103","3073925793","3670770154","2764968387","3736991687"]
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
rootdir=steamlib/"steamapps"/"workshop"/"content"/APPID
repo_root=pathlib.Path(__file__).resolve().parents[1]
out=repo_root/"projects"/"latest_unrestricted_cn_2026-12-07"/"language_file_audit"
out.mkdir(parents=True,exist_ok=True)

def tagname(t):return t.split("}")[-1]
def parse(path):
    try:return ET.parse(path)
    except:return None
def resolve(moddir,s):
    s=(s or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return moddir/pathlib.PurePosixPath(s)
def lang_of(root):
    blob=" ".join(str(v) for k,v in root.attrib.items() if k.lower() in ("language","translatedname","name")).lower()
    if any(x in blob for x in ("simplifiedchinese","simplified chinese","schinese","简体","chinese (simplified)")):return "zh-Hans"
    if "english" in blob:return "en"
    if "chinese" in blob:return "zh"
    return blob[:100] or "unknown"
def entries_from_file(p):
    tr=parse(p)
    if not tr:return "",{}
    rr=tr.getroot();lang=lang_of(rr);d={}
    for el in rr.iter():
        if el is rr or len(list(el))>0:continue
        key=el.attrib.get("identifier") or tagname(el.tag)
        val="".join(el.itertext()).strip()
        if key:d[key]=val
    return lang,d
def collect(wid):
    moddir=rootdir/wid
    rec={"id":wid,"title":"","gameversion":"","modversion":"","langs":collections.defaultdict(dict),"text_files":[]}
    fl=moddir/"filelist.xml"
    tr=parse(fl)
    if not tr:return rec
    r=tr.getroot();rec["title"]=r.attrib.get("name","");rec["gameversion"]=r.attrib.get("gameversion","");rec["modversion"]=r.attrib.get("modversion","")
    paths=[]
    for el in r.iter():
        if tagname(el.tag).lower()=="text" and el.attrib.get("file"):
            paths.append(resolve(moddir,el.attrib["file"]))
    for p in paths:
        lang,d=entries_from_file(p)
        rec["text_files"].append({"path":str(p.relative_to(moddir)).replace("\\","/"),"lang":lang,"entries":len(d)})
        rec["langs"][lang].update(d)
    rec["langs"]={k:v for k,v in rec["langs"].items()}
    return rec

mods={wid:collect(wid) for wid in IDS}
han=re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
latin=re.compile(r"[A-Za-z]")

def metrics(d):
    vals=list(d.values())
    text="\n".join(vals)
    han_n=len(han.findall(text));lat_n=len(latin.findall(text))
    nonempty=sum(bool(v.strip()) for v in vals)
    chinese_entries=sum(bool(han.search(v)) for v in vals)
    return {
      "keys":len(d),"nonempty":nonempty,"entries_with_han":chinese_entries,
      "entries_with_han_ratio":round(chinese_entries/len(d),6) if d else None,
      "han_chars":han_n,"latin_chars":lat_n,
      "han_to_han_plus_latin":round(han_n/(han_n+lat_n),6) if han_n+lat_n else None,
      "samples":[{"key":k,"value":v[:300]} for k,v in list(d.items())[:20]]
    }

report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"mods":{}}
for wid,m in mods.items():
    report["mods"][wid]={
      "title":m["title"],"gameversion":m["gameversion"],"modversion":m["modversion"],
      "text_files":m["text_files"],"language_metrics":{k:metrics(v) for k,v in m["langs"].items()}
    }

def compare(root,patch):
    ren=mods[root]["langs"].get("en",{})
    rzh=mods[root]["langs"].get("zh-Hans",{}) or mods[root]["langs"].get("zh",{})
    pzh=mods[patch]["langs"].get("zh-Hans",{}) or mods[patch]["langs"].get("zh",{})
    rk=set(ren);bk=set(rzh);pk=set(pzh)
    common_zh=set(ren)&set(rzh)
    identical=sum(1 for k in common_zh if re.sub(r"\s+"," ",ren[k]).strip()==re.sub(r"\s+"," ",rzh[k]).strip())
    return {
      "root":root,"patch":patch,
      "root_en_keys":len(rk),
      "root_builtin_zh_keys":len(bk),
      "root_builtin_zh_coverage":round(len(rk&bk)/len(rk),6) if rk else None,
      "root_builtin_zh_identical_to_en":identical,
      "patch_zh_keys":len(pk),
      "patch_coverage":round(len(rk&pk)/len(rk),6) if rk else None,
      "patch_missing":sorted(rk-pk),
      "patch_missing_english":{k:ren.get(k,"") for k in sorted(rk-pk)},
      "patch_extra_count":len(pk-rk),
    }

report["comparisons"]={
 "EA_current_patch":compare("2764968387","3736991687"),
 "BT_patch_3073925793":compare("2518816103","3073925793"),
 "BT_patch_3670770154":compare("2518816103","3670770154"),
}
# BT patch union and conflicting overlapping translated values.
ren=mods["2518816103"]["langs"].get("en",{})
p1=mods["3073925793"]["langs"].get("zh-Hans",{}) or mods["3073925793"]["langs"].get("zh",{})
p2=mods["3670770154"]["langs"].get("zh-Hans",{}) or mods["3670770154"]["langs"].get("zh",{})
rk=set(ren);u=set(p1)|set(p2);common=set(p1)&set(p2)
conf=[k for k in common if re.sub(r"\s+"," ",p1[k]).strip()!=re.sub(r"\s+"," ",p2[k]).strip()]
report["barotraumatic_patch_union"]={
  "root_en_keys":len(rk),"patch_union_keys":len(u),
  "union_coverage":round(len(rk&u)/len(rk),6) if rk else None,
  "union_missing":sorted(rk-u),
  "union_missing_english":{k:ren.get(k,"") for k in sorted(rk-u)},
  "overlap_keys":len(common),"different_overlap_values":len(conf),
  "different_overlap_samples":[{"key":k,"patch307":p1[k][:220],"patch367":p2[k][:220]} for k in conf[:40]]
}

(out/"LANGUAGE_FILE_AUDIT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({
 "mods":{wid:{"title":m["title"],"gameversion":m["gameversion"],"langs":{k:metrics(v) for k,v in m["langs"].items()}} for wid,m in mods.items()},
 "comparisons":report["comparisons"],
 "bt_union":report["barotraumatic_patch_union"]
},ensure_ascii=False,indent=2))
