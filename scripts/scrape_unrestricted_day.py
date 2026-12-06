import urllib.request, urllib.parse, re, json, pathlib, time, concurrent.futures, csv, datetime, collections

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "projects" / "latest_unrestricted_cn_2026-12-07" / "data"
OUT.mkdir(parents=True, exist_ok=True)

HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"}

GLOBAL_SORTS = ["totaluniquesubscribers", "toprated", "trend", "lastupdated", "mostrecent"]
TAG_SORTS = ["toprated", "trend", "lastupdated"]
COLLECTION_SORTS = ["toprated", "trend", "lastupdated"]

TAGS = [
    "Submarine", "Mission", "Item", "Item Assembly", "Monster", "Language",
    "Event set", "Total conversion", "Art", "Environment", "Outpost",
    "Beacon station", "Wreck", "Ruin", "Weapons", "Equipment", "Medical",
    "Gameplay mechanics", "QOL", "Client-side", "Server-side", "Game mode",
    "Library", "Home & Harbor Expansion"
]

KEYWORDS = [
    "Chinese", "Simplified Chinese", "中文", "汉化", "简体中文",
    "LuaCs", "plugin", "performance", "optimization", "loading",
    "AI", "bot", "crew", "singleplayer", "multiplayer",
    "campaign", "mission", "faction", "outpost", "wreck", "ruin", "beacon",
    "monster", "creature", "weapon", "armory", "medical", "surgery",
    "sonar", "reactor", "inventory", "crafting", "talent", "job",
    "immersion", "graphics", "animation", "sound", "quality of life"
]

def parse_page(kind, value, sort, page):
    q = {
        "appid": "602960",
        "browsesort": sort,
        "actualsort": sort,
        "section": "collections" if kind == "collection" else "readytouseitems",
        "p": str(page),
        "numperpage": "30",
        "l": "english",
    }
    if kind == "tag" and value:
        q["requiredtags[]"] = value
    elif kind == "keyword" and value:
        q["searchtext"] = value

    url = "https://steamcommunity.com/workshop/browse/?" + urllib.parse.urlencode(q)
    err = ""
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers=HEAD)
            with urllib.request.urlopen(req, timeout=40) as resp:
                text = resp.read().decode("utf-8", "replace")

            total = re.search(r'total_count\\":(\d+)', text)
            payload = re.search(r'results\\":\[(.*?)\],\\\"next_cursor', text, re.S)
            items = []
            if payload:
                decoded = json.loads('"' + payload.group(1) + '"')
                items = json.loads("[" + decoded + "]")

            for x in items:
                x["_discovery_kind"] = kind
                x["_discovery_value"] = value
                x["_requested_sort"] = sort
                x["_page"] = page

            return {
                "kind": kind, "value": value, "sort": sort, "page": page,
                "url": url, "total": int(total.group(1)) if total else None,
                "items": items, "bytes": len(text), "error": ""
            }
        except Exception as e:
            err = repr(e)
            time.sleep(1.5 * (attempt + 1))
    return {
        "kind": kind, "value": value, "sort": sort, "page": page,
        "url": url, "total": None, "items": [], "bytes": 0, "error": err
    }

jobs = []

# Broad global ranks: enough depth to capture both classics and current movers.
for sort in GLOBAL_SORTS:
    for page in range(1, 21):
        jobs.append(("global", "", sort, page))

# Category leaders: no category preference; equal discovery budget.
for tag in TAGS:
    for sort in TAG_SORTS:
        for page in range(1, 7):
            jobs.append(("tag", tag, sort, page))

# Search-language and functional terms for long-tail discovery.
for kw in KEYWORDS:
    for sort in ["trend", "toprated", "lastupdated"]:
        for page in range(1, 4):
            jobs.append(("keyword", kw, sort, page))

# Curated collections are evidence sources and later dependency/compatibility seeds.
for sort in COLLECTION_SORTS:
    for page in range(1, 11):
        jobs.append(("collection", "", sort, page))

results = []
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
    futs = [ex.submit(parse_page, *j) for j in jobs]
    for i, fut in enumerate(concurrent.futures.as_completed(futs), 1):
        results.append(fut.result())
        if i % 100 == 0:
            print("PROGRESS", i, "/", len(jobs), flush=True)

results.sort(key=lambda x: (x["kind"], x["value"], x["sort"], x["page"]))
(OUT / "browse_snapshot.json").write_text(
    json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
)

