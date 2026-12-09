#!/usr/bin/env python3
import csv
from pathlib import Path
import sys

PATH = Path("docs/governance/GLOBAL_MOD_REGISTRY.csv")
PERF_PATH = Path("docs/governance/SERVER_PERFORMANCE_REQUIREMENTS.csv")
REQUIRED = [
    "RegistryId","WorkshopId","Title","Kind","PrimaryRoute","ChineseState","DependencyState","VersionState","LocalizationCompatibilityGate","LocalizationEvidence","ReleaseRole","ResearchState","PromotionState",
    "RequiredServerGates","G0_Package","G1_Load","G2_Round","G3_Content","G4_Behavior","G5_Campaign",
    "G6_StationTransition","G7_Lifecycle","G8_FinalComposition","ClientRequired","ClientGate",
    "DriftState","EvidenceImportState","Evidence","Blocker","Source",
]
GATE_COL = {
    "G0":"G0_Package","G1":"G1_Load","G2":"G2_Round","G3":"G3_Content","G4":"G4_Behavior",
    "G5":"G5_Campaign","G6":"G6_StationTransition","G7":"G7_Lifecycle","G8":"G8_FinalComposition",
}
PASS = {"PASS_EXACT","PASS_PROFILE","NOT_REQUIRED"}
ALLOWED_GATE = PASS | {"PENDING","STALE","BLOCKED","NOT_PROVEN","UNKNOWN"}
ALLOWED_RELEASE = {"B0_ACTIVE","B0_SUB_ONLY","NOT_RELEASED"}
ALLOWED_PROMOTION = {"BASELINE","RESEARCH","BLOCKED","HOLD","SERVER_READY","CLIENT_READY","PROMOTE"}
ALLOWED_CLIENT_REQ = {"YES","NO","CONDITIONAL"}
ALLOWED_CLIENT = {"PASS_EXACT","PASS_PROFILE","NOT_REQUIRED","PENDING","STALE","BLOCKED","NOT_PROVEN","UNKNOWN"}
ALLOWED_IMPORT = {"CURRENT","IMPORT_PENDING","IMPORTED_PARTIAL","IMPORTED"}
ALLOWED_SP1_REQ = {"YES","NO"}
ALLOWED_SP1 = {"PASS_EXACT","PASS_PROFILE","NOT_REQUIRED","PENDING","STALE","BLOCKED","NOT_PROVEN","UNKNOWN"}
SP1_PASS = {"PASS_EXACT","PASS_PROFILE"}

def fail(msg):
    print(f"ERROR: {msg}")
    return 1

