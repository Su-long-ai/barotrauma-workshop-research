import pathlib,csv,json,collections,datetime,re
B=pathlib.Path(__file__).resolve().parents[1] / "data" / "latest"
def readcsv(n):
 with (B/n).open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def n(v):
 try:return int(v)
 except:return 0
def clean(s):return str(s or "").replace("|","/").replace("\r"," ").replace("\n"," ").strip()
mods=[r for r in readcsv("BROWSE_SAMPLE_EXPANDED.csv") if "collection:" not in r["DiscoverySources"]]
allrows=readcsv("BROWSE_SAMPLE_EXPANDED.csv")
queries=readcsv("QUERY_SUMMARY_EXPANDED.csv")
qtag={(r["value"],r["sort"],r["page"]):r for r in queries if r["kind"]=="tag"}
qkw={(r["value"],r["sort"],r["page"]):r for r in queries if r["kind"]=="keyword"}
tag_names=["Submarine","Item","Item assembly","Art","Environment","Monster","Total conversion","QOL","Language","Mission","Gameplay mechanics","Equipment","Event set","Server-side","Client-side","Weapons","Medical","Outpost","Game mode","Wreck","Library","Beacon station","Ruin","Outdated"]
tag_rows=[]
for tag in tag_names:
 q=qtag.get((tag,"trend","1"),{})
 subset=[r for r in mods if tag in r["Tags"].split("; ")]
 top=sorted(subset,key=lambda x:n(x["LifetimeSubscriptions"]),reverse=True)[:3]
 recent=sorted(subset,key=lambda x:x["TimeUpdatedUTC"],reverse=True)[:3]
 tag_rows.append({"Tag":tag,"WorkshopCount":q.get("total",""),"SampleCount":len(subset),
  "PopularExamples":"; ".join(x["Title"]+" ["+x["WorkshopId"]+"]" for x in top),
  "RecentExamples":"; ".join(x["Title"]+" ["+x["WorkshopId"]+"]" for x in recent)})
with (B/"TAG_OVERVIEW_EXPANDED.csv").open("w",encoding="utf-8-sig",newline="") as f:
 w=csv.DictWriter(f,fieldnames=list(tag_rows[0]));w.writeheader();w.writerows(tag_rows)
keywords=["AI","bot","automation","crew","singleplayer","reactor","sonar","medical","surgery","monster","weapon","mission","campaign","faction","cosmetic","sound","performance","LuaCs","translation","Chinese","汉化","中文","submarine","outpost","wreck","map","graphics","texture","animation","total conversion","roleplay"]
kw_rows=[]
for kw in keywords:
 q=qkw.get((kw,"trend","1"),{})
 subset=[r for r in mods if ("keyword:"+kw+":trend:p1" in r["DiscoverySources"] or "keyword:"+kw+":trend:p2" in r["DiscoverySources"] or "keyword:"+kw+":trend:p3" in r["DiscoverySources"])]
 top=sorted(subset,key=lambda x:n(x["LifetimeSubscriptions"]),reverse=True)[:3]
 kw_rows.append({"Keyword":kw,"SearchResultCount":q.get("total",""),"SampleCount":len(subset),
  "PopularExamples":"; ".join(x["Title"]+" ["+x["WorkshopId"]+"]" for x in top)})
with (B/"KEYWORD_OVERVIEW_EXPANDED.csv").open("w",encoding="utf-8-sig",newline="") as f:
 w=csv.DictWriter(f,fieldnames=list(kw_rows[0]));w.writeheader();w.writerows(kw_rows)
raw=json.loads((B/"BROWSE_SNAPSHOT_EXPANDED.json").read_text(encoding="utf-8"))
cs={}
for page in raw:
 if page["kind"]=="collection":
  for x in page["items"]:cs[x["publishedfileid"]]=x
mem=readcsv("COLLECTION_MEMBERSHIP_EXPANDED.csv")
child=readcsv("COLLECTION_CHILD_DETAILS_EXPANDED.csv")
lookup={}
for r in allrows:
 if r.get("Title"):lookup[r["WorkshopId"]]={"Title":r["Title"],"Tags":r["Tags"]}
