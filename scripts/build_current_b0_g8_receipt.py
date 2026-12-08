#!/usr/bin/env python3
"""Build a current-B0 G8 closure receipt from exact-profile evidence.

This does not invent runtime evidence. It only closes G8 when the registry and
the pinned exact-B0 receipts already prove the required current composition.
"""
from __future__ import annotations
import csv, hashlib, json, sys
from pathlib import Path

REG=Path("docs/governance/GLOBAL_MOD_REGISTRY.csv")
TARGET="workshop:3623124595"
PROFILE_SHA="3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad"
PASS={"PASS_EXACT","PASS_PROFILE"}

EVIDENCE={
    "profile_identity": Path("projects/performance_stability_current_2026-12-09/current_b0_profile/IDENTITY.json"),
    "semantics": Path("projects/performance_stability_current_2026-12-09/enhanced_semantics_current_b0/RESULT.json"),
    "lifecycle": Path("projects/performance_stability_current_2026-12-09/windows_b0_lifecycle/RESULT.json"),
    "residency": Path("projects/performance_stability_current_2026-12-09/resource_soak/ACTIONS_RECEIPT.json"),
    "worker_audit": Path("projects/performance_stability_current_2026-12-09/enhanced_loading_worker_audit/ACTIONS_RECEIPT.json"),
    "protocol_stress": Path("projects/performance_stability_current_2026-12-09/current_b0_protocol/AGGREGATE_RECEIPT.json"),
    "g6": Path("projects/performance_stability_current_2026-12-09/g6_current_b0/ACTIONS_RECEIPT.json"),
}

def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))

def main() -> int:
    out_path=Path(sys.argv[1]) if len(sys.argv)>1 else Path("projects/performance_stability_current_2026-12-09/current_b0_g8/RECEIPT.json")
    errors=[]
    with REG.open(encoding="utf-8",newline="") as f:
        rows=list(csv.DictReader(f))
    rows=[r for r in rows if r.get("RegistryId")==TARGET]
    if len(rows)!=1:
        errors.append(f"expected one {TARGET} row, found {len(rows)}")
        row={}
    else:
        row=rows[0]

    required=["G1_Load","G2_Round","G5_Campaign","G6_StationTransition","G7_Lifecycle"]
    gate_state={g:row.get(g,"") for g in required}
    for g,v in gate_state.items():
        if v not in PASS:
            errors.append(f"{g}={v}")
    if row.get("ReleaseRole")!="B0_ACTIVE":
        errors.append(f"ReleaseRole={row.get('ReleaseRole')}")

    docs={}
    for key,p in EVIDENCE.items():
        if not p.exists():
            errors.append(f"missing evidence {p}")
            continue
        docs[key]=load(p)

    ident=docs.get("profile_identity",{})
    if not (ident.get("schema")=="qyz.performance.current-b0-profile-identity.v1"
            and ident.get("source_commit")=="60890d66644d370dc6e7962201cbc01f460b893e"
            and ident.get("profile_sha256")==PROFILE_SHA and ident.get("exact") is True
            and int(ident.get("production_package_count",0))==21
            and ident.get("historical_freeze_attribution")=="UNATTRIBUTED"):
        errors.append("frozen B0 profile identity invalid")

    sem=docs.get("semantics",{})
    if not (sem.get("baseline_profile_sha256")==PROFILE_SHA and sem.get("all_runs_valid") is True and sem.get("semantic_equal") is True):
        errors.append("fixed-seed semantic receipt invalid")

    life=docs.get("lifecycle",{})
    if not (life.get("profile_sha256")==PROFILE_SHA and (life.get("lifecycle") or {}).get("pass") is True
            and (life.get("resource_trend") or {}).get("signal")=="NO_MONOTONIC_RESIDUE_SIGNAL"):
        errors.append("Windows lifecycle receipt invalid")

    soak=docs.get("residency",{})
    long=[x for x in soak.get("cases",[]) if x.get("name")=="300s-long-residency-one-client-keepalive"]
    if not (soak.get("base_profile_sha256")==PROFILE_SHA and soak.get("verdict")=="PASS_EXACT_LONG_RESIDENCY"
            and len(long)==1 and long[0].get("valid") is True and int(long[0].get("sample_count",0))>=300):
        errors.append("300s residency receipt invalid")

    worker=docs.get("worker_audit",{})
    if not ((worker.get("payload") or {}).get("source_visible") is True and (worker.get("payload") or {}).get("binary_payloads")==[]):
        errors.append("Enhanced Loading source/worker audit invalid")

    protocol=docs.get("protocol_stress",{})
    required_scenarios={"clients8","clients32","bastion-hostile32"}
    if not (protocol.get("profile_sha256")==PROFILE_SHA and protocol.get("all_pass") is True
            and set(protocol.get("required_scenarios",[]))==required_scenarios
            and protocol.get("historical_freeze_attribution")=="UNATTRIBUTED"):
        errors.append("exact-B0 protocol/composite stress receipt invalid")

    g6=docs.get("g6",{})
    if not (g6.get("schema")=="qyz.performance.current-b0-g6-import.v1"
            and g6.get("registry_id")==TARGET and g6.get("profile_sha256")==PROFILE_SHA
            and g6.get("g6_verdict")=="PASS_PROFILE" and g6.get("pass") is True
            and g6.get("historical_freeze_attribution")=="UNATTRIBUTED"
            and all((g6.get("variants") or {}).get(k,{}).get("pass") is True for k in ("B0_BASTION","B0_D15"))):
        errors.append("exact-B0 G6 import receipt invalid")

    evidence_hashes={key:sha256(path) for key,path in EVIDENCE.items() if path.exists()}
    receipt={
        "schema":"qyz.performance.current-b0-g8-final.v1",
        "game_version":"1.15.34.1",
        "release":"B0",
        "profile":"QYZ_ONE_CLICK_PREPLAY_EXPANDED_B0_V1.xml",
        "profile_sha256":PROFILE_SHA,
        "performance_public_active":["3623124595"],
        "performance_researched_not_in_release":["3621263586","3818688419","3848036735","3706355579"],
        "gate_state":gate_state,
        "evidence_sha256":evidence_hashes,
        "historical_freeze_attribution":"UNATTRIBUTED",
        "errors":errors,
        "pass":not errors,
        "recommended_registry_status":"PASS_PROFILE" if not errors else "PENDING",
        "interpretation":[
            "G8 closure is for the exact released B0 composition; research overlays are explicitly excluded.",
            "This receipt aggregates already-pinned exact-profile runtime evidence and does not transfer optional-mod evidence into B0.",
            "G6 must be candidate/profile-specific and backed by the exact-B0 imported Bastion+D15 receipt; the successful vanilla control alone cannot satisfy this receipt.",
            "Exact-B0 8/32 protocol load and strict Bastion+30-crawler+32-client stress are mandatory corroborating stability evidence for this final composition."
        ]
    }
    out_path.parent.mkdir(parents=True,exist_ok=True)
    out_path.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(receipt,ensure_ascii=False,indent=2))
    return 0 if receipt["pass"] else 2

if __name__=="__main__":
    raise SystemExit(main())
