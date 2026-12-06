import csv,re,pathlib,json,datetime,unicodedata,collections
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
with (BASE/"triage"/"ROOT_REVIEW_QUEUE.csv").open(encoding="utf-8-sig",newline="") as f: roots=list(csv.DictReader(f))
with (BASE/"triage"/"SUPPORT_LOCALIZATION_QUEUE.csv").open(encoding="utf-8-sig",newline="") as f: supp=list(csv.DictReader(f))
OUT=BASE/"localization";OUT.mkdir(parents=True,exist_ok=True)

NOISE=[
 "simplified chinese","traditional chinese","chinese","translation","localization","localisation",
 "language pack","lang pack","patch","compatibility","compat","fix","fixed","rework",
 "汉化补丁","汉化","简体中文","繁体中文","中文","翻译","补丁","兼容","修复","重制","重製版",
 "mod","for","the","and","cn","chs","zh-cn"
]
def norm(s):
 s=unicodedata.normalize("NFKC",s or "").lower()
 s=re.sub(r"\[[^\]]*\]|\([^)]*\)|（[^）]*）"," ",s)
 for x in NOISE:s=s.replace(x," ")
 s=re.sub(r"[^a-z0-9\u3400-\u9fff]+"," ",s)
 return " ".join(s.split())
def toks(s):
 return {x for x in norm(s).split() if len(x)>=3 or re.search(r"[\u3400-\u9fff]",x)}
def match(root,s):
 rt=norm(root["Title"]); st=norm(s["Title"])
 blob=norm((s.get("Title","")+" "+s.get("ShortDescription","")))
 if len(rt)>=5 and rt in blob:return 0.98,"root_title_in_support"
 if len(st)>=5 and st in norm(root["Title"]) and len(st.split())>=2:return 0.93,"support_base_in_root"
 a,b=toks(root["Title"]),toks(s["Title"]+" "+s.get("ShortDescription",""))
 if not a:return 0,""
 inter=a&b
 cov=len(inter)/max(1,len(a))
 jac=len(inter)/max(1,len(a|b))
 if len(inter)>=2 and cov>=0.6:return min(.9,.55+.35*cov+.1*jac),"token_overlap"
 if len(inter)>=1 and cov>=0.8:return .72,"token_overlap_weak"
 return 0,""

# Chinese-specific support only. Do not let RU/JP/KR translations or generic patches count as Chinese coverage.
def is_cn_localization(s):
    title=s.get("Title","")
    tags=s.get("Tags","")
    desc=s.get("ShortDescription","")
    strong=bool(re.search(r"汉化|简中|简体中文|中文(?:补丁|汉化|翻译)?|simplified[ _-]*chinese|chinese[ _-]*(?:patch|translation|locali[sz]ation)|(?:^|[^a-z])chs(?:[^a-z]|$)|zh[-_]?cn",title,re.I))
    # Language-tagged item may have an English title; require Chinese evidence in its short description.
    tagged=("language" in tags.lower()) and bool(re.search(r"simplified chinese|简体中文|中文|汉化",desc,re.I))
    return strong or tagged
loc=[s for s in supp if is_cn_localization(s)]
links=[]
for r in roots:
 best=[]
 for s in loc:
  score,reason=match(r,s)
  if score>=.72:
   best.append((score,s,reason))
 best.sort(key=lambda x:-x[0])
 for score,s,reason in best[:5]:
  links.append({
   "RootWorkshopId":r["WorkshopId"],"RootTitle":r["Title"],
   "LocalizationWorkshopId":s["WorkshopId"],"LocalizationTitle":s["Title"],
   "Confidence":f"{score:.2f}","Reason":reason,
   "LocalizationUpdated":s.get("TimeUpdatedUTC",""),
   "LocalizationSubscriptions":s.get("LifetimeSubscriptions",""),
   "LocalizationURL":s.get("URL","")
  })
fields=list(links[0].keys()) if links else ["RootWorkshopId","RootTitle","LocalizationWorkshopId","LocalizationTitle","Confidence","Reason"]
with (OUT/"AUTO_LOCALIZATION_LINKS.csv").open("w",encoding="utf-8-sig",newline="") as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(links)
linked={x["RootWorkshopId"] for x in links}
unlinked=[r for r in roots if r["ChineseEvidence"]!="True" and r["WorkshopId"] not in linked]
with (OUT/"ROOTS_NEED_LANGUAGE_REVIEW.csv").open("w",encoding="utf-8-sig",newline="") as f:
 w=csv.DictWriter(f,fieldnames=list(roots[0].keys()));w.writeheader();w.writerows(unlinked)
summary={
 "localization_candidates":len(loc),"auto_links":len(links),"linked_roots":len(linked),
 "review_roots_with_title_cn_evidence":sum(r["ChineseEvidence"]=="True" for r in roots),
 "roots_still_need_language_review":len(unlinked),
 "examples":links[:80],
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()
}
(OUT/"LOCALIZATION_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in summary.items() if k!="examples"},ensure_ascii=False,indent=2))
