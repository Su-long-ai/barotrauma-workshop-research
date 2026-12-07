#!/usr/bin/env python3
import argparse,csv,json
from pathlib import Path
from itertools import combinations
from collections import defaultdict

def read_csv(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def load(label,root):
    root=Path(root)
    ids={r.get("identifier","") for r in read_csv(root/"ITEM_CATALOG.csv") if r.get("identifier")}
    ovs={(r.get("inner_tag",""),r.get("target_identifier","")) for r in read_csv(root/"OVERRIDES.csv") if r.get("target_identifier")}
    ingredients={r.get("item","") for r in read_csv(root/"RECIPE_EDGES.csv") if r.get("item")}
    stores={r.get("storeidentifier","") for r in read_csv(root/"STORE_PRICES.csv") if r.get("storeidentifier")}
    return {"label":label,"root":str(root),"ids":ids,"ovs":ovs,"ingredients":ingredients,"stores":stores}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("packages",nargs="+",help="LABEL=DIR")
    a=ap.parse_args()
    packs=[]
    for spec in a.packages:
        if "=" not in spec: raise SystemExit("package must be LABEL=DIR")
        label,path=spec.split("=",1)
        packs.append(load(label,path))

    pairwise=[]
    for A,B in combinations(packs,2):
        ids=sorted(A["ids"]&B["ids"],key=str.lower)
        ovs=sorted(A["ovs"]&B["ovs"])
        ingredients=sorted(A["ingredients"]&B["ingredients"],key=str.lower)
        stores=sorted(A["stores"]&B["stores"],key=str.lower)
        pairwise.append({
            "A":A["label"],"B":B["label"],
            "exact_item_id_overlap_count":len(ids),"exact_item_id_overlap":ids,
            "exact_override_target_overlap_count":len(ovs),
            "exact_override_target_overlap":[{"tag":t,"identifier":i} for t,i in ovs],
            "shared_recipe_ingredient_count":len(ingredients),
            "shared_recipe_ingredients":ingredients,
            "shared_store_identifier_count":len(stores),
            "shared_store_identifiers":stores
        })

    id_owners=defaultdict(list); ov_owners=defaultdict(list)
    for p in packs:
        for x in p["ids"]: id_owners[x].append(p["label"])
        for t,i in p["ovs"]: ov_owners[(t,i)].append(p["label"])
    dup_ids=[{"identifier":k,"owners":v} for k,v in sorted(id_owners.items(),key=lambda x:x[0].lower()) if len(v)>1]
    dup_ovs=[{"tag":k[0],"identifier":k[1],"owners":v} for k,v in sorted(ov_owners.items()) if len(v)>1]
    out={
        "packages":{p["label"]:{"root":p["root"],"item_ids":len(p["ids"]),"override_targets":len(p["ovs"])} for p in packs},
        "combined_unique_item_ids":len(id_owners),
        "cross_package_duplicate_item_id_count":len(dup_ids),
        "cross_package_duplicate_item_ids":dup_ids,
        "cross_package_shared_override_target_count":len(dup_ovs),
        "cross_package_shared_override_targets":dup_ovs,
        "pairwise":pairwise
    }
    dst=Path(a.out);dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
        "packages":list(out["packages"]),
        "combined_unique_item_ids":out["combined_unique_item_ids"],
        "cross_package_duplicate_item_id_count":out["cross_package_duplicate_item_id_count"],
        "cross_package_shared_override_target_count":out["cross_package_shared_override_target_count"]
    },ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
