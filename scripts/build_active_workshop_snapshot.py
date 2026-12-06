import argparse,csv,datetime,hashlib,json,pathlib,sys,xml.etree.ElementTree as ET

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

APPID="602960"
RELEVANT_EXT={".xml",".lua",".cs",".dll",".json",".txt",".cfg",".ini"}

def sha_file(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()

def digest_entries(entries):
    h=hashlib.sha256()
    for rel,sha,size in sorted(entries):
        h.update(rel.replace("\\","/").encode("utf-8","surrogatepass"))
        h.update(b"\0");h.update(sha.encode());h.update(b"\0");h.update(str(size).encode());h.update(b"\n")
    return h.hexdigest()

def fingerprint(moddir):
    fl=moddir/"filelist.xml"
    meta={"name":"","modversion":"","gameversion":""}
    text_refs=set()
    if fl.exists():
        try:
            r=ET.parse(fl).getroot()
            meta={k:r.attrib.get(k,"") for k in ("name","modversion","gameversion")}
            for e in r.iter():
                if e.tag.split("}")[-1].lower()=="text" and e.attrib.get("file"):
                    s=e.attrib["file"].replace("\\","/")
                    if s.lower().startswith("%moddir%/"):s=s[len("%ModDir%/"):]
                    text_refs.add(s.lower())
        except Exception: pass

    all_entries=[];xml_entries=[];code_entries=[];text_entries=[]
    for p in sorted(moddir.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in RELEVANT_EXT: continue
        rel=str(p.relative_to(moddir)).replace("\\","/")
        size=p.stat().st_size; sh=sha_file(p)
        e=(rel,sh,size);all_entries.append(e)
        if p.suffix.lower()==".xml":xml_entries.append(e)
        if p.suffix.lower() in {".lua",".cs",".dll"}:code_entries.append(e)
        low=rel.lower()
        if low in text_refs or any(x in low for x in ("text","localiz","language","lang/","lang\\")):
            text_entries.append(e)
    return {
      **meta,
      "filelist_sha256":sha_file(fl) if fl.exists() else "",
      "relevant_file_count":len(all_entries),
      "xml_file_count":len(xml_entries),
      "code_file_count":len(code_entries),
      "text_file_count":len(text_entries),
      "behavior_sha256":digest_entries(all_entries),
      "xml_sha256":digest_entries(xml_entries),
      "code_sha256":digest_entries(code_entries),
      "text_sha256":digest_entries(text_entries),
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--repo-root",default=str(pathlib.Path(__file__).resolve().parents[1]))
    ap.add_argument("--steamlib",required=True)
    ap.add_argument("--output",default="")
    args=ap.parse_args()
    repo=pathlib.Path(args.repo_root)
    base=repo/"projects"/"latest_unrestricted_cn_2026-12-07"
    steamroot=pathlib.Path(args.steamlib)/"steamapps"/"workshop"/"content"/APPID
    idx_v4=base/"profiles"/"ACTIVE_PROFILE_INDEX_V4.json"
    idx_path=idx_v4 if idx_v4.exists() else base/"profiles"/"ACTIVE_PROFILE_INDEX_V3.json"
    index=json.loads(idx_path.read_text(encoding="utf-8"))
    profiles={}; ids=[]
    for rec in index["profiles"]:
        root=ET.parse(base/rec["Profile"]).getroot()
        xs=[e.attrib["id"] for e in root if e.tag.split("}")[-1]=="Workshop"]
        profiles[rec["Key"]]=xs;ids.extend(xs)
    ids=list(dict.fromkeys(ids))

    live={}
    mf=base/"collection"/"COLLECTION_MANIFEST_VALIDATED_V1.csv"
    if mf.exists():
        with mf.open(encoding="utf-8-sig",newline="") as f:
            for r in csv.DictReader(f):
                live[r["WorkshopId"]]={
                  "title":r.get("LiveTitle") or r.get("Title") or "",
                  "live_updated_utc":r.get("LiveUpdatedUTC",""),
                  "live_file_size":r.get("LiveFileSize",""),
                }

    mods={}
    missing=[]
    for wid in ids:
        d=steamroot/wid
        if not d.exists():
            missing.append(wid);continue
        mods[wid]={**live.get(wid,{}),**fingerprint(d)}
        print(wid,mods[wid].get("name"),mods[wid]["behavior_sha256"][:12],flush=True)

    out={
      "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
      "appid":APPID,
      "profiles":profiles,
      "unique_workshop_ids":len(ids),
      "fingerprinted":len(mods),
      "missing":missing,
      "mods":mods,
    }
    p=pathlib.Path(args.output) if args.output else base/"profiles"/"ACTIVE_WORKSHOP_SNAPSHOT_V1.json"
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"unique":len(ids),"fingerprinted":len(mods),"missing":missing},ensure_ascii=False))
    if missing: raise SystemExit(2)

if __name__=="__main__":main()
