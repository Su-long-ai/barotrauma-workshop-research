import pathlib,sys,re,json,hashlib,collections,xml.etree.ElementTree as ET,datetime

APPID="602960"; IDS=["2764968387","2852411866"]
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
root=steamlib/"steamapps"/"workshop"/"content"/APPID
repo_root=pathlib.Path(__file__).resolve().parents[1]
out=repo_root/"projects"/"latest_unrestricted_cn_2026-12-07"/"conflict_audit"
out.mkdir(parents=True,exist_ok=True)

def tn(t):return t.split("}")[-1]
def parse(p):
    try:return ET.parse(p)
    except:return None
def resolve(md,s):
    s=(s or "").replace("\\","/")
    s=re.sub(r"^%ModDir%/?","",s,flags=re.I)
    return md/pathlib.PurePosixPath(s)

def normalized_hash(el):
    # structure+attributes only; omit long text to avoid copying content
    def rec(x):
        return [tn(x.tag), sorted((str(k),str(v)) for k,v in x.attrib.items()), [rec(c) for c in list(x)]]
    b=json.dumps(rec(el),ensure_ascii=False,separators=(",",":")).encode()
    return hashlib.sha256(b).hexdigest()

def signature(el):
    attrs=el.attrib
    keep={}
    for k in ["identifier","job","jobidentifier","name","from","to","setidentifier","faction","tag","tags","amount","count"]:
        if k in attrs:keep[k]=attrs[k]
    return {"tag":tn(el.tag),"attrs":keep}

report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"targets":{}}
for wid in IDS:
    md=root/wid
    fl=parse(md/"filelist.xml")
    rec={"id":wid,"title":"","matches":[]}
    if not fl:
        report["targets"][wid]=rec;continue
    fr=fl.getroot();rec["title"]=fr.attrib.get("name","")
    filemap=collections.defaultdict(list)
    for e in fr.iter():
        if e.attrib.get("file"):
            filemap[resolve(md,e.attrib["file"])].append(tn(e.tag))
    for p,types in filemap.items():
        if not p.exists() or p.suffix.lower()!=".xml":continue
        tr=parse(p)
        if not tr:continue
        for el in tr.getroot().iter():
            if tn(el.tag).lower()=="npcset" and el.attrib.get("identifier","").lower()=="outpostnpcs1":
                descendants=list(el.iter())
                tag_counts=collections.Counter(tn(x.tag) for x in descendants)
                identifiers=collections.Counter(
                    x.attrib.get("identifier","") for x in descendants if x.attrib.get("identifier"))
                jobs=collections.Counter()
                itemrefs=collections.Counter()
                for x in descendants:
                    attrs=x.attrib
                    for k in ("job","jobidentifier"):
                        if attrs.get(k):jobs[attrs[k]]+=1
                    if tn(x.tag).lower()=="item" and attrs.get("identifier"):itemrefs[attrs["identifier"]]+=1
                rec["matches"].append({
                  "file":str(p.relative_to(md)).replace("\\","/"),
                  "filelist_types":types,
                  "attrs":el.attrib,
                  "structure_sha256":normalized_hash(el),
                  "descendant_count":len(descendants),
                  "tag_counts":dict(tag_counts),
                  "identifiers":identifiers.most_common(100),
                  "jobs":jobs.most_common(100),
                  "itemrefs":itemrefs.most_common(150),
                  "first_level":[signature(x) for x in list(el)[:80]],
                })
    report["targets"][wid]=rec

# Compare selected identifier/job/item sets.
a=report["targets"]["2764968387"]["matches"]
b=report["targets"]["2852411866"]["matches"]
def unions(ms,key):
    if key=="identifiers":
        return set(k for m in ms for k,n in m.get(key,[]))
    if key=="jobs":
        return set(k for m in ms for k,n in m.get(key,[]))
    if key=="itemrefs":
        return set(k for m in ms for k,n in m.get(key,[]))
    return set()
comp={}
for key in ("identifiers","jobs","itemrefs"):
    aa=unions(a,key);bb=unions(b,key)
    comp[key]={
      "ea_count":len(aa),"tsm_count":len(bb),"intersection_count":len(aa&bb),
      "ea_only":sorted(aa-bb),"tsm_only":sorted(bb-aa),"intersection":sorted(aa&bb)
    }
report["comparison"]=comp
(out/"EA_TSM_OUTPOSTNPCS1_SUMMARY.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
