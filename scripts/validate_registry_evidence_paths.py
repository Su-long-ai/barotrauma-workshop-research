#!/usr/bin/env python3
import csv
import re
import sys
from pathlib import Path

REGISTRY = Path("docs/governance/GLOBAL_MOD_REGISTRY.csv")
FIELDS = ("LocalizationEvidence", "Evidence", "Source")
LOCAL_PREFIXES = ("docs/", "projects/", "release/", "scripts/", "data/", ".github/")
PIN_RE = re.compile(r"^(.*)@[0-9a-fA-F]{7,40}$")
BRANCH_AT_RE = re.compile(r"^.+@[A-Za-z0-9._-]+(?:/[A-Za-z0-9._-]+)+$")


def normalize_local_ref(token: str):
    token = token.strip().strip('"').strip("'")
    if not token.startswith(LOCAL_PREFIXES):
        return None
    token = token.split("#", 1)[0]
    # Historical refs are used in both "branch:path" and "path@branch" forms.
    # The latter must not be mistaken for a path that claims to exist on HEAD.
    if BRANCH_AT_RE.match(token):
        return None
    match = PIN_RE.match(token)
    if match:
        token = match.group(1)
    return token


def find_missing(registry: Path = REGISTRY):
    missing = []
    with registry.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            rid = row.get("RegistryId", "")
            title = row.get("Title", "")
            for field in FIELDS:
                for raw in (row.get(field, "") or "").split(";"):
                    ref = normalize_local_ref(raw)
                    if ref is None:
                        continue
                    if not Path(ref).exists():
                        missing.append((rid, title, field, ref))
    return missing


def main():
    if not REGISTRY.exists():
        print(f"ERROR: registry missing: {REGISTRY}")
        return 1
    missing = find_missing()
    if missing:
        print(f"ERROR: {len(missing)} unqualified registry evidence path reference(s) do not exist on this checkout:")
        for rid, title, field, ref in missing:
            print(f"  {rid} | {title} | {field} | {ref}")
        print("Branch-qualified historical references are intentionally ignored; only paths that claim to live on the current checkout are enforced.")
        return 1
    print("PASS: every unqualified repository-local Evidence/LocalizationEvidence/Source path in GLOBAL_MOD_REGISTRY exists")
    return 0


if __name__ == "__main__":
    sys.exit(main())
