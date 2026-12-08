#!/usr/bin/env python3
from __future__ import annotations
import argparse,json,pathlib,re,sys

FULL_SHA=re.compile(r"^[0-9a-f]{40}$")
PENDING=re.compile(r"PENDING|TODO|TBD|UNRESOLVED",re.I)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("manifest",type=pathlib.Path)
    ap.add_argument("--allow-pending-hostile",action="store_true")
    ap.add_argument("--report",type=pathlib.Path)
    a=ap.parse_args()
    o=json.loads(a.manifest.read_text(encoding="utf-8"))
    errors=[];warnings=[]

    cand=o.get("candidate_profile") or {}
    if not re.fullmatch(r"[0-9a-f]{64}",str(cand.get("sha256",""))):
        errors.append("candidate_profile.sha256 must be exact 64-hex SHA-256")
    if cand.get("static_gate_run")!=48152437176:
        warnings.append(f"static gate run drifted: {cand.get('static_gate_run')}")

    sources=o.get("pinned_sources") or {}
    required={"world","fleet_military","military_support","g6_harness","compat_global_adversarial","hostile"}
    missing=sorted(required-set(sources))
    if missing: errors.append("missing pinned_sources: "+",".join(missing))

    for name in sorted(required & set(sources)):
        ref=str((sources.get(name) or {}).get("ref",""))
        if name=="hostile" and a.allow_pending_hostile and PENDING.search(ref):
            warnings.append("hostile source intentionally pending exact EP production fix")
            continue
        if not FULL_SHA.fullmatch(ref):
            errors.append(f"pinned_sources.{name}.ref is not an immutable full commit SHA: {ref!r}")

    locals_=o.get("local_packages") or []
    names=[str(x.get("name","")) for x in locals_]
    if len(locals_)!=12:
        errors.append(f"expected 12 local packages, got {len(locals_)}")
    if len(set(names))!=len(names):
        errors.append("duplicate local package names")
    for x in locals_:
        source=str(x.get("source",""))
        if source=="generated_fleet":
            if not str(x.get("source_workshop_id","")).isdigit():
                errors.append(f"generated fleet local missing source_workshop_id: {x.get('name')}")
            if not x.get("generator"):
                errors.append(f"generated fleet local missing generator: {x.get('name')}")
        else:
            if source not in sources:
                errors.append(f"local {x.get('name')} references unknown source {source}")
            if not x.get("path"):
                errors.append(f"local {x.get('name')} missing path")

    source_only=[str(x) for x in o.get("source_only_workshop_downloads") or []]
    if sorted(source_only)!=sorted(["3724580862","3844743799","3851090051"]):
        errors.append(f"source-only fleet Workshop set drifted: {source_only}")

    g6=o.get("g6_harness") or {}
    if g6.get("source")!="g6_harness":
        errors.append("g6_harness.source must resolve to canonical g6_harness pin")
    expected_g6={
      "scripts/probe_station_transition_g6.py":"1dcddb5b8483ed2d0cc8046184dab0a8d08b2586",
      "scripts/materialize_g6_profile.py":"d2258afa105dbb245bb154c580e8eead2e26907a",
      "scripts/patch_g6_fakeclient.py":"8e36eef2f59cb61fc8486219055f76f90ededc28",
      "scripts/pack_g6_receipt.py":"9fb0094bd5de64054d0b04190ca8743204ed230a",
      "scripts/validate_g6_result.py":"49771fa1e7438d2a085e1cfa68671945c53b7b05",
      "scripts/validate_g6_runtime_logs.py":"20af3bf10c0f4cdd910d6ffe82b825d9301ade3e",
    }
    observed={str(x.get("path")):str(x.get("blob_sha","")) for x in g6.get("files") or []}
    if observed!=expected_g6:
        errors.append("canonical G6 tool blob map drifted")

    transforms=o.get("hostile_runtime_transforms") or []
    ep=next((x for x in transforms if str(x.get("workshop_id"))=="3790825866"),None)
    ae=next((x for x in transforms if str(x.get("workshop_id"))=="3810623890"),None)
    if ep is None or ae is None:
        errors.append("hostile runtime transforms must include EP and Adaptive")
    if ep is not None:
        steps=" | ".join(map(str,ep.get("steps") or []))
        if not a.allow_pending_hostile and PENDING.search(steps):
            errors.append("EP runtime transform still contains a pending production repair")
        elif a.allow_pending_hostile and PENDING.search(steps):
            warnings.append("EP runtime transform intentionally pending production repair")

    rec={
      "schema":"qyz.hostile-world-full-g8-build-manifest-validation.v1",
      "manifest":str(a.manifest),
      "allow_pending_hostile":a.allow_pending_hostile,
      "candidate_profile_sha256":cand.get("sha256"),
      "pinned_source_count":len(sources),
      "local_package_count":len(locals_),
      "source_only_workshop_downloads":source_only,
      "warnings":warnings,
      "errors":errors,
      "ready_for_final_runtime":not errors and not any("pending" in x.lower() for x in warnings),
      "pass":not errors,
    }
    if a.report:
        a.report.parent.mkdir(parents=True,exist_ok=True)
        a.report.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(rec,ensure_ascii=False,indent=2))
    if errors: raise SystemExit(2)

if __name__=="__main__":main()
