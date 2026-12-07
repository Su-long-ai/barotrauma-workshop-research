#!/usr/bin/env python3
import csv, json, pathlib, collections, math

BASE = pathlib.Path("projects/latest_unrestricted_cn_2026-12-07/military_industrial")
OUT = BASE/"hardening"/"chain_topology_v1"
SOURCES = {
    "EA": BASE/"workshop_static_v1"/"EA",
    "DDA": BASE/"workshop_static_v1"/"DDA",
    "EK_ARMORY": BASE/"workshop_static_v1"/"EK_ARMORY",
    "EK_GUNNERY": BASE/"workshop_static_v1"/"EK_GUNNERY",
    "EK_UTILITIES": BASE/"workshop_static_v1"/"EK_UTILITIES",
    "EK_DOCKYARD": BASE/"workshop_static_v1"/"EK_DOCKYARD",
    "EK_DEFINITIVE": BASE/"workshop_static_v1"/"EK_DEFINITIVE",
    "TIDEBREAKER": BASE/"workshop_static_v1"/"TIDEBREAKER",
    "SAFS": BASE/"workshop_static_v1"/"SAFS",
    "AMMO_STORAGE": BASE/"workshop_static_v1"/"AMMO_STORAGE",
    "FFE": BASE/"supplement_static_v1"/"FFE",
    "ADVANCED_ARMOR": BASE/"second_wave_static_v1"/"ADVANCED_ARMOR",
    "SSPARKY": BASE/"second_wave_static_v1"/"SSPARKY_GUNNERY",
}
KEYS = list(SOURCES)

def rows(p):
    if not p.exists():
        return []
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def fnum(v):
    try: return float(v)
    except: return None

def percentile(vals, p):
    vals = sorted(v for v in vals if v is not None)
    if not vals: return None
    if len(vals) == 1: return vals[0]
    pos = (len(vals)-1)*p
    lo = int(math.floor(pos)); hi = int(math.ceil(pos))
    if lo == hi: return vals[lo]
    return vals[lo] + (vals[hi]-vals[lo])*(pos-lo)

def ammo_tokens(row):
    s = ";".join([row.get("tags",""), row.get("subcategory",""), row.get("category","")]).lower()
    out=set()
    for raw in s.replace(",",";").split(";"):
        t=raw.strip()
        if not t: continue
        if any(x in t for x in ("ammo","magazine","shell","round","missile","rocket","torpedo")):
            out.add(t)
    return out

result = {"packages":{}, "comparisons":[]}
catalogs = {}

