import pathlib,sys,json,datetime,hashlib,xml.etree.ElementTree as ET
APPID="602960";IDS=["3831027736","3828292242","3847136078"]
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
sr=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"latest_unrestricted_cn_2026-12-07"/"kubek_cn_audit"/"KUBEK_PATCH_FILE_STRUCTURES_V1.json"
report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"patches":{}}
for wid in IDS:
    md=sr/wid;files=[p for p in md.rglob("*") if p.is_file()] if md.exists() else []
    rec={"id":wid,"files":[],"lua_files":[],"cs_files":[],"xml_files":[],"text_files":[],"file_count":len(files)}
    fl=md/"filelist.xml"
    if fl.exists():
        try:
            rr=ET.parse(fl).getroot()
            rec["title"]=rr.attrib.get("name","");rec["gameversion"]=rr.attrib.get("gameversion","");rec["modversion"]=rr.attrib.get("modversion","")
        except Exception:pass
    for p in files:
        rel=str(p.relative_to(md)).replace("\\","/")
        info={"path":rel,"size":p.stat().st_size}
        if p.stat().st_size<=2_000_000:
            try:info["sha256"]=hashlib.sha256(p.read_bytes()).hexdigest()
            except:pass
        rec["files"].append(info)
        if p.suffix.lower()==".lua":rec["lua_files"].append(rel)
        if p.suffix.lower()==".cs":rec["cs_files"].append(rel)
        if p.suffix.lower()==".xml":rec["xml_files"].append(rel)
        if "text" in rel.lower() and p.suffix.lower()==".xml":rec["text_files"].append(rel)
    report["patches"][wid]=rec
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({wid:{k:v for k,v in rec.items() if k in ("title","gameversion","modversion","file_count","lua_files","cs_files","text_files","xml_files")} for wid,rec in report["patches"].items()},ensure_ascii=False,indent=2))
