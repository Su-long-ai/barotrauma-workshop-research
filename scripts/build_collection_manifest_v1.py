import csv,pathlib,json,datetime,collections

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
DEC=BASE/"decisions"/"DECISION_MATRIX_V1.csv"
BIND=BASE/"decisions"/"CHINESE_BINDINGS_V1.csv"
OUT=BASE/"collection";OUT.mkdir(parents=True,exist_ok=True)

with DEC.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
with BIND.open(encoding="utf-8-sig",newline="") as f: bindings=list(csv.DictReader(f))

# Explicit collection authority. These remain available even when not in the neutral default.
explicit_titles={
"2559634234":"LuaCsForBarotrauma",
"3783463427":"显示物品属性-可显示详细信息",
"2852411866":"T.S.M MISSIONS - 问君此去几时还",
"3744761298":"Neurotrauma CS",
"3618710101":"PerformanceEnhancement",
"3846673823":"Real Sonar (Community Update)",
"2995424153":"EK Armory Remastered（EK Armory重製版）",
"3000949045":"EK Gunnery Remastered（EK Gunnery 重製版）",
"2532991202":"DynamicEuropa",
"3561979908":"Affliction Resistance Rework(Cs)",
"3578631758":"东方潜渊行动组Lua补丁",
"3846835191":"内容包加载应急修复",
"3804378948":"MemorySteward",
"3211134748":"东方潜渊行动组测试4.3",
"3659141035":"AVP-Aliens CN patch",
"3606054332":"Vanilla_Components_Expanded",
}
explicit={
"2559634234":("FOUNDATION","DEFAULT"),
"3621263586":("PERFORMANCE","DEFAULT"),
"3623124595":("PERFORMANCE","DEFAULT_TEST"),
"3848036735":("PERFORMANCE","DEFAULT_TEST"),
"2811300302":("QOL","DEFAULT"),
"3702794488":("QOL","OPTIONAL_CSHARP_HOLD"),
"3783463427":("QOL","DEFAULT_TEST"),
"2518816103":("WORLD","DEFAULT"),
"2852411866":("WORLD","DEFAULT"),
"3218219821":("WORLD","DEFAULT"),
"2772926011":("WORLD","DEFAULT"),
"2389600483":("WORLD","DEFAULT_TEST"),
"2544952900":("WORLD","DEFAULT_TEST"),
"2764968387":("WEAPON_A","DEFAULT"),
"3454053631":("WEAPON_B_EK_DEFINITIVE","OPTIONAL"),
"2995424153":("WEAPON_C_EK_REMASTERED","OPTIONAL"),
"3000949045":("WEAPON_C_EK_REMASTERED","OPTIONAL"),
"3008781099":("WEAPON_C_EK_REMASTERED","OPTIONAL"),
"3028141718":("WEAPON_D_COL","OPTIONAL"),
"3279470465":("OVERHAUL_BAROVERHAUL","OPTIONAL"),
"3744761298":("MEDICAL_NTCS","OPTIONAL"),
"3822006749":("AI_ADVANCED","WATCH_CN"),
"3846673823":("SONAR_REAL","OPTIONAL"),
"3755729681":("SONAR_TACTICAL","OPTIONAL"),
"3847199015":("CLIENT_3D","OPTIONAL"),
"3153737715":("AUDIO","OPTIONAL"),
"3231293294":("CLIENT_UI","OPTIONAL"),
"2532991202":("WORLD_NO_DLC","OPTIONAL_NO_DLC"),
"3618710101":("PERFORMANCE_AGGRESSIVE","OPTIONAL"),
"3629459376":("PERFORMANCE_AGGRESSIVE","OPTIONAL"),
"3617551399":("PERFORMANCE_AGGRESSIVE","OPTIONAL"),
"2954718814":("PERFORMANCE_AGGRESSIVE","OPTIONAL"),
"2526236489":("JOBS_EXTENDED","OPTIONAL"),
"2954637344":("WEAPON_VWO","OPTIONAL"),
"2184257427":("WORLD_WRECKS","OPTIONAL"),
"2941124988":("THEME_TOUHOU","OPTIONAL"),
"3561979908":("THEME_TOUHOU","WITH_ROOT"),
"3578631758":("THEME_TOUHOU","WITH_ROOT"),
"3846835191":("THEME_TOUHOU","WITH_ROOT"),
"3804378948":("THEME_TOUHOU","WITH_ROOT"),
"3211134748":("THEME_TOUHOU","WITH_ROOT"),
"3595081653":("PROFILE_MAJOR_CN","OPTIONAL"),
"2652506080":("QOL_PROGRESSION","OPTIONAL"),
"3745737955":("CREATURE_ASTROBIOLOGY","OPTIONAL"),
"3622045010":("RP_QOL","OPTIONAL"),
"2810462005":("WORLD_PIRATES","OPTIONAL"),
"2510534927":("THEME_AVP","OPTIONAL"),
"3606054332":("PROFILE_MEDICAL_REVIEW","WITH_ROOT"),
}