for key in KEYS:
    cat = rows(SOURCES[key]/"ITEM_CATALOG.csv")
    rec = rows(SOURCES[key]/"RECIPE_EDGES.csv")
    store = rows(SOURCES[key]/"STORE_PRICES.csv")
    ids = {r["identifier"] for r in cat if r.get("identifier")}
    catalogs[key] = ids

    fab_edges = [r for r in rec if r.get("kind")=="fabricate" and r.get("owner") and r.get("item")]
    internal = [r for r in fab_edges if r["item"] in ids]
    external = [r for r in fab_edges if r["item"] not in ids]

    graph = collections.defaultdict(set)
    for r in internal:
        graph[r["owner"]].add(r["item"])

    memo={}
    visiting=set()
    cyclic=set()
    def depth(node):
        if node in memo: return memo[node]
        if node in visiting:
            cyclic.add(node)
            return 0
        visiting.add(node)
        deps=graph.get(node,set())
        d=1
        if deps:
            d=1+max(depth(x) for x in deps)
        visiting.remove(node)
        memo[node]=d
        return d
    for n in ids:
        depth(n)

    fabricators=collections.Counter()
    for r in fab_edges:
        for x in (r.get("fabricator") or "").split(","):
            x=x.strip()
            if x: fabricators[x]+=1

    store_items={r.get("identifier") for r in store if r.get("identifier")}
    weapon_rows=[]
    ammo_rows=[]
    for r in cat:
        s=(";".join([r.get("category",""),r.get("tags",""),r.get("subcategory","")])).lower()
        if any(x in s for x in ("weapon","gun","rifle","pistol","shotgun","cannon","turret")):
            weapon_rows.append(r)
        if any(x in s for x in ("ammo","magazine","shell","round","missile","rocket","torpedo")):
            ammo_rows.append(r)

    prices=[fnum(r.get("baseprice")) for r in cat if fnum(r.get("baseprice")) is not None]
    weapon_prices=[fnum(r.get("baseprice")) for r in weapon_rows if fnum(r.get("baseprice")) is not None]
    ammo_prices=[fnum(r.get("baseprice")) for r in ammo_rows if fnum(r.get("baseprice")) is not None]
    family_tokens=collections.Counter()
    for r in cat:
        for t in ammo_tokens(r): family_tokens[t]+=1

    external_ingredients=collections.Counter(r["item"] for r in external)
    internal_ingredients=collections.Counter(r["item"] for r in internal)
    depth_values=[memo.get(x,1) for x in ids]

    result["packages"][key]={
        "item_count":len(ids),
        "fabrication_edges":len(fab_edges),
        "internal_fabrication_edges":len(internal),
        "external_fabrication_edges":len(external),
        "internal_edge_ratio":round(len(internal)/len(fab_edges),4) if fab_edges else 0,
        "fabricable_products":len({r["owner"] for r in fab_edges}),
        "products_with_internal_dependencies":len(graph),
        "max_internal_chain_depth":max(depth_values) if depth_values else 0,
        "p90_internal_chain_depth":percentile(depth_values,.9),
        "cycle_nodes":sorted(cyclic),
        "top_internal_ingredients":internal_ingredients.most_common(30),
        "top_external_ingredients":external_ingredients.most_common(30),
        "fabricators":fabricators.most_common(),
        "store_items":len(store_items),
        "store_coverage_ratio":round(len(store_items)/len(ids),4) if ids else 0,
        "price":{"median":percentile(prices,.5),"p90":percentile(prices,.9),"max":max(prices) if prices else None},
        "weapon_price":{"median":percentile(weapon_prices,.5),"p90":percentile(weapon_prices,.9),"max":max(weapon_prices) if weapon_prices else None},
        "ammo_price":{"median":percentile(ammo_prices,.5),"p90":percentile(ammo_prices,.9),"max":max(ammo_prices) if ammo_prices else None},
        "ammo_family_tokens":family_tokens.most_common(60),
    }

for i,a in enumerate(KEYS):
    for b in KEYS[i+1:]:
        ia=catalogs[a]; ib=catalogs[b]
        result["comparisons"].append({
            "a":a, "b":b,
            "exact_item_overlap":len(ia&ib),
        })

OUT.mkdir(parents=True, exist_ok=True)
(OUT/"RESULT.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

lines=["# Military manufacturing/ammunition topology V1","",
       "Internal edge = fabrication ingredient whose identifier is defined by the same package. A low ratio means the package mainly consumes vanilla/shared resources; a high ratio indicates a more self-contained progression tree.",""]
for key in KEYS:
    p=result["packages"][key]
    lines += [
        f"## {key}",
        f"- Fabrication edges {p['fabrication_edges']}: internal {p['internal_fabrication_edges']} / external {p['external_fabrication_edges']} (internal ratio {p['internal_edge_ratio']}).",
        f"- Products with internal dependencies {p['products_with_internal_dependencies']}; max internal chain depth {p['max_internal_chain_depth']}; P90 depth {p['p90_internal_chain_depth']}.",
        f"- Store coverage {p['store_items']}/{p['item_count']} = {p['store_coverage_ratio']}.",
        f"- Weapon price median/P90/max {p['weapon_price']['median']} / {p['weapon_price']['p90']} / {p['weapon_price']['max']}; ammo {p['ammo_price']['median']} / {p['ammo_price']['p90']} / {p['ammo_price']['max']}.",
        f"- Fabricators: {p['fabricators'][:12]}.",
        f"- Top internal ingredients: {p['top_internal_ingredients'][:12]}.",
        f"- Top external ingredients: {p['top_external_ingredients'][:12]}.",
        ""
    ]
(OUT/"REPORT.md").write_text("\n".join(lines), encoding="utf-8")
