#!/usr/bin/env python3
import argparse,csv,json
from pathlib import Path

def read_csv(path):
    if not path.exists(): return []
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def load(root):
    root=Path(root)
    items=read_csv(root/"ITEM_CATALOG.csv")
    ovs=read_csv(root/"OVERRIDES.csv")
    stores=read_csv(root/"STORE_PRICES.csv")
    recipes=read_csv(root/"RECIPE_EDGES.csv")
    ids={x["identifier"] for x in items if x.get("identifier")}
    ov={(x.get("inner_tag",""),x.get("target_identifier","")) for x in ovs if x.get("target_identifier")}
    store_ids={x.get("storeidentifier","") for x in stores if x.get("storeidentifier")}
    ingredients={x.get("item","") for x in recipes if x.get("item")}
    return {"root":str(root),"ids":ids,"ov":ov,"store_ids":store_ids,"ingredients":ingredients}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("a"); ap.add_argument("b"); ap.add_argument("out")
    ap.add_argument("--name-a",default="A"); ap.add_argument("--name-b",default="B")
    args=ap.parse_args()
    A=load(args.a); B=load(args.b)
    shared_ids=sorted(A["ids"] & B["ids"],key=str.lower)
    shared_ov=sorted(A["ov"] & B["ov"])
    a_ids_hit_by_b=sorted((i,t) for t,i in B["ov"] if i and i in A["ids"])
    b_ids_hit_by_a=sorted((i,t) for t,i in A["ov"] if i and i in B["ids"])
    shared_stores=sorted(A["store_ids"] & B["store_ids"])
    shared_ingredients=sorted(A["ingredients"] & B["ingredients"],key=str.lower)
    risk="LOW_STATIC"
    if shared_ids or shared_ov or a_ids_hit_by_b or b_ids_hit_by_a: risk="MATERIAL_STATIC"
    elif shared_stores: risk="ECONOMY_TOUCH"
    result={
      "a":args.name_a,"b":args.name_b,
      "a_item_ids":len(A["ids"]),"b_item_ids":len(B["ids"]),
      "exact_item_id_overlap_count":len(shared_ids),"exact_item_id_overlap":shared_ids,
      "exact_override_target_overlap_count":len(shared_ov),
      "exact_override_target_overlap":[{"tag":t,"identifier":i} for t,i in shared_ov],
      "a_item_ids_overridden_by_b_count":len(a_ids_hit_by_b),
      "a_item_ids_overridden_by_b":[{"identifier":i,"tag":t} for i,t in a_ids_hit_by_b],
      "b_item_ids_overridden_by_a_count":len(b_ids_hit_by_a),
      "b_item_ids_overridden_by_a":[{"identifier":i,"tag":t} for i,t in b_ids_hit_by_a],
      "shared_store_identifier_count":len(shared_stores),"shared_store_identifiers":shared_stores,
      "shared_recipe_ingredient_identifier_count":len(shared_ingredients),
      "shared_recipe_ingredient_identifiers":shared_ingredients,
      "static_risk":risk,
      "interpretation":"Exact identifier/override collisions are structural evidence; shared ingredients/stores are integration signals, not automatically conflicts."
    }
    out=Path(args.out);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if not isinstance(v,list)},ensure_ascii=False,indent=2))

if __name__=="__main__": main()