# Selected language/support packages are included only when their root is in the collection.
selected_bindings={}
for b in bindings:
    if b["Disposition"] in ("SELECTED","PROVISIONAL_SELECTED","PROFILE_SELECTED","PROFILE_SELECTED_NATIVE","PROFILE_SELECTED_REVIEW"):
        if b["BindingId"]:
            selected_bindings.setdefault(b["RootId"],[]).append(b)

byid={r["WorkshopId"]:r for r in rows}
manifest=[]
included=set()

def add_root(r,group,activation,reason):
    wid=r["WorkshopId"]
    if wid in included:return
    included.add(wid)
    manifest.append({
      "WorkshopId":wid,"Title":r["Title"],"Kind":"ROOT","Group":group,"Activation":activation,
      "ChineseState":r.get("ChineseState",""),"SelectionScore":r.get("SelectionScore",""),
      "UpdatedUTC":r.get("UpdatedUTC") or r.get("ApiTimeUpdatedUTC") or "",
      "LifetimeSubscriptions":r.get("LifetimeSubscriptions") or r.get("ApiLifetimeSubscriptions") or "",
      "Reason":reason,"URL":r.get("URL","")
    })
    for b in selected_bindings.get(wid,[]):
        bid=b["BindingId"]
        if bid and bid not in included:
            included.add(bid)
            manifest.append({
              "WorkshopId":bid,"Title":b["BindingTitle"],"Kind":"LANGUAGE_SUPPORT","Group":group,
              "Activation":"WITH_ROOT","ChineseState":"SIMPLIFIED_CHINESE","SelectionScore":"",
              "UpdatedUTC":b["Updated"],"LifetimeSubscriptions":"",
              "Reason":f'Chinese binding for {r["Title"]}: {b["Disposition"]}',
              "URL":"https://steamcommunity.com/sharedfiles/filedetails/?id="+bid
            })

for wid,(group,act) in explicit.items():
    if wid in byid:
        add_root(byid[wid],group,act,"Explicit profile/default architecture")
    else:
        # A few explicit/current IDs are intentionally outside the 233 matrix.
        title=explicit_titles.get(wid,"")
        manifest.append({"WorkshopId":wid,"Title":title,"Kind":"ROOT_OR_SUPPORT","Group":group,"Activation":act,
          "ChineseState":"","SelectionScore":"","UpdatedUTC":"","LifetimeSubscriptions":"",
          "Reason":"Explicit profile/default architecture; metadata resolved elsewhere",
          "URL":"https://steamcommunity.com/sharedfiles/filedetails/?id="+wid})
        included.add(wid)
        for b in selected_bindings.get(wid,[]):
            bid=b["BindingId"]
            if bid and bid not in included:
                included.add(bid)
                manifest.append({
                  "WorkshopId":bid,"Title":b["BindingTitle"],"Kind":"LANGUAGE_SUPPORT","Group":group,
                  "Activation":"WITH_ROOT","ChineseState":"SIMPLIFIED_CHINESE","SelectionScore":"",
                  "UpdatedUTC":b["Updated"],"LifetimeSubscriptions":"",
                  "Reason":f'Chinese binding for {title or wid}: {b["Disposition"]}',
                  "URL":"https://steamcommunity.com/sharedfiles/filedetails/?id="+bid
                })

