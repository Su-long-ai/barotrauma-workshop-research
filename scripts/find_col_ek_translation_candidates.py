import csv,pathlib,json,re,datetime
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
paths=[
 BASE/"triage"/"SUPPORT_LOCALIZATION_QUEUE.csv",
 BASE/"localization"/"SUPPORT_LOCALIZATION_QUEUE.csv",
 BASE/"localization"/"AUTO_LOCALIZATION_LINKS.csv",
 BASE/"enriched"/"ROOT_REVIEW_ENRICHED.csv",
]
terms={
"COL":[r"combat overhaul",r"3028141718",r"\bcol\b",r"战斗.*(?:大修|改造|改革)"],
"EK_DEFINITIVE":[r"ek mods",r"definitive",r"3454053631",r"ek.*(?:汉化|中文)",r"(?:汉化|中文).*ek"],
}
hits={k:[] for k in terms}
seen=set()
for p in paths:
    if not p.exists():continue
    with p.open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    for row in rows:
        blob=" ".join(str(v) for v in row.values() if v)
        for group,ps in terms.items():
            if any(re.search(x,blob,re.I) for x in ps):
                wid=row.get("WorkshopId") or row.get("LocalizationWorkshopId") or row.get("RootWorkshopId") or ""
                title=row.get("Title") or row.get("LocalizationTitle") or ""
                key=(group,str(p.relative_to(ROOT)),wid,title)
                if key in seen:continue
                seen.add(key)
                hits[group].append({"source":str(p.relative_to(ROOT)),"workshop_id":wid,"title":title,"row":row})
out=BASE/"research"/"COL_EK_TRANSLATION_CANDIDATES.json";out.parent.mkdir(exist_ok=True)
report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"hits":hits}
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:[{"source":x["source"],"workshop_id":x["workshop_id"],"title":x["title"]} for x in v] for k,v in hits.items()},ensure_ascii=False,indent=2))
