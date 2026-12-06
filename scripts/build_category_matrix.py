import csv,re,pathlib,json,datetime,collections,math

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
SRC=BASE/"enriched"/"ROOT_REVIEW_ENRICHED.csv"
LOC=BASE/"localization"/"AUTO_LOCALIZATION_LINKS.csv"
OUT=BASE/"selection"
OUT.mkdir(parents=True,exist_ok=True)

with SRC.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
loc_by=collections.defaultdict(list)
try:
    with LOC.open(encoding="utf-8-sig",newline="") as f:
        for x in csv.DictReader(f): loc_by[x["RootWorkshopId"]].append(x)
except FileNotFoundError: pass

def blob(r): return " ".join([r.get("Title",""),r.get("ShortDescription",""),r.get("FullDescription",""),r.get("Tags",""),r.get("ApiTags","")]).lower()
def hit(s,*ws): return any(w in s for w in ws)
def category(r):
    s=blob(r); tags=(r.get("Tags","")+" "+r.get("ApiTags","")).lower()
    # Broad overhauls/crossovers first
    if hit(s,"total conversion","baroverhaul","barotrauma 40k","starcraft","touhou","xcom","blue archive","dead space","fallout","lethal company"):
        return "TOTAL_CONVERSION_CROSSOVER"
    if hit(s,"performance","optimization","optimisation","loading","culling","memory","logger"):
        return "FOUNDATION_PERFORMANCE"
    if hit(s,"advanced ai","smarter bot","bot ai","crew mining","humanlike ai","autopilot","crew manager","ai mining"):
        return "AI_AUTOMATION"
    if hit(s,"medical","neurotrauma","surgery","health","blood","paramedic","first responder","cybernetic","cyberware"):
        return "MEDICAL"
    if hit(s,"weapon","armory","armoury","arsenal","gunnery","gun ","guns ","firearm","combat overhaul","ammo","ammunition"):
        return "COMBAT_WEAPONS"
    if hit(s,"reactor","electrical","engineering","mechanic","wiring","power grid"):
        return "ENGINEERING_REACTOR"
    if hit(s,"sonar","periscope","navigation","radar","scanner","scannable"):
        return "SONAR_NAVIGATION"
    if hit(s,"job","talent","career","class ","captain expansion","janitor","farmer"):
        return "JOBS_TALENTS"
    if hit(s,"monster","creature","husk","leviathan","mudraptor","abnormalit"):
        return "CREATURES_BIOLOGY"
    if hit(s,"mission","campaign","event set","faction","outpost","beacon","wreck","ruin","artifact","europa"):
        return "WORLD_MISSIONS"
    if hit(s,"ui","interface","hud","inventory","storage","reload","fabricator","orders","quality of life","qol","wardrobe","customizer"):
        return "QOL_UI"
    if hit(s,"sound","music","animation","animated","graphics","visual","atmosphere","light","texture","3d"):
        return "VISUAL_AUDIO_IMMERSION"
    if "submarine" in tags or hit(s,"submarine","carrier","ship ","ship editor","dugong"):
        return "SUBMARINES"
    return "MISC_CONTENT"

def hard_flags(r):
    s=blob(r)
    flags=[]
    if hit(s,"not yet compatible with the dlc","not compatible with the dlc","incompatible with the dlc","does not support the dlc"):
        flags.append("DLC_INCOMPATIBLE")
    if hit(s,"[outdated]","outdated","deprecated","obsolete","abandoned","discontinued","do not use"):
        flags.append("EXPLICIT_STALE")
    if hit(s,"replaced by","superseded by","use the new","new version here"):
        flags.append("MAY_BE_SUPERSEDED")
    if hit(s,"beta","experimental","work in progress","wip"):
        flags.append("BETA_OR_WIP")
    return flags