byid = {}
for pg in results:
    for x in pg["items"]:
        wid = str(x.get("publishedfileid") or "")
        if not wid:
            continue
        row = byid.setdefault(wid, dict(x))
        row.setdefault("DiscoverySources", [])
        row.setdefault("SignalCounts", collections.Counter())
        src = f'{pg["kind"]}:{pg["value"] or "all"}:{pg["sort"]}:p{pg["page"]}'
        if src not in row["DiscoverySources"]:
            row["DiscoverySources"].append(src)
        row["SignalCounts"][pg["sort"]] += 1

def dt(v):
    try:
        return datetime.datetime.fromtimestamp(int(v), datetime.timezone.utc).isoformat()
    except Exception:
        return ""

fields = [
    "WorkshopId", "Title", "ShortDescription", "Tags",
    "Subscriptions", "LifetimeSubscriptions", "Favorites", "LifetimeFavorites",
    "Views", "Comments", "TimeCreatedUTC", "TimeUpdatedUTC", "FileSize",
    "NumChildren", "SignalTotalUniqueSubscribers", "SignalTopRated",
    "SignalTrend", "SignalLastUpdated", "SignalMostRecent",
    "DiscoverySourceCount", "DiscoverySources", "PreviewURL", "URL"
]

rows = []
for wid, x in byid.items():
    sig = x.get("SignalCounts", {})
    rows.append({
        "WorkshopId": wid,
        "Title": x.get("title", ""),
        "ShortDescription": x.get("short_description", ""),
        "Tags": "; ".join(t.get("tag", "") for t in (x.get("tags") or []) if isinstance(t, dict)),
        "Subscriptions": x.get("subscriptions", ""),
        "LifetimeSubscriptions": x.get("lifetime_subscriptions", ""),
        "Favorites": x.get("favorited", ""),
        "LifetimeFavorites": x.get("lifetime_favorited", ""),
        "Views": x.get("views", ""),
        "Comments": x.get("num_comments_public", ""),
        "TimeCreatedUTC": dt(x.get("time_created")),
        "TimeUpdatedUTC": dt(x.get("time_updated")),
        "FileSize": x.get("file_size", ""),
        "NumChildren": x.get("num_children", ""),
        "SignalTotalUniqueSubscribers": sig.get("totaluniquesubscribers", 0),
        "SignalTopRated": sig.get("toprated", 0),
        "SignalTrend": sig.get("trend", 0),
        "SignalLastUpdated": sig.get("lastupdated", 0),
        "SignalMostRecent": sig.get("mostrecent", 0),
        "DiscoverySourceCount": len(x.get("DiscoverySources", [])),
        "DiscoverySources": "; ".join(x.get("DiscoverySources", [])),
        "PreviewURL": x.get("preview_url", ""),
        "URL": "https://steamcommunity.com/sharedfiles/filedetails/?id=" + wid,
    })

rows.sort(key=lambda r: (
    -int(r["DiscoverySourceCount"] or 0),
    -int(r["LifetimeSubscriptions"] or 0) if str(r["LifetimeSubscriptions"]).isdigit() else 0,
    r["WorkshopId"],
))

with (OUT / "discovery_candidates.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)

with (OUT / "query_summary.csv").open("w", encoding="utf-8-sig", newline="") as f:
    qfields = ["kind", "value", "sort", "page", "total", "sample_count", "bytes", "error"]
    w = csv.DictWriter(f, fieldnames=qfields)
    w.writeheader()
    for x in results:
        w.writerow({
            "kind": x["kind"], "value": x["value"], "sort": x["sort"], "page": x["page"],
            "total": x["total"], "sample_count": len(x["items"]),
            "bytes": x["bytes"], "error": x["error"],
        })

summary = {
    "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "queries": len(results),
    "failed_queries": sum(bool(x["error"]) for x in results),
    "unique_workshop_objects": len(rows),
    "by_kind_queries": dict(collections.Counter(x["kind"] for x in results)),
    "top_multi_signal": [
        {
            "WorkshopId": r["WorkshopId"],
            "Title": r["Title"],
            "DiscoverySourceCount": r["DiscoverySourceCount"],
            "LifetimeSubscriptions": r["LifetimeSubscriptions"],
            "TimeUpdatedUTC": r["TimeUpdatedUTC"],
        }
        for r in rows[:100]
    ],
}
(OUT / "scan_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
