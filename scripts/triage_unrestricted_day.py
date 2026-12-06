import csv, math, pathlib, re, json, datetime, collections

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
SRC=BASE/"data"/"discovery_candidates.csv"
OUT=BASE/"triage"
OUT.mkdir(parents=True,exist_ok=True)

NOW=datetime.datetime(2026,12,7,tzinfo=datetime.timezone.utc)
COMPANION=datetime.datetime(2026,11,26,tzinfo=datetime.timezone.utc)
RECENT_90=NOW-datetime.timedelta(days=90)
RECENT_180=NOW-datetime.timedelta(days=180)

SUPPORT_WORDS=[
    "translation","localization","localisation","chinese patch","cn patch","汉化","中文补丁","翻译",
    "compatibility","compat patch","compatibility patch","兼容补丁","patch","fix","fixed","hotfix",
    "framework","library","core dependency","api"
]
STALE_WORDS=["outdated","deprecated","abandoned","discontinued","obsolete","do not use","旧版","已弃用"]
LEGACY_WORDS=["legacy","classic"]
CN_HINTS=["chinese","simplified chinese","简体中文","中文","汉化","cn-en","cn/","[cn"]
TEXT_HEAVY_HINTS=["mission","campaign","event","job","talent","medical","roleplay","story","quest","faction"]
NO_TEXTISH_HINTS=["submarine","item assembly","art","sound","texture","model","client-side","performance"]

def n(v):
    try:return int(float(v or 0))
    except:return 0
def dt(v):
    try:return datetime.datetime.fromisoformat(v.replace("Z","+00:00"))
    except:return None
def has_cn(s): return bool(re.search(r"[\u3400-\u9fff]",s or ""))
def contains_any(s, words):
    s=(s or "").lower()
    return any(w in s for w in words)

with SRC.open(encoding="utf-8-sig",newline="") as f:
    rows=list(csv.DictReader(f))

for r in rows:
    title=r.get("Title","")
    desc=r.get("ShortDescription","")
    tags=r.get("Tags","")
    blob=" ".join([title,desc,tags])
    updated=dt(r.get("TimeUpdatedUTC",""))
    subs=max(n(r.get("Subscriptions")),n(r.get("LifetimeSubscriptions")))
    sources=n(r.get("DiscoverySourceCount"))
    top=n(r.get("SignalTopRated"))
    trend=n(r.get("SignalTrend"))
    last=n(r.get("SignalLastUpdated"))
    new=n(r.get("SignalMostRecent"))
    total=n(r.get("SignalTotalUniqueSubscribers"))

    role="ROOT"
    if contains_any(blob,SUPPORT_WORDS):
        role="SUPPORT_OR_PATCH"
    if "language" in tags.lower() or contains_any(blob,["translation","localization","汉化","中文补丁"]):
        role="LOCALIZATION"

    cn_evidence=has_cn(title) or contains_any(blob,CN_HINTS) or "chinese" in tags.lower()
    stale_flag=contains_any(blob,STALE_WORDS)
    legacy_flag=contains_any(title,LEGACY_WORDS)

    if updated and updated>=COMPANION: recency=5
    elif updated and updated>=RECENT_90: recency=3
    elif updated and updated>=RECENT_180: recency=1
    elif updated: recency=-1
    else: recency=-2

    adoption=min(9.0, math.log10(subs+1)*1.55)
    multisignal=min(10.0, math.log2(sources+1)*1.55)
    rank_signal=min(8.0, total*1.25 + top*0.8 + trend*0.65 + last*0.35 + new*0.25)
    score=adoption+multisignal+rank_signal+recency
    if cn_evidence: score+=1.0
    if stale_flag: score-=7.0
    # "Legacy" is only a review warning: several live mods deliberately retain the word.
    if legacy_flag: score-=0.7

    text_risk="UNKNOWN"
    if cn_evidence: text_risk="CN_EVIDENCE"
    elif contains_any(blob,TEXT_HEAVY_HINTS): text_risk="LIKELY_TEXT_HEAVY"
    elif contains_any(blob,NO_TEXTISH_HINTS): text_risk="LIKELY_LOW_TEXT"

    r.update({
        "RoleGuess":role,
        "ChineseEvidence":str(bool(cn_evidence)),
        "StaleWarning":str(bool(stale_flag)),
        "LegacyWarning":str(bool(legacy_flag)),
        "RecencyBand":("POST_COMPANION" if recency==5 else "RECENT_90D" if recency==3 else "RECENT_180D" if recency==1 else "OLDER"),
        "TextRiskGuess":text_risk,
        "AdoptionScore":f"{adoption:.3f}",
        "MultiSignalScore":f"{multisignal:.3f}",
        "RankSignalScore":f"{rank_signal:.3f}",
        "TriageScore":f"{score:.3f}",
    })

rows.sort(key=lambda r:(-float(r["TriageScore"]),-n(r["LifetimeSubscriptions"]),r["WorkshopId"]))

fields=list(rows[0].keys())
with (OUT/"ALL_7033_TRIAGED.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

roots=[r for r in rows if r["RoleGuess"]=="ROOT"]
support=[r for r in rows if r["RoleGuess"]!="ROOT"]

# Human-review queue: high signal roots plus all current high-adoption roots.
review=[]
seen=set()
for r in roots:
    subs=max(n(r["Subscriptions"]),n(r["LifetimeSubscriptions"]))
    keep=(
        len(review)<500
        or (r["RecencyBand"]=="POST_COMPANION" and subs>=3000)
        or subs>=100000
        or n(r["DiscoverySourceCount"])>=20
    )
    if keep and r["WorkshopId"] not in seen:
        review.append(r);seen.add(r["WorkshopId"])
review.sort(key=lambda r:-float(r["TriageScore"]))

with (OUT/"ROOT_REVIEW_QUEUE.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(review)
with (OUT/"SUPPORT_LOCALIZATION_QUEUE.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(support)

# Useful slices for fast manual reasoning.
for name,pred in {
    "POST_COMPANION_ROOTS":lambda r:r["RoleGuess"]=="ROOT" and r["RecencyBand"]=="POST_COMPANION",
    "CHINESE_EVIDENCE_ROOTS":lambda r:r["RoleGuess"]=="ROOT" and r["ChineseEvidence"]=="True",
    "TOP_ADOPTION_ROOTS":lambda r:r["RoleGuess"]=="ROOT" and max(n(r["Subscriptions"]),n(r["LifetimeSubscriptions"]))>=50000,
    "STALE_WARNING":lambda r:r["StaleWarning"]=="True",
}.items():
    xs=[r for r in rows if pred(r)]
    with (OUT/f"{name}.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(xs)

summary={
    "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "all":len(rows),"roots":len(roots),"support_or_localization":len(support),
    "review_queue":len(review),
    "post_companion_roots":sum(r["RoleGuess"]=="ROOT" and r["RecencyBand"]=="POST_COMPANION" for r in rows),
    "roots_with_cn_evidence":sum(r["RoleGuess"]=="ROOT" and r["ChineseEvidence"]=="True" for r in rows),
    "stale_warnings":sum(r["StaleWarning"]=="True" for r in rows),
    "top_100_review":[{
        "id":r["WorkshopId"],"title":r["Title"],"score":r["TriageScore"],
        "subs":max(n(r["Subscriptions"]),n(r["LifetimeSubscriptions"])),
        "updated":r["TimeUpdatedUTC"],"cn":r["ChineseEvidence"],
        "sources":r["DiscoverySourceCount"],"text_risk":r["TextRiskGuess"]
    } for r in review[:100]]
}
(OUT/"TRIAGE_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False,indent=2))