def cn_state(r):
    if r.get("ChineseEvidence")=="True": return "NATIVE_OR_DIRECT_CN_EVIDENCE"
    links=loc_by.get(r["WorkshopId"],[])
    # only strong title-matched CN links; weak overlap is review-only
    strong=[x for x in links if float(x.get("Confidence") or 0)>=.93]
    # reject obvious traditional-only
    strong=[x for x in strong if not re.search(r"繁體|繁体|traditional",x.get("LocalizationTitle",""),re.I)]
    if strong: return "HAS_CN_PATCH_CANDIDATE"
    if r.get("TextRiskGuess")=="LIKELY_LOW_TEXT": return "LOW_TEXT_LIKELY_OK"
    return "CN_UNRESOLVED"

for r in rows:
    r["PrimaryCategory"]=category(r)
    fl=hard_flags(r)
    r["HardFlags"]=";".join(fl)
    r["ChineseState"]=cn_state(r)
    score=float(r.get("TriageScore") or 0)
    # selection score: latest usability and Chinese readiness matter, but no content-direction preference.
    if r["ChineseState"]=="NATIVE_OR_DIRECT_CN_EVIDENCE": score+=2.2
    elif r["ChineseState"]=="HAS_CN_PATCH_CANDIDATE": score+=1.7
    elif r["ChineseState"]=="LOW_TEXT_LIKELY_OK": score+=1.0
    else: score-=1.5
    if "DLC_INCOMPATIBLE" in fl: score-=12
    if "EXPLICIT_STALE" in fl: score-=10
    if "MAY_BE_SUPERSEDED" in fl: score-=4
    if "BETA_OR_WIP" in fl: score-=0.8
    r["SelectionScore"]=f"{score:.3f}"

rows.sort(key=lambda r:(r["PrimaryCategory"],-float(r["SelectionScore"]),r["Title"]))
fields=list(rows[0].keys())
with (OUT/"CATEGORY_MATRIX.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

# Within each category keep enough breadth for manual review; no category quota in final selection.
short=[]
bycat=collections.defaultdict(list)
for r in rows: bycat[r["PrimaryCategory"]].append(r)
for cat,xs in bycat.items():
    clean=[r for r in xs if "DLC_INCOMPATIBLE" not in r["HardFlags"] and "EXPLICIT_STALE" not in r["HardFlags"]]
    # Top 18 each, plus exceptionally adopted/current candidates.
    picked=[]
    for r in clean:
        subs=int(r.get("ApiLifetimeSubscriptions") or r.get("LifetimeSubscriptions") or 0)
        if len(picked)<18 or subs>=100000 or float(r["TriageScore"])>=27.0:
            picked.append(r)
        if len(picked)>=30: break
    short.extend(picked)

short.sort(key=lambda r:-float(r["SelectionScore"]))
with (OUT/"MANUAL_SHORTLIST.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(short)

summary={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "review_roots":len(rows),
 "manual_shortlist":len(short),
 "categories":{k:len(v) for k,v in sorted(bycat.items())},
 "shortlist_by_category":dict(collections.Counter(r["PrimaryCategory"] for r in short)),
 "hard_flags":dict(collections.Counter(flag for r in rows for flag in r["HardFlags"].split(";") if flag)),
 "chinese_state":dict(collections.Counter(r["ChineseState"] for r in rows)),
 "top_by_category":{
   cat:[{
     "id":r["WorkshopId"],"title":r["Title"],"score":r["SelectionScore"],
     "cn":r["ChineseState"],"flags":r["HardFlags"],
     "subs":r.get("ApiLifetimeSubscriptions") or r.get("LifetimeSubscriptions"),
     "updated":r.get("ApiTimeUpdatedUTC") or r.get("TimeUpdatedUTC")
   } for r in sorted(xs,key=lambda x:-float(x["SelectionScore"]))[:12]]
   for cat,xs in sorted(bycat.items())
 }
}
(OUT/"CATEGORY_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in summary.items() if k!="top_by_category"},ensure_ascii=False,indent=2))