for r in child:
 if r.get("Result")=="1":lookup[r["WorkshopId"]]={"Title":r["Title"],"Tags":r["Tags"]}
freq=collections.Counter(r["ChildID"] for r in mem if r["ChildID"])
common=[]
for wid,c in freq.most_common(100):
 x=lookup.get(wid,{})
 common.append({"WorkshopId":wid,"CollectionCount":c,"Title":x.get("Title","UNRESOLVED"),"Tags":x.get("Tags",""),"URL":"https://steamcommunity.com/sharedfiles/filedetails/?id="+wid})
with (B/"COLLECTION_COMMON_ITEMS_EXPANDED.csv").open("w",encoding="utf-8-sig",newline="") as f:
 w=csv.DictWriter(f,fieldnames=list(common[0]));w.writeheader();w.writerows(common)
collection_rows=[]
for cid,x in cs.items():
 kids=x.get("children",[]) or []
 collection_rows.append({"CollectionID":cid,"Title":x.get("title",""),"ChildCount":len(kids),"UpdatedUTC":datetime.datetime.fromtimestamp(x.get("time_updated",0),datetime.timezone.utc).isoformat() if x.get("time_updated") else "",
  "Description":x.get("short_description",""),"URL":"https://steamcommunity.com/sharedfiles/filedetails/?id="+cid})
collection_rows.sort(key=lambda x:(-x["ChildCount"],x["Title"]))
with (B/"COLLECTION_OVERVIEW_EXPANDED.csv").open("w",encoding="utf-8-sig",newline="") as f:
 w=csv.DictWriter(f,fieldnames=list(collection_rows[0]));w.writeheader();w.writerows(collection_rows)
lines=[]
lines += ["# Barotrauma Steam Workshop Ecosystem Survey","",
"Snapshot: 2026-12-06 (Steam Workshop live browse + published-file metadata).",
"",
"## Scope and method",
"",
"- 651 live Workshop browse queries completed, 0 query failures.",
"- 30 official tag filters, each sampled across trend, most-recent and top-rated sorting, pages 1–5 (up to 450 entries per tag).",
"- 31 text-search terms, each sampled across trend and most-recent sorting, pages 1–3.",
"- Collections were separately sampled across trend, most-recent and top-rated sorting, pages 1–5.",
"- 5,626 unique browse entries were captured: 5,243 mod/item entries and 383 collections.",
"- Collection contents: 15,032 membership records, 3,646 distinct child IDs; 3,514 child records resolved, 132 unresolved.",
"- No preference filters were applied: no Chinese-language filter, no version/compatibility filter, no single-player filter, no performance filter, and no quality cutoff.",
"",
"Important: tag counts overlap; they are not additive. Keyword counts are text-search result totals and overlap heavily; they are not exact counts of semantically matching mods. Sample counts are not total ecosystem counts.",
"",
"## Overall Workshop scale",
"",
"| Segment | Live browse count |",
"|---|---:|",
"| Ready-to-use Workshop items | 85,606 |",
"| Collections | 75,422 |",
"",
"Steam's general Workshop counter displayed approximately 85,662 items during the same snapshot; the ready-to-use browse result count was 85,606.",
"",
"## Official tag taxonomy",
"",
"| Tag | Live result count | Captured sample count |",
"|---|---:|---:|"]
for r in tag_rows:
 lines.append(f'| {r["Tag"]} | {r["WorkshopCount"]} | {r["SampleCount"]} |')
lines += ["","The one-off or near-empty tags included Campaign, Character, Chinese, Lua, LuaCs and Multiplayer (one result each in the browse taxonomy). They should not be mistaken for broad category totals.",
"",
"## Cross-cutting text searches",
"",
"| Search term | Search result count | Sample entries |",
"|---|---:|---:|"]
for r in kw_rows:
 lines.append(f'| {r["Keyword"]} | {r["SearchResultCount"]} | {r["SampleCount"]} |')
