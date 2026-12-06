import pathlib,sys,re,json,datetime,xml.etree.ElementTree as ET
APPID="602960";ROOT_ID="3028141718";PATCH_ID="3775883833"
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
sr=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
base=repo/"projects"/"latest_unrestricted_cn_2026-12-07"
localdir=base/"local_support"/"QYZ_COL_CN_Delta_1.2"
out=base/"local_support"/"COL_VALIDATION_V1.json"
def tn(t):return t.split("}")[-1]
def parse(p):return ET.parse(p)
def resolve(md,s):
 s=(s or "").replace("\\","/");s=re.sub(r"^%ModDir%/?","",s,flags=re.I);return md/pathlib.PurePosixPath(s)
def lang(rr):
 b=" ".join(str(v) for k,v in rr.attrib.items() if k.lower() in ("language","translatedname","name")).lower()
 if any(x in b for x in ("simplified chinese","simplifiedchinese","简体")):return "zh"
 if "english" in b:return "en"
 return "other"
def maps(md):
 d={"en":{},"zh":{}};rr=parse(md/"filelist.xml").getroot();deps=[]
 for e in rr.iter():
  if tn(e.tag).lower()=="dependency":deps.append(dict(e.attrib))
  if tn(e.tag).lower()!="text" or not e.attrib.get("file"):continue
  p=resolve(md,e.attrib["file"])
  if not p.exists():continue
  tr=parse(p);l=lang(tr.getroot())
  if l not in d:continue
  for n in tr.getroot().iter():
   if n is tr.getroot() or len(list(n))>0:continue
   k=n.attrib.get("identifier") or tn(n.tag);d[l][k]="".join(n.itertext()).strip()
 return d,deps
root,_=maps(sr/ROOT_ID);patch,_=maps(sr/PATCH_ID);delta,deps=maps(localdir)
en=root["en"];up=patch["zh"];new=delta["zh"]
rk=set(en);visible={k for k,v in en.items() if v.strip()};existing=set(up)&rk;nk=set(new);combined=existing|nk
depids={x for d in deps for x in d.get("ids","").split(",") if x}
report={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "root_keys":len(rk),"visible_root_keys":len(visible),"upstream_current_keys":len(existing),"delta_keys":len(nk),
 "visible_coverage":round(len(visible&combined)/len(visible),6),
 "visible_missing":sorted(visible-combined),"delta_overlap_upstream":sorted(nk&existing),
 "delta_extra_not_root":sorted(nk-rk),"dependencies":deps
}
report["pass"]=(len(visible)==1293 and len(existing&visible)==1280 and len(nk)==13 and not report["visible_missing"] and not report["delta_overlap_upstream"] and not report["delta_extra_not_root"] and ROOT_ID in depids and PATCH_ID in depids and all(d.get("order")=="Below" for d in deps))
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
if not report["pass"]:raise SystemExit("COL DELTA VALIDATION FAILED")
