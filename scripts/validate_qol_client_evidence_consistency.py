#!/usr/bin/env python3
import csv
from pathlib import Path
import sys

REGISTRY = Path("docs/governance/GLOBAL_MOD_REGISTRY.csv")
QOL_IMPORT = Path("docs/preplay/qol/QOL_GLOBAL_REGISTRY_IMPORT_2026-12-08.csv")
PASS = {"PASS_EXACT", "PASS_PROFILE"}


def load_by_workshop(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return {row["WorkshopId"].strip(): row for row in csv.DictReader(f) if row.get("WorkshopId", "").strip()}


def main():
    missing = [str(p) for p in (REGISTRY, QOL_IMPORT) if not p.exists()]
    if missing:
        print("ERROR: missing required file(s): " + ", ".join(missing))
        return 1

    registry = load_by_workshop(REGISTRY)
    with QOL_IMPORT.open(encoding="utf-8-sig", newline="") as f:
        evidence = list(csv.DictReader(f))

    errors = []
    checked = 0
    for row in evidence:
        wid = row["WorkshopId"].strip()
        evidence_gate = row["ClientGate"].strip()
        if evidence_gate not in PASS:
            continue
        checked += 1
        current = registry.get(wid)
        if current is None:
            errors.append(f"{wid}: evidence says {evidence_gate}, but WorkshopId is absent from the global registry")
            continue
        current_gate = current["ClientGate"].strip()
        if current_gate not in PASS:
            errors.append(
                f"{wid} {row['Title']}: preserved QOL client evidence says {evidence_gate}, "
                f"but GLOBAL_MOD_REGISTRY has ClientGate={current_gate}"
            )

    if errors:
        for err in errors:
            print("ERROR:", err)
        return 1

    print(f"PASS: {checked} preserved QOL client PASS entries are not downgraded in GLOBAL_MOD_REGISTRY")
    return 0


if __name__ == "__main__":
    sys.exit(main())