lines += ["","These terms supplement the Workshop tags. For example, AI, bot and automation are searchable themes but are not substantial standalone tag categories.",
"",
"## Examples by tag (not recommendations)",
""]
for r in tag_rows:
 lines.append(f'### {r["Tag"]} — {r["WorkshopCount"]} tagged entries')
 lines.append(f'- Popular examples in sampled results: {r["PopularExamples"] or "—"}')
 lines.append(f'- Recent examples in sampled results: {r["RecentExamples"] or "—"}')
 lines.append("")
lines += ["## Collection ecosystem","",
f"- {len(cs)} distinct collections sampled across three sort modes and five pages per mode.",
f"- {len(mem)} collection-to-mod membership links.",
f"- {len({r['ChildID'] for r in mem if r['ChildID']})} distinct child mod IDs.",
f"- {len({r['ChildID'] for r in mem if r['ChildID']} & set(lookup))} resolved child IDs; {len({r['ChildID'] for r in mem if r['ChildID']}-set(lookup))} unresolved.",
"",
"### Most frequently included child items (sampled collections)",
"",
"| Workshop ID | Collection count | Item |",
"|---|---:|---|"]
for r in common[:35]:
 lines.append(f'| {r["WorkshopId"]} | {r["CollectionCount"]} | {clean(r["Title"])} |')
lines += ["","This frequency measures presence in the sampled collections, not quality or suitability.",
"",
"### Larger sampled collections",
"",
"| Collection | Items | Last updated (UTC) |",
"|---|---:|---|"]
for r in collection_rows[:50]:
 lines.append(f'| {clean(r["Title"])} ({r["CollectionID"]}) | {r["ChildCount"]} | {r["UpdatedUTC"][:10]} |')
lines += ["","## Files","",
"- BROWSE_SAMPLE_EXPANDED.csv: deduplicated mod/item and collection browse records.",
"- BROWSE_SNAPSHOT_EXPANDED.json: raw page-level results, including collection child lists.",
"- QUERY_SUMMARY_EXPANDED.csv: all 651 query counts and page metadata.",
"- TAG_OVERVIEW_EXPANDED.csv: tag counts and examples.",
"- KEYWORD_OVERVIEW_EXPANDED.csv: keyword result counts and examples.",
"- COLLECTION_OVERVIEW_EXPANDED.csv: sampled collections and child counts.",
"- COLLECTION_MEMBERSHIP_EXPANDED.csv: collection-to-child ID relationships.",
"- COLLECTION_CHILD_DETAILS_EXPANDED.csv: resolved metadata for collection child mods.",
"- COLLECTION_COMMON_ITEMS_EXPANDED.csv: most frequently included mods across sampled collections.",
"",
"## What this survey does not claim","",
"- It is not a complete crawl of all 85,606 mod/item entries or all 75,422 collections.",
"- Trend, recency and top-rated sorting produce a stratified sample, not a random statistical sample.",
"- No sampled mod has been approved, rejected, installed or tested.",
"- The survey does not yet determine latest-game compatibility, localization completeness, dependency correctness or load-order compatibility.",
"",
"Next stage should deepen coverage where pages remain large, then inspect ecosystem structure and representative works without applying user-preference filters."]
(B/"ECOSYSTEM_OVERVIEW.md").write_text("\n".join(lines),encoding="utf-8")
print("REPORT",B/"ECOSYSTEM_OVERVIEW.md")
print("MODS",len(mods),"COLLECTIONS",len(cs),"MEMBERSHIPS",len(mem),"UNIQUE_CHILD",len({r["ChildID"] for r in mem if r["ChildID"]}),"RESOLVED_CHILD",len({r["ChildID"] for r in mem if r["ChildID"]}&set(lookup)))
print("TAG_COUNTS")
for r in tag_rows:print(r["Tag"],r["WorkshopCount"],r["SampleCount"])
print("KEYWORD_COUNTS")
for r in kw_rows:print(r["Keyword"],r["SearchResultCount"])
print("COLLECTIONS_TOP10")
for r in collection_rows[:10]:print(r["CollectionID"],r["Title"],r["ChildCount"],r["UpdatedUTC"][:10])
print("COMMON_TOP15")
for r in common[:15]:print(r["WorkshopId"],r["CollectionCount"],r["Title"])