def main():
    if not PATH.exists():
        return fail(f"missing {PATH}")
    with PATH.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            return fail("registry has no header")
        missing = [c for c in REQUIRED if c not in reader.fieldnames]
        if missing:
            return fail("missing required columns: " + ", ".join(missing))
        rows = list(reader)

    errors = []
    seen_registry = set()
    seen_workshop = {}
    for n, r in enumerate(rows, start=2):
        rid = r["RegistryId"].strip()
        wid = r["WorkshopId"].strip()
        if not rid:
            errors.append(f"line {n}: empty RegistryId")
        elif rid in seen_registry:
            errors.append(f"line {n}: duplicate RegistryId {rid}")
        seen_registry.add(rid)

        if wid:
            if not wid.isdigit():
                errors.append(f"line {n}: WorkshopId must be digits: {wid}")
            if wid in seen_workshop and seen_workshop[wid] != rid:
                errors.append(f"line {n}: duplicate WorkshopId {wid}")
            seen_workshop[wid] = rid

        if r["ReleaseRole"] not in ALLOWED_RELEASE:
            errors.append(f"line {n}: invalid ReleaseRole {r['ReleaseRole']}")
        if r["PromotionState"] not in ALLOWED_PROMOTION:
            errors.append(f"line {n}: invalid PromotionState {r['PromotionState']}")
        if r["ClientRequired"] not in ALLOWED_CLIENT_REQ:
            errors.append(f"line {n}: invalid ClientRequired {r['ClientRequired']}")
        if r["ClientGate"] not in ALLOWED_CLIENT:
            errors.append(f"line {n}: invalid ClientGate {r['ClientGate']}")
        if r["EvidenceImportState"] not in ALLOWED_IMPORT:
            errors.append(f"line {n}: invalid EvidenceImportState {r['EvidenceImportState']}")
        for col in ("ChineseState","DependencyState","VersionState","LocalizationCompatibilityGate"):
            if not r[col].strip():
                errors.append(f"line {n}: empty {col}")

        for g, col in GATE_COL.items():
            if r[col] not in ALLOWED_GATE:
                errors.append(f"line {n}: invalid {col}={r[col]}")

        required = [x for x in r["RequiredServerGates"].split("|") if x]
        bad_names = [g for g in required if g not in GATE_COL]
        if bad_names:
            errors.append(f"line {n}: unknown required gates {bad_names}")

        if r["PromotionState"] == "PROMOTE":
            for g in required:
                val = r[GATE_COL[g]]
                if val not in PASS:
                    errors.append(f"line {n}: PROMOTE requires {g}, found {val}")
            if r["ClientRequired"] == "YES" and r["ClientGate"] not in PASS:
                errors.append(f"line {n}: PROMOTE requires ClientGate, found {r['ClientGate']}")

        if r["ReleaseRole"] == "B0_SUB_ONLY" and r["RequiredServerGates"] != "G0":
            errors.append(f"line {n}: B0_SUB_ONLY must require G0 only")

    perf_rows = []
    if PERF_PATH.exists():
        with PERF_PATH.open(encoding="utf-8-sig", newline="") as f:
            pr = csv.DictReader(f)
            need = {"RegistryId","SP1Required","SP1Gate","Evidence"}
            if pr.fieldnames is None or not need.issubset(set(pr.fieldnames)):
                errors.append("SERVER_PERFORMANCE_REQUIREMENTS.csv missing required columns")
            else:
                perf_rows = list(pr)

    rows_by_id = {r["RegistryId"].strip(): r for r in rows}
    seen_perf = set()
    for n, pr in enumerate(perf_rows, start=2):
        rid = pr["RegistryId"].strip()
        if not rid or rid in seen_perf:
            errors.append(f"SP1 line {n}: empty/duplicate RegistryId {rid}")
            continue
        seen_perf.add(rid)
        if rid not in rows_by_id:
            errors.append(f"SP1 line {n}: unknown RegistryId {rid}")
            continue
        req = pr["SP1Required"].strip()
        gate = pr["SP1Gate"].strip()
        if req not in ALLOWED_SP1_REQ:
            errors.append(f"SP1 line {n}: invalid SP1Required={req}")
        if gate not in ALLOWED_SP1:
            errors.append(f"SP1 line {n}: invalid SP1Gate={gate}")
        if req == "YES" and gate == "NOT_REQUIRED":
            errors.append(f"SP1 line {n}: required row cannot be NOT_REQUIRED")
        if req == "NO" and gate != "NOT_REQUIRED":
            errors.append(f"SP1 line {n}: non-required row must be NOT_REQUIRED")
        state = rows_by_id[rid]["PromotionState"]
        if req == "YES" and state in {"SERVER_READY","CLIENT_READY","PROMOTE"} and gate not in SP1_PASS:
            errors.append(f"SP1 line {n}: {state} requires SP1 PASS, found {gate}")

    if errors:
        for e in errors:
            print("ERROR:", e)
        return 1

    b0_active=sum(r["ReleaseRole"]=="B0_ACTIVE" for r in rows)
    b0_sub=sum(r["ReleaseRole"]=="B0_SUB_ONLY" for r in rows)
    sp1_required=sum((r.get("SP1Required") or "").strip()=="YES" for r in perf_rows)
    print(f"PASS: {len(rows)} registry rows; B0_ACTIVE={b0_active}; B0_SUB_ONLY={b0_sub}; unique Workshop IDs={len(seen_workshop)}; SP1_REQUIRED={sp1_required}")
    if b0_active != 21 or b0_sub != 2:
        print("ERROR: B0 registry counts must stay 21 active + 2 subscription-only")
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
