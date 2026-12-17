"""Verify current B1 public Workshop trees against the accepted byte lock.

This gate is read-only: it downloads/inspects Workshop content and never starts
Barotrauma, changes subscriptions, or mutates the Steam collection.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
PLAN_PATH = HERE / "release/b1-final/PUBLIC_RELEASE_PLAN.json"
H = re.compile(r"[0-9a-f]{64}\Z")
ID = re.compile(r"[1-9][0-9]{5,12}\Z")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def treehash(root):
    root = Path(root)
    h = hashlib.sha256()
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        h.update(path.relative_to(root).as_posix().encode("utf-8"))
        h.update(b"\0")
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                h.update(chunk)
    return h.hexdigest()


def validate_lock(lock, plan=None):
    rows = lock.get("workshop") or []
    count = lock.get("workshop_count")
    if type(count) is not int or count < 1 or len(rows) != count:
        raise ValueError("B1 lock must declare exactly its nonempty Workshop root count")
    if type(lock.get("product_revision")) is not int or lock["product_revision"] < 1:
        raise ValueError("invalid B1 lock product revision")
    ids = [str(row.get("id", "")) for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate Workshop id in B1 lock")
    for row in rows:
        if not ID.fullmatch(str(row.get("id", ""))):
            raise ValueError("invalid Workshop id in B1 lock")
        if not H.fullmatch(str(row.get("tree_sha256", ""))):
            raise ValueError("invalid tree SHA-256 in B1 lock")
    if not H.fullmatch(str(lock.get("composition_sha256", ""))):
        raise ValueError("invalid composition SHA-256 in B1 lock")
    if plan is not None:
        candidate = plan.get("candidate") or {}
        active_order = plan.get("active_order") or {}
        plan_ids = [str(x) for x in active_order.get("workshop_ids", [])]
        if candidate.get("composition_sha256") != lock.get("composition_sha256"):
            raise ValueError("B1 lock composition differs from release plan")
        if candidate.get("product_revision") != lock["product_revision"]:
            raise ValueError("B1 lock revision differs from release plan")
        if candidate.get("active_workshop_count") != count or len(plan_ids) != count:
            raise ValueError("B1 lock root count differs from release plan")
        if ids != plan_ids:
            raise ValueError("B1 lock Workshop ids/order differ from release plan")
    return rows


def approved_lock_path(plan, root=HERE):
    gate = (plan.get("release_gates") or {}).get("public_workshop_byte_lock") or {}
    value = gate.get("lock")
    if gate.get("required") is not True or gate.get("status") != "PASS_EXACT" or not isinstance(value, str) or not value.strip():
        raise ValueError("B1 release plan has no accepted exact Workshop byte lock for this composition")
    root = Path(root).resolve()
    lock = (root / value).resolve()
    if Path(value).is_absolute() or not lock.is_relative_to(root / "release" / "b1-final"):
        raise ValueError("B1 accepted Workshop lock path is outside the release area")
    return lock


def inspect(roots, row):
    wid = str(row["id"])
    seen = []
    for root in roots:
        package = Path(root) / wid
        if not (package / "filelist.xml").is_file():
            continue
        actual = treehash(package)
        seen.append({"path": str(package), "tree_sha256": actual})
        if actual == row["tree_sha256"]:
            return {
                "id": wid,
                "name": row.get("name"),
                "result": "MATCH",
                "expected_tree_sha256": row["tree_sha256"],
                "actual_tree_sha256": actual,
                "source": str(package),
            }
    if seen:
        return {
            "id": wid,
            "name": row.get("name"),
            "result": "DRIFT",
            "expected_tree_sha256": row["tree_sha256"],
            "observed": seen,
        }
    return {"id": wid, "name": row.get("name"), "result": "UNAVAILABLE"}


def run(lock, roots):
    rows = validate_lock(lock)
    checks = [inspect(roots, row) for row in rows]
    return {
        "schema": "qyz.b1-public-payload-drift.v1",
        "product_revision": lock["product_revision"],
        "game_version": lock["game_version"],
        "composition_sha256": lock["composition_sha256"],
        "workshop_count": len(rows),
        "checks": checks,
        "drift_ids": [x["id"] for x in checks if x["result"] == "DRIFT"],
        "unavailable_ids": [x["id"] for x in checks if x["result"] == "UNAVAILABLE"],
        "outcome": "MATCH" if all(x["result"] == "MATCH" for x in checks) else "NOT_MATCHED",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["plan", "check"])
    parser.add_argument("--lock", type=Path, help="Explicit candidate lock; otherwise use the lock accepted by the release plan")
    parser.add_argument("--release-plan", type=Path, default=PLAN_PATH)
    parser.add_argument("--content", type=Path, action="append", default=[])
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    plan = load(args.release_plan)
    lock = load(args.lock if args.lock is not None else approved_lock_path(plan))
    rows = validate_lock(lock, plan)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.mode == "plan":
        args.out.write_text("\n".join(str(row["id"]) for row in rows) + "\n", encoding="utf-8")
        return
    if not args.content:
        parser.error("check requires at least one --content root")
    result = run(lock, args.content)
    result["lock_use"] = "explicit_candidate" if args.lock is not None else "accepted_release_plan"
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for check in result["checks"]:
        print(check["id"], check["result"])
    raise SystemExit(0 if result["outcome"] == "MATCH" else 1)


if __name__ == "__main__":
    main()
