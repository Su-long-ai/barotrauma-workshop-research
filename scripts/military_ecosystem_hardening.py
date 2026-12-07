#!/usr/bin/env python3
import csv,json,statistics,pathlib,collections,itertools
ROOT=pathlib.Path("projects/latest_unrestricted_cn_2026-12-07/military_industrial/workshop_static_v1")
OUT=pathlib.Path("projects/latest_unrestricted_cn_2026-12-07/military_industrial/hardening/ecosystem_v1")
KEYS=["EA","DDA","EK_ARMORY","EK_GUNNERY","EK_UTILITIES","EK_DOCKYARD","EK_DEFINITIVE","TIDEBREAKER"]

def rows(p):
    if not p.exists(): return []
    with p.open(encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
def num(x):
    try:return float(x)
    except:return None
def q(vals,p):
    vals=sorted(v for v in vals if v is not None)
    if not vals:return None
    if len(vals)==1:return vals[0]
    i=(len(vals)-1)*p; a=int(i); b=min(a+1,len(vals)-1); t=i-a
    return vals[a]*(1-t)+vals[b]*t
cats={}; recipes={}; stores={}
id_owner=collections.defaultdict(list)
for k in KEYS:
    cats[k]=rows(ROOT/k/"ITEM_CATALOG.csv")
    recipes[k]=rows(ROOT/k/"RECIPE_EDGES.csv")
    stores[k]=rows(ROOT/k/"STORE_PRICES.csv")
    for r in cats[k]:
        if r.get("identifier"): id_owner[r["identifier"]].append(k)

def is_weapon(r):
    s=(";".join([r.get("category",""),r.get("tags",""),r.get("subcategory","")])).lower()
    return any(x in s for x in ("weapon","gun","turret","rifle","pistol","shotgun","cannon"))
def is_ammo(r):
    s=(";".join([r.get("category",""),r.get("tags",""),r.get("subcategory","")])).lower()
    return any(x in s for x in ("ammo","magazine","shell","round","missile","rocket"))
def token_set(rs):
    out=set()
    for r in rs:
        if not is_weapon(r): continue
        for f in ("tags","subcategory","category"):
            for t in (r.get(f,"") or "").lower().replace(",",";").split(";"):
                t=t.strip()
                if t and len(t)>2: out.add(t)
    return out

pkgs={}
for k in KEYS:
    c=cats[k]; w=[r for r in c if is_weapon(r)]; a=[r for r in c if is_ammo(r)]
    priced=[num(r.get("baseprice")) for r in c if num(r.get("baseprice")) is not None]
    wprice=[num(r.get("baseprice")) for r in w if num(r.get("baseprice")) is not None]
    aprice=[num(r.get("baseprice")) for r in a if num(r.get("baseprice")) is not None]
    fab={r["owner"] for r in recipes[k] if r.get("kind")=="fabricate" and r.get("owner")}
    dec={r["owner"] for r in recipes[k] if r.get("kind")=="deconstruct" and r.get("owner")}
    storeids={r.get("storeidentifier","") for r in stores[k] if r.get("storeidentifier")}
    ingredients=collections.Counter(r.get("item","") for r in recipes[k] if r.get("kind")=="fabricate" and r.get("item"))
    cross=[]
    for r in recipes[k]:
        if r.get("kind")!="fabricate": continue
        owners=[x for x in id_owner.get(r.get("item",""),[]) if x!=k]
        if owners: cross.append({"owner":r.get("owner"),"ingredient":r.get("item"),"provider_packages":owners,"amount":r.get("amount"),"fabricator":r.get("fabricator")})
    pkgs[k]={
        "items":len(c),"weapon_like":len(w),"ammo_like":len(a),"fabricable_items":len(fab),"deconstructable_items":len(dec),
        "store_rows":len(stores[k]),"stores":sorted(storeids),
        "price":{"count":len(priced),"median":q(priced,.5),"p75":q(priced,.75),"p90":q(priced,.9),"max":max(priced) if priced else None},
        "weapon_price":{"count":len(wprice),"median":q(wprice,.5),"p75":q(wprice,.75),"p90":q(wprice,.9),"max":max(wprice) if wprice else None},
        "ammo_price":{"count":len(aprice),"median":q(aprice,.5),"p75":q(aprice,.75),"p90":q(aprice,.9),"max":max(aprice) if aprice else None},
        "top_fabrication_ingredients":ingredients.most_common(25),
        "cross_package_recipe_refs":cross[:250],
        "weapon_semantic_tokens":sorted(token_set(c))
    }
pairs=[]
for a,b in itertools.combinations(KEYS,2):
    ia={r.get("identifier") for r in cats[a] if r.get("identifier")}; ib={r.get("identifier") for r in cats[b] if r.get("identifier")}
    ta=set(pkgs[a]["weapon_semantic_tokens"]); tb=set(pkgs[b]["weapon_semantic_tokens"])
    pairs.append({"a":a,"b":b,"exact_item_overlap":sorted(ia&ib),"weapon_token_jaccard":round(len(ta&tb)/max(1,len(ta|tb)),4),"shared_weapon_tokens":sorted(ta&tb)})
result={"packages":pkgs,"pairs":pairs}
OUT.mkdir(parents=True,exist_ok=True)
(OUT/"RESULT.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
lines=["# Military ecosystem hardening V1","", "Static progression/manufacturing/economy comparison from committed current-package audits.",""]
for k in KEYS:
    p=pkgs[k]; lines += [f"## {k}",f"- items {p['items']}; weapon-like {p['weapon_like']}; ammo-like {p['ammo_like']}; fabricable {p['fabricable_items']}; store rows {p['store_rows']}.",f"- weapon price median/p90/max: {p['weapon_price']['median']} / {p['weapon_price']['p90']} / {p['weapon_price']['max']}.",f"- direct cross-package fabrication references: {len(p['cross_package_recipe_refs'])}.",""]
lines += ["## Pair semantic overlap (highest first)"]
for x in sorted(pairs,key=lambda z:z["weapon_token_jaccard"],reverse=True)[:15]:
    lines.append(f"- {x['a']} vs {x['b']}: token Jaccard {x['weapon_token_jaccard']}; exact item IDs {len(x['exact_item_overlap'])}.")
(OUT/"REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
