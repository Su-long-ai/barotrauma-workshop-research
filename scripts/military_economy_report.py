#!/usr/bin/env python3
import argparse,csv,json
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations

def read_csv(p):
    p=Path(p)
    if not p.exists(): return []
    with p.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def load(label,root):
    root=Path(root)
    items=read_csv(root/"ITEM_CATALOG.csv")
    stores=read_csv(root/"STORE_PRICES.csv")
    recipes=read_csv(root/"RECIPE_EDGES.csv")
    ids={r.get("identifier","") for r in items if r.get("identifier")}
    store_rows=defaultdict(list)
    for r in stores:
        sid=r.get("storeidentifier","") or "(baseprice/no-specific-store)"
        store_rows[sid].append(r)
    fab=[r for r in recipes if r.get("kind")=="fabricate"]
    decon=[r for r in recipes if r.get("kind")=="deconstruct"]
    external=Counter(r.get("item","") for r in fab if r.get("item") and r.get("item") not in ids)
    return {
      "label":label,"root":str(root),"ids":ids,
      "items":items,"stores":stores,"recipes":recipes,
      "store_ids":{x for x in store_rows if x!="(baseprice/no-specific-store)"},
      "store_distribution":{k:{
        "price_rows":len(v),
        "distinct_items":len({x.get("identifier","") for x in v if x.get("identifier")})
      } for k,v in sorted(store_rows.items())},
      "fabricate_edges":len(fab),"deconstruct_edges":len(decon),
      "fabricable_items":len({r.get("owner","") for r in fab if r.get("owner")}),
      "deconstructable_items":len({r.get("owner","") for r in decon if r.get("owner")}),
      "external_fabrication_ingredients":external
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("packages",nargs="+",help="LABEL=DIR")
    a=ap.parse_args()
    packs=[]
    for spec in a.packages:
        label,path=spec.split("=",1)
        packs.append(load(label,path))
    result={"packages":{},"pairwise_store_integration":[]}
    for p in packs:
        result["packages"][p["label"]]={
          "item_count":len(p["ids"]),
          "store_price_rows":len(p["stores"]),
          "store_distribution":p["store_distribution"],
          "fabricate_edges":p["fabricate_edges"],
          "deconstruct_edges":p["deconstruct_edges"],
          "fabricable_items":p["fabricable_items"],
          "deconstructable_items":p["deconstructable_items"],
          "top_external_fabrication_ingredients":p["external_fabrication_ingredients"].most_common(50)
        }
    for A,B in combinations(packs,2):
        shared=sorted(A["store_ids"]&B["store_ids"])
        result["pairwise_store_integration"].append({
          "A":A["label"],"B":B["label"],
          "shared_named_store_count":len(shared),
          "shared_named_stores":shared
        })
    all_store_owners=defaultdict(list)
    for p in packs:
        for s in p["store_ids"]: all_store_owners[s].append(p["label"])
    result["shared_store_owners"]={
      s:owners for s,owners in sorted(all_store_owners.items()) if len(owners)>1
    }
    dst=Path(a.out);dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
      "packages":{k:{
        "item_count":v["item_count"],"store_price_rows":v["store_price_rows"],
        "fabricable_items":v["fabricable_items"],"deconstructable_items":v["deconstructable_items"]
      } for k,v in result["packages"].items()},
      "shared_store_owners":result["shared_store_owners"]
    },ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
