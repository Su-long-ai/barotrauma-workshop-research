#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,pathlib,sys

ROOT=pathlib.Path(__file__).resolve().parents[1]
EXPECTED="4e3fbbec4d7f9726e164896a6cea026bcc38f87da30deb0764522d38b8383bfe"

PATHS={
 "runtime":ROOT/"projects/product_candidate/runtime/b1_final_r14_runtime_v1/RESULT.json",
 "sp1":ROOT/"projects/product_candidate/runtime/b1_final_sp1_dtvn_direct_v1/RESULT.json",
 "g6":ROOT/"projects/product_candidate/runtime/b1_final_r14_g6_v1/RESULT.json",
 "semantic":ROOT/"projects/product_candidate/runtime/b1_final_r14_semantic_g8_v1/RESULT.json",
}
PROFILE=ROOT/"projects/product_candidate/B1_FINAL_V1.xml"
OUT=ROOT/"projects/product_candidate/runtime/b1_final_r14_g8_v1/RESULT.json"

def load(p):
    return json.loads(pathlib.Path(p).read_text(encoding="utf-8-sig"))

def canonical_hash(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes().replace(b"\r\n",b"\n")).hexdigest()

def main():
    errors=[]
    docs={}
    for k,p in PATHS.items():
        if not p.exists():
            errors.append(f"MISSING_{k.upper()}")
            continue
        try: docs[k]=load(p)
        except Exception as e: errors.append(f"MALFORMED_{k.upper()}:{e!r}")

    ph=canonical_hash(PROFILE)
    if ph!=EXPECTED: errors.append("PROFILE_HASH")

    runtime=docs.get("runtime") or {}
    rb=runtime.get("binding") or {}
    life=runtime.get("dtvn_lifecycle") or {}
    runtime_ok=bool(
        runtime.get("schema")=="qyz.product-b1-final-runtime.v1"
        and runtime.get("pass") is True
        and runtime.get("composition_repo_sha256")==EXPECTED
        and rb.get("composition_repo_sha256")==EXPECTED
        and rb.get("runtime_profile_sha256")==EXPECTED
        and rb.get("package_count")==47
        and rb.get("workshop_count")==30
        and rb.get("local_count")==17
        and life.get("pass") is True
        and life.get("submarine")=="DTV-N"
        and life.get("identity_confirmed") is True
        and not (life.get("hard_errors") or [])
    )
    if not runtime_ok: errors.append("EXACT_RUNTIME")

    sp1=docs.get("sp1") or {}
    cand=sp1.get("candidate") or {}
    sp1_ok=bool(
        sp1.get("schema")=="qyz.performance.server-sp1-heavy-vessel.v1"
        and sp1.get("pass") is True
        and sp1.get("composition_sha256")==EXPECTED
        and cand.get("submarine")=="DTV-N"
        and cand.get("identity_confirmed") is True
        and not (cand.get("hard_errors") or [])
        and int((cand.get("responsiveness") or {}).get("over_250ms") or 0)<=1
    )
    if not sp1_ok: errors.append("SP1")

    g6=docs.get("g6") or {}
    gc=g6.get("checks") or {}
    g6_ok=bool(
        g6.get("schema")=="qyz.b1-final-r14-g6-summary.v1"
        and g6.get("pass") is True
        and g6.get("composition_sha256")==EXPECTED
        and g6.get("profile_sha256")==EXPECTED
        and g6.get("logical_package_count")==47
        and all(gc.get(k) is True for k in ("composition_sha_match","g6_transition","runtime_identity","acceptance"))
    )
    if not g6_ok: errors.append("G5_G6")

    sem=docs.get("semantic") or {}
    sc=sem.get("checks") or {}
    semantic_keys=(
        "windows_byte_identity","avp_killxenoqueen","barotraumatic_natural",
        "safs_hide_fix","advancedarmor_repair_bridge","dtvn_exact_sp1",
        "dtvn_runtime_cn_zero_residual",
    )
    sem_ok=bool(
        sem.get("schema")=="qyz.b1-final-r14-semantic-g8.v1"
        and sem.get("pass") is True
        and sem.get("composition_sha256")==EXPECTED
        and sem.get("package_count")==47
        and all(sc.get(k) is True for k in semantic_keys)
    )
    if not sem_ok: errors.append("APPLICABLE_G4_SEMANTICS")

    checks={
      "G0_exact_package_identity":runtime_ok,
      "G1_exact_load":runtime_ok,
      "G2_real_round":runtime_ok,
      "G3_exact_content":runtime_ok,
      "G4_applicable_behavior":sem_ok,
      "G5_campaign_save_reload":g6_ok,
      "G6_station_transition":g6_ok,
      "G7_two_cycle_lifecycle":runtime_ok,
      "SP1_heavy_vessel_responsiveness":sp1_ok,
      "exact_windows_byte_identity":bool(sc.get("windows_byte_identity")),
    }
    out={
      "schema":"qyz.b1-final-r14-g8.v1",
      "candidate":"B1_FINAL",
      "game_version":"1.15.34.1",
      "composition":"projects/product_candidate/B1_FINAL_V1.xml",
      "composition_sha256":ph,
      "enabled_packages_excluding_vanilla":47,
      "workshop_packages":30,
      "local_support_packages":17,
      "checks":checks,
      "evidence":{k:str(p.relative_to(ROOT)).replace("\\","/") for k,p in PATHS.items()},
      "errors":errors,
      "pass":not errors and all(checks.values()),
      "evidence_boundary":"Machine G8 for revision 14: exact Windows runtime/content/G7, exact final semantic G4 delta and byte identity, canonical campaign G5/G6, and SP1. Owner graphical/client-only acceptance remains a separate gate.",
    }
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(out,ensure_ascii=False,indent=2))
    return 0 if out["pass"] else 2

if __name__=="__main__":
    raise SystemExit(main())
