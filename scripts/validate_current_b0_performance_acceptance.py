#!/usr/bin/env python3
import csv,json,sys
from pathlib import Path

REG=Path("docs/governance/GLOBAL_MOD_REGISTRY.csv")
WIT=Path("docs/governance/freeze_witness/F0_HISTORICAL_UNATTRIBUTED.json")
SEM=Path("projects/performance_stability_current_2026-12-09/enhanced_semantics_current_b0/RESULT.json")
LIFE=Path("projects/performance_stability_current_2026-12-09/windows_b0_lifecycle/RESULT.json")
SOAK=Path("projects/performance_stability_current_2026-12-09/resource_soak/ACTIONS_RECEIPT.json")
WORKER=Path("projects/performance_stability_current_2026-12-09/enhanced_loading_worker_audit/ACTIONS_RECEIPT.json")
PROTO=Path("projects/performance_stability_current_2026-12-09/current_b0_protocol/AGGREGATE_RECEIPT.json")
G8=Path("projects/performance_stability_current_2026-12-09/current_b0_g8/RECEIPT.json")
G6=Path("projects/performance_stability_current_2026-12-09/g6_current_b0/ACTIONS_RECEIPT.json")
CLIENT=Path("projects/performance_stability_current_2026-12-09/enhanced_loading_client/ACTIONS_RECEIPT.json")
TARGET="workshop:3623124595"
PROFILE_SHA="3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad"
PASS={"PASS_EXACT","PASS_PROFILE"}
REQUIRED=["G1_Load","G2_Round","G5_Campaign","G6_StationTransition","G7_Lifecycle","G8_FinalComposition"]

