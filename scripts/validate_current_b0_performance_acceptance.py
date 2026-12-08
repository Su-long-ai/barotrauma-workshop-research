#!/usr/bin/env python3
import csv,json,sys
from pathlib import Path

REG=Path("docs/governance/GLOBAL_MOD_REGISTRY.csv")
WIT=Path("docs/governance/freeze_witness/F0_HISTORICAL_UNATTRIBUTED.json")
TARGET="workshop:3623124595"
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
    if r.get("DriftState") not in {"B0_ACTIVE","CURRENT",""}:
        print(f"ERROR: Enhanced Loading drift state is not current-B0 active: {r.get('DriftState')}")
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

    print("PASS: current-B0 Enhanced Loading has G1/G2/G5/G6/G7/G8 acceptance evidence")
    print("PASS: historical complete freeze remains UNATTRIBUTED")
    return 0

if __name__=="__main__":
    sys.exit(main())
