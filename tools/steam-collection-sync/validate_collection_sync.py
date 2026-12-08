#!/usr/bin/env python3
import argparse
import hashlib
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    report_path = Path(args.report)
    raw = manifest_path.read_bytes()
    normalized_text = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    ids = [line.strip() for line in normalized_text.splitlines()
           if line.strip() and not line.lstrip().startswith("#")]
    if any(not item.isdigit() or int(item) <= 0 for item in ids):
        raise SystemExit("FAIL: manifest contains a non-numeric or zero Workshop ID")
    if len(ids) != len(set(ids)):
        raise SystemExit("FAIL: manifest contains duplicate Workshop IDs")

    report = json.loads(report_path.read_text(encoding="utf-8"))
    expected_hash = hashlib.sha256(normalized_text.encode("utf-8")).hexdigest()
    checks = {
        "manifest hash matches": report.get("manifestSha256") == expected_hash,
        "manifest count matches": report.get("manifestCount") == len(ids),
        "all manifest items present": report.get("manifestPresentCount") == len(ids),
        "no missing items": report.get("missingCount") == 0 and report.get("missingIds") == [],
        "collection is private": report.get("visibility") == "Private",
        "logged-in account owns collection": report.get("ownerVerified") is True,
        "extra IDs are not disclosed": report.get("extraIdsOmitted") is True,
        "no removals performed": report.get("noRemovals") is True,
        "no privacy changes performed": report.get("noPrivacyChanges") is True,
        "actual count reconciles": report.get("actualCount") == report.get("manifestPresentCount", -1) + report.get("extraCount", -2),
        "sync state is true": report.get("isSynced") is True,
    }
    failed = [name for name, ok in checks.items() if not ok]
    for name, ok in checks.items():
        print(("PASS" if ok else "FAIL") + ": " + name)
    if failed:
        return 1
    print(f"PASS: {len(ids)} manifest IDs verified in private collection; "
          f"{report['actualCount']} total children, {report['extraCount']} preserved extras.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