def main():
    with REG.open(encoding="utf-8",newline="") as f:
        rows=list(csv.DictReader(f))
    hit=[r for r in rows if r.get("RegistryId")==TARGET]
    if len(hit)!=1:
        print(f"ERROR: expected one {TARGET} row, found {len(hit)}")
        return 1
    r=hit[0]
    bad={g:r.get(g,"") for g in REQUIRED if r.get(g,"") not in PASS}
    if r.get("ReleaseRole") != "B0_ACTIVE":
        print(f"ERROR: Enhanced Loading is not a current B0 member: ReleaseRole={r.get('ReleaseRole')}")
        return 1

    evidence_paths=(r.get("Evidence") or "").split(";")
    for p in (SEM,LIFE,SOAK,WORKER,PROTO,G6,CLIENT,G8):
        if not p.exists():
            print(f"ERROR: required current-B0 performance evidence missing: {p}")
            return 1
        if str(p) not in evidence_paths:
            print(f"ERROR: Enhanced Loading registry row does not cite required evidence: {p}")
            return 1

    sem=json.loads(SEM.read_text(encoding="utf-8"))
    if not (sem.get("baseline_profile_sha256")==PROFILE_SHA and sem.get("all_runs_valid") is True
            and sem.get("semantic_equal") is True and sem.get("historical_freeze_attribution")=="UNATTRIBUTED"):
        print("ERROR: fixed-seed Enhanced semantic receipt no longer satisfies current-B0 contract")
        return 1

    life=json.loads(LIFE.read_text(encoding="utf-8"))
    lr=life.get("lifecycle") or {}
    trend=life.get("resource_trend") or {}
    pre=life.get("accepted_preplay") or {}
    if not (life.get("profile_sha256")==PROFILE_SHA and lr.get("pass") is True
            and int(lr.get("observed_round_started_lines",0))>=8
            and not lr.get("hard_errors") and not pre.get("material_errors")
            and trend.get("signal")=="NO_MONOTONIC_RESIDUE_SIGNAL"
            and life.get("historic_freeze_attribution")=="UNATTRIBUTED"):
        print("ERROR: exact Windows current-B0 lifecycle/resource receipt no longer satisfies contract")
        return 1

    soak=json.loads(SOAK.read_text(encoding="utf-8"))
    long=[x for x in soak.get("cases",[]) if x.get("name")=="300s-long-residency-one-client-keepalive"]
    if not (soak.get("base_profile_sha256")==PROFILE_SHA and soak.get("verdict")=="PASS_EXACT_LONG_RESIDENCY"
            and soak.get("historical_freeze_attribution")=="UNATTRIBUTED" and len(long)==1
            and long[0].get("valid") is True and int(long[0].get("sample_count",0))>=300
            and (long[0].get("fake_keepalive") or {}).get("lobby_ready") is True
            and (long[0].get("fake_keepalive") or {}).get("ingame_ready") is True
            and not long[0].get("hard_errors") and not long[0].get("probe_error")):
        print("ERROR: exact current-B0 300s residency receipt no longer satisfies contract")
        return 1

    protocol=json.loads(PROTO.read_text(encoding="utf-8"))
    if not (protocol.get("profile_sha256")==PROFILE_SHA and protocol.get("all_pass") is True
            and set(protocol.get("required_scenarios",[]))=={"clients8","clients32","bastion-hostile32"}
            and protocol.get("historical_freeze_attribution")=="UNATTRIBUTED"):
        print("ERROR: exact current-B0 8/32/strict-Bastion-hostile protocol stress no longer satisfies contract")
        return 1

    worker=json.loads(WORKER.read_text(encoding="utf-8"))
    payload=worker.get("payload") or {}
    if not (worker.get("registry_id")==TARGET and payload.get("source_visible") is True
            and payload.get("binary_payloads")==[] and worker.get("historical_freeze_attribution")=="UNATTRIBUTED"):
        print("ERROR: Enhanced Loading worker/source audit no longer satisfies contract")
        return 1

    g6=json.loads(G6.read_text(encoding="utf-8"))
    if not (g6.get("schema")=="qyz.performance.current-b0-g6-import.v1"
            and g6.get("registry_id")==TARGET and g6.get("profile_sha256")==PROFILE_SHA
            and g6.get("g6_verdict")=="PASS_PROFILE" and g6.get("pass") is True
            and g6.get("historical_freeze_attribution")=="UNATTRIBUTED"
            and all((g6.get("variants") or {}).get(k,{}).get("pass") is True for k in ("B0_BASTION","B0_D15"))):
        print("ERROR: exact current-B0 imported G6 receipt no longer satisfies contract")
        return 1

    client=json.loads(CLIENT.read_text(encoding="utf-8"))
    if not (client.get("schema")=="qyz.performance.enhanced-loading-client-gate.v1"
            and client.get("registry_id")==TARGET and client.get("game_version")=="1.15.34.1"
            and client.get("mod_version")=="2.2" and client.get("verdict")=="PASS_PROFILE"
            and client.get("pass") is True and client.get("historical_freeze_attribution")=="UNATTRIBUTED"
            and (client.get("package_identity") or {}).get("filelist_sha256")=="583eb7410ca7637f5cd353dc4f9c0d48238fcab10053690f7b4ab755bc9424fa"):
        print("ERROR: Enhanced Loading exact-package Windows ClientGate receipt no longer satisfies contract")
        return 1

    g8=json.loads(G8.read_text(encoding="utf-8"))
    if not (g8.get("schema")=="qyz.performance.current-b0-g8-final.v1"
            and g8.get("profile_sha256")==PROFILE_SHA and g8.get("pass") is True
            and g8.get("recommended_registry_status")=="PASS_PROFILE"
            and g8.get("historical_freeze_attribution")=="UNATTRIBUTED"):
        print("ERROR: fresh exact current-B0 G8 receipt no longer satisfies contract")
        return 1

    if bad:
        print("PENDING: current-B0 performance acceptance not closed")
        for g,v in bad.items(): print(f"  {g}={v}")
        return 2

    if not WIT.exists():
        print("ERROR: historical freeze witness missing")
        return 1
    w=json.loads(WIT.read_text(encoding="utf-8"))
    if w.get("incident_id")!="historical-complete-freeze-2026-12-07" or w.get("attribution_status")!="UNATTRIBUTED":
        print("ERROR: historical freeze witness causality guard changed")
        return 1

    print("PASS: current-B0 Enhanced Loading has G1/G2/G5/G6/G7, fresh exact G8, and exact-package Windows ClientGate acceptance evidence")
    print("PASS: fixed-seed semantics, Windows 8-cycle lifecycle, 300s residency, exact 8/32/strict-Bastion-hostile stress, and source-visible worker audit are pinned")
    print("PASS: historical complete freeze remains UNATTRIBUTED")
    return 0

if __name__=="__main__":
    sys.exit(main())
