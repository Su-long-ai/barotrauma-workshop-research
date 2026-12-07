from __future__ import annotations

import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "projects" / "hostile_ecology_2026-12-08"
ROUTE = PROJECT / "HOSTILE_ROUTE_MATRIX_V1.csv"
COMPAT = PROJECT / "COMPATIBILITY_MATRIX_V1.csv"

ALLOWED = {"MAIN", "OPTIONAL", "HOLD"}
BASELINES = {"2518816103", "3822006749"}


def read_csv(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fail(msg: str) -> None:
    raise AssertionError(msg)


def main() -> int:
    if not ROUTE.exists() or not COMPAT.exists():
        fail("hostile ecology matrix files are missing")

    route = read_csv(ROUTE)
    compat = read_csv(COMPAT)

    if not route:
        fail("route matrix is empty")

    ids = []
    for i, row in enumerate(route, start=2):
        wid = (row.get("WorkshopId") or "").strip()
        disp = (row.get("Disposition") or "").strip()
        activation = (row.get("Activation") or "").strip()
        gate = (row.get("NextGate") or "").strip()

        if not wid.isdigit():
            fail(f"route line {i}: invalid WorkshopId {wid!r}")
        if disp not in ALLOWED:
            fail(f"route line {i}: invalid disposition {disp!r}")
        if not activation:
            fail(f"route line {i}: empty activation")
        if not gate:
            fail(f"route line {i}: empty NextGate")
        ids.append(wid)

    if len(ids) != len(set(ids)):
        fail("duplicate WorkshopId in route matrix")

    missing_baselines = BASELINES - set(ids)
    if missing_baselines:
        fail(f"missing baseline IDs: {sorted(missing_baselines)}")

    by_id = {row["WorkshopId"].strip(): row for row in route}
    for wid in BASELINES:
        if by_id[wid]["Disposition"].strip() != "MAIN":
            fail(f"baseline {wid} must be MAIN")

    known = set(ids)
    seen_pairs = set()
    for i, row in enumerate(compat, start=2):
        a = (row.get("AId") or "").strip()
        b = (row.get("BId") or "").strip()
        status = (row.get("Status") or "").strip()
        risk = (row.get("Risk") or "").strip()
        test = (row.get("RequiredTest") or "").strip()

        if a not in known or b not in known:
            fail(f"compat line {i}: unknown candidate reference {a}/{b}")
        if a == b:
            fail(f"compat line {i}: self-pair {a}")
        key = tuple(sorted((a, b)))
        if key in seen_pairs:
            fail(f"compat line {i}: duplicate pair {a}/{b}")
        seen_pairs.add(key)
        if not status or not risk or not test:
            fail(f"compat line {i}: status/risk/test must be populated")

    print(
        f"PASS hostile ecology V1: {len(route)} candidates, "
        f"{len(compat)} compatibility pairs, baselines={sorted(BASELINES)}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