# Add high-value optional content without forcing a theme preference.
# Category/profile quotas cap workload/collection clutter but do not define quality.
buckets=collections.defaultdict(list)
for r in rows:
    if r["WorkshopId"] in included:continue
    status=r["StatusV1"]
    score=float(r["SelectionScore"] or 0)
    cn=r["ChineseState"]
    flags=r["HardFlags"]
    if "EXPLICIT_STALE" in flags or "DLC_INCOMPATIBLE" in flags:continue
    if status.startswith("HOLD_"):continue
    if cn=="CN_UNRESOLVED" and r.get("TextRiskGuess","")=="LIKELY_TEXT_HEAVY":continue

    allowed=status in {
      "CREATURE_CONTENT_REVIEW","WORLD_CONTENT_REVIEW","WEAPON_CONTENT_REVIEW","SYSTEM_CONTENT_REVIEW",
      "PROFILE_THEME_CROSSOVER","PROFILE_SUBMARINE","PROFILE_VISUAL_AUDIO","PROFILE_JOBS_TALENTS",
      "PROFILE_MEDICAL_REVIEW","PROFILE_AI_REVIEW","PROFILE_MAJOR_REVIEW","PROFILE_TOOLING",
      "DEFAULT_CANDIDATE_REVIEW","REVIEW_CN_RUNTIME","PROFILE_BETA_TEST"
    }
    if not allowed:continue
    if score<22.0:continue
    buckets[status].append(r)

caps={
"CREATURE_CONTENT_REVIEW":8,"WORLD_CONTENT_REVIEW":10,"WEAPON_CONTENT_REVIEW":8,"SYSTEM_CONTENT_REVIEW":6,
"PROFILE_THEME_CROSSOVER":10,"PROFILE_SUBMARINE":10,"PROFILE_VISUAL_AUDIO":8,"PROFILE_JOBS_TALENTS":7,
"PROFILE_MEDICAL_REVIEW":8,"PROFILE_AI_REVIEW":4,"PROFILE_MAJOR_REVIEW":10,"PROFILE_TOOLING":5,
"DEFAULT_CANDIDATE_REVIEW":12,"REVIEW_CN_RUNTIME":3,"PROFILE_BETA_TEST":5,
}
for status,xs in buckets.items():
    xs.sort(key=lambda r:-float(r["SelectionScore"] or 0))
    for r in xs[:caps.get(status,6)]:
        add_root(r,status,"OPTIONAL","High-value one-day shortlist; optional module, not forced default")

manifest.sort(key=lambda r:(0 if r["Activation"].startswith("DEFAULT") else 1, r["Group"], r["Kind"], r["Title"], r["WorkshopId"]))
fields=list(manifest[0].keys())
with (OUT/"COLLECTION_MANIFEST_V1.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(manifest)

# Watchlist: valuable text-heavy/unresolved candidates excluded from subscribe collection for now.
watch=[]
for r in rows:
    if r["WorkshopId"] in included:continue
    score=float(r["SelectionScore"] or 0)
    if score>=23 and (r["StatusV1"].startswith("HOLD_") or r["ChineseState"]=="CN_UNRESOLVED"):
        watch.append(r)
watch.sort(key=lambda r:-float(r["SelectionScore"] or 0))
with (OUT/"CHINESE_WATCHLIST_V1.csv").open("w",encoding="utf-8-sig",newline="") as f:
    wf=list(watch[0].keys()) if watch else list(rows[0].keys())
    w=csv.DictWriter(f,fieldnames=wf);w.writeheader();w.writerows(watch)

summary={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "collection_items_total":len(manifest),
 "roots_or_support":sum(r["Kind"]!="LANGUAGE_SUPPORT" for r in manifest),
 "language_support_items":sum(r["Kind"]=="LANGUAGE_SUPPORT" for r in manifest),
 "default_or_default_test":sum(r["Activation"].startswith("DEFAULT") for r in manifest),
 "optional_items":sum(r["Activation"].startswith("OPTIONAL") for r in manifest),
 "watch_cn_items":sum(r["Activation"]=="WATCH_CN" for r in manifest),
 "groups":dict(collections.Counter(r["Group"] for r in manifest)),
 "chinese_watchlist":len(watch),
}
(OUT/"COLLECTION_SUMMARY_V1.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False,indent=2))
