#!/usr/bin/env python3
import argparse,csv,io,json,pathlib,sys

H="701727a52ff5822389ffa9f72423f01154a461e5dc9d081d2bfdf94db0ba1155"
ap=argparse.ArgumentParser()
ap.add_argument("--registry",default="docs/governance/GLOBAL_MOD_REGISTRY.csv")
ap.add_argument("--g8",default="projects/product_candidate/runtime/b1_final_r13_g8_v1/RESULT.json")
ap.add_argument("--performance",default=f"projects/performance_stability_b1_final/{H}/FINAL_RESULT.json")
ap.add_argument("--semantic",default="projects/product_candidate/runtime/b1_final_r13_semantic_g8_v1/RESULT.json")
a=ap.parse_args()
g8=json.loads(pathlib.Path(a.g8).read_text(encoding="utf-8"))
if not (g8.get("pass") and g8.get("composition_sha256")==H):
    raise SystemExit("refusing registry promotion without exact passing G8 receipt")
p=pathlib.Path(a.registry)
rows=list(csv.DictReader(io.StringIO(p.read_text(encoding="utf-8-sig"))))
fields=list(rows[0].keys()) if rows else []
changed=[]
for r in rows:
    required={x.strip() for x in (r.get("RequiredServerGates") or "").split("|") if x.strip()}
    if "G8" not in required: continue
    # G8 is machine-side final-composition evidence only. ClientGate is intentionally untouched.
    r["G8_FinalComposition"]="PASS_EXACT"
    ev=r.get("Evidence") or ""
    for x in (a.g8,a.performance,a.semantic):
        if x not in ev: ev += (";" if ev else "")+x
    r["Evidence"]=ev
    if r.get("PromotionState")=="RESEARCH":
        # Preserve promotion state: owner graphical gates may still be outstanding.
        pass
    changed.append(r["RegistryId"])
out=io.StringIO(newline="")
w=csv.DictWriter(out,fieldnames=fields,lineterminator="\n",quoting=csv.QUOTE_MINIMAL)
w.writeheader();w.writerows(rows)
p.write_text(out.getvalue(),encoding="utf-8",newline="")
print(json.dumps({"composition_sha256":H,"updated_g8_rows":changed,"count":len(changed),
                  "client_gate_mutated":False},ensure_ascii=False,indent=2))
