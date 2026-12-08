#!/usr/bin/env python3
import csv
import re
import sys
from pathlib import Path

REGISTRY = Path("docs/governance/GLOBAL_MOD_REGISTRY.csv")
PASS = {"PASS_PROFILE", "PASS_EXACT"}
STALE_G6 = re.compile(
    r"(?:\bG6\b(?:\s+station\s+transition)?|\bstation\s+transition\b)"
    r"(?:\s+(?:gate|status))?\s*[:=;,-]?\s*"
    r"(?:is\s+)?(?:still\s+)?"
    r"(?:PENDING|remain(?:s)?\s+(?:PENDING|open)|not\s+established)\b",
    re.IGNORECASE,
)

def find_stale(path: Path = REGISTRY):
    stale = []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if row.get("G6_StationTransition", "").strip() not in PASS:
                continue
            blocker = row.get("Blocker", "") or ""
            if STALE_G6.search(blocker):
                stale.append((row.get("RegistryId",""), row.get("Title",""), blocker))
    return stale

def main():
    if not REGISTRY.exists():
        print(f"ERROR: missing {REGISTRY}")
        return 1
    stale = find_stale()
    if stale:
        print(f"ERROR: {len(stale)} G6 PASS row(s) still describe their own G6/station-transition gate as pending/open/not established:")
        for rid, title, blocker in stale:
            print(f"  {rid} | {title} | {blocker}")
        return 1
    print("PASS: no G6 PASS row carries a stale self-contradictory G6 blocker")
    return 0

if __name__ == "__main__":
    sys.exit(main())
