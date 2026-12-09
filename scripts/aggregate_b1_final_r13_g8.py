#!/usr/bin/env python3
import argparse,json,pathlib,sys

H="701727a52ff5822389ffa9f72423f01154a461e5dc9d081d2bfdf94db0ba1155"
def load(p):
    p=pathlib.Path(p)
    return json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else None
def bound(x):
    return bool(x and x.get("pass") and x.get("composition_sha256")==H)

ap=argparse.ArgumentParser()
ap.add_argument("--semantic",default="projects/product_candidate/runtime/b1_final_r13_semantic_g8_v1/RESULT.json")
ap.add_argument("--performance",default=f"projects/performance_stability_b1_final/{H}/FINAL_RESULT.json")
ap.add_argument("--g6",default="projects/product_candidate_runtime/b1_final_no_ep_g6_v1/RESULT.json")
ap.add_argument("--runtime",default="projects/product_candidate/runtime/b1_final_no_ep_v1/RESULT.json")
ap.add_argument("--out",default="projects/product_candidate/runtime/b1_final_r13_g8_v1/RESULT.json")
a=ap.parse_args()
sem,perf,g6,run=map(load,[a.semantic,a.performance,a.g6,a.runtime])
checks={
 "exact_windows_runtime":bool(run and run.get("pass") and run.get("composition_repo_sha256")==H),
 "exact_windows_semantic_g4":bound(sem),
 "exact_windows_performance_g7":bound(perf),
 "exact_final_g6":bool(g6 and g6.get("profile_g6_pass") and g6.get("profile_sha256")==H)
}
r={
 "schema":"qyz.b1-final-r13-g8.v1",
 "composition_sha256":H,
 "package_count":46,
 "checks":checks,
 "evidence":{
   "runtime":a.runtime,
   "semantic_g4":a.semantic,
   "performance_g7":a.performance,
   "g6":a.g6
 },
 "client_gate":"OWNER_GRAPHICAL_ACCEPTANCE_SEPARATE",
 "evidence_boundary":"Machine-side G8 only. Windows graphical CLIENT_PASS is not implied and remains owner-controlled.",
 "pass":all(checks.values())
}
out=pathlib.Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(r,indent=2))
raise SystemExit(0 if r["pass"] else 2)
