import csv,pathlib,re,json,datetime,collections
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
SRC=BASE/"selection"/"MANUAL_SHORTLIST.csv"
OUT=BASE/"decisions";OUT.mkdir(parents=True,exist_ok=True)

with SRC.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))

# Explicit overrides are human-reviewed composition decisions, not classifier output.
OV={
"2559634234":("FOUNDATION","LuaCs current plugin foundation/support"),
"3621263586":("DEFAULT_CANDIDATE","Current low-text performance optimization"),
"3623124595":("DEFAULT_CANDIDATE_RUNTIME_TEST","Current loading optimization; validate page/runtime"),
"2811300302":("DEFAULT_CANDIDATE","Mature QOL with Chinese evidence"),
"2852411866":("DEFAULT_CANDIDATE","Large mission/world content with native Simplified Chinese"),
"2518816103":("DEFAULT_CANDIDATE","Large current creature/event/mission expansion with current CN choices"),
"2544952900":("DEFAULT_CANDIDATE_RUNTIME_TEST","Additive beacon content; verify visible-text burden"),
"2772926011":("DEFAULT_CANDIDATE_RUNTIME_TEST","High-value wreck gameplay; verify UI/text and plugin behavior"),
"3218219821":("DEFAULT_CANDIDATE_RUNTIME_TEST","Exploration content with CN patch candidate"),
"2764968387":("ROUTE_WEAPON_A","Enhanced Armaments primary weapon route candidate"),
"3454053631":("ROUTE_WEAPON_B","EK Definitive alternate; do not stack with EA or other EK"),
"2995424153":("ROUTE_WEAPON_C","EK Remastered alternate"),
"3000949045":("ROUTE_WEAPON_C","EK Remastered alternate with strong Chinese support"),
"3008781099":("ROUTE_WEAPON_C","EK Remastered alternate"),
"3028141718":("ROUTE_WEAPON_D","Active Combat Overhaul alternate; not rejected for Legacy name"),
"3279470465":("OVERHAUL_PROFILE_TEST","Broad overhaul; explicitly compatible with Barotraumatic, test final stack"),
"3744761298":("PROFILE_MEDICAL","Current official Neurotrauma successor"),
"3190189044":("EXCLUDE_SUPERSEDED","Old Neurotrauma superseded by NTCS"),
"3822006749":("HOLD_CURRENT_CN","Excellent current AI, but linked CN patch is stale"),
"3847199015":("PROFILE_CLIENT_3D","Current Windows/client 3D profile; CN patch exists"),
"3153737715":("PROFILE_AUDIO","Large optional audio/immersion change"),
"3846673823":("ROUTE_SONAR_A_TEST","Current community port; use instead of original"),
"2936760984":("EXCLUDE_USE_CURRENT_PORT","Original Real Sonar replaced in this pack by current community port"),
"3755729681":("ROUTE_SONAR_B_TEST","Current beta sonar alternate with CN patch"),
"2532991202":("NO_DLC_ALTERNATE","Current author/live warning says not DLC compatible"),
"2701251094":("PROFILE_PERFORMANCE_TROUBLESHOOT","Old Performance Fix not automatic baseline"),
"3629459376":("PROFILE_SERVER_PERFORMANCE_TEST","ProjectEP current but experimental/server-oriented"),
}

major_terms=re.compile(r"total conversion|overhaul|gamemode|game mode|full conversion|complete remake",re.I)
def auto(r):
    wid=r["WorkshopId"]
    if wid in OV:return OV[wid]
    flags=r.get("HardFlags","")
    cn=r.get("ChineseState","")
    s=" ".join([r.get("Title",""),r.get("ShortDescription",""),r.get("Tags","")])
    if "DLC_INCOMPATIBLE" in flags:return ("NO_DLC_ALTERNATE","Explicit DLC incompatibility")
    if "EXPLICIT_STALE" in flags:return ("EXCLUDE_STALE","Explicit stale/outdated warning")
    if "BETA_OR_WIP" in flags:
        if cn=="CN_UNRESOLVED":return ("HOLD_BETA_CN","Beta/WIP and Chinese unresolved")
        return ("PROFILE_BETA_TEST","Beta/WIP; keep as optional test")
    if cn=="CN_UNRESOLVED":
        if r.get("TextRiskGuess")=="LIKELY_TEXT_HEAVY":return ("HOLD_CN","Player-visible text likely material and Chinese unresolved")
        return ("REVIEW_CN_RUNTIME","Chinese unresolved but text burden uncertain/low")
    if major_terms.search(s):
        return ("PROFILE_MAJOR_REVIEW","Large/overhaul content; preserve but do not auto-stack")
    if cn in ("NATIVE_OR_DIRECT_CN_EVIDENCE","HAS_CN_PATCH_CANDIDATE"):
        return ("DEFAULT_CANDIDATE_REVIEW","Chinese-usable candidate")
    if cn=="LOW_TEXT_LIKELY_OK":
        return ("DEFAULT_CANDIDATE_REVIEW","Likely low visible-text candidate")
    return ("REVIEW","Needs manual decision")

out=[]
for r in rows:
    status,why=auto(r)
    out.append({
      "WorkshopId":r["WorkshopId"],"Title":r["Title"],
      "Status":status,"Reason":why,
      "PrimaryCategory":r.get("PrimaryCategory",""),
      "ChineseState":r.get("ChineseState",""),
      "HardFlags":r.get("HardFlags",""),
      "SelectionScore":r.get("SelectionScore",""),
      "UpdatedUTC":r.get("ApiTimeUpdatedUTC") or r.get("TimeUpdatedUTC",""),
      "LifetimeSubscriptions":r.get("ApiLifetimeSubscriptions") or r.get("LifetimeSubscriptions",""),
      "URL":r.get("URL","")
    })
out.sort(key=lambda x:(x["Status"],-float(x["SelectionScore"] or 0),x["Title"]))
fields=list(out[0].keys())
with (OUT/"DECISION_MATRIX_V0.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(out)

counts=dict(collections.Counter(x["Status"] for x in out))
summary={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"count":len(out),"status_counts":counts,
"priority_manual_review":[x for x in out if x["Status"] in ("DEFAULT_CANDIDATE_REVIEW","PROFILE_MAJOR_REVIEW","REVIEW_CN_RUNTIME")][:120]}
(OUT/"DECISION_SUMMARY_V0.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"count":len(out),"status_counts":counts},ensure_ascii=False,indent=2))
