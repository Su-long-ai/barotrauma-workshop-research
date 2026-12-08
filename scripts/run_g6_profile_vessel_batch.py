#!/usr/bin/env python3
"""Run a canonical G6 vessel batch against one already-materialized exact profile.

Each vessel is isolated by save name and evidence directory. A failed vessel never
prevents later vessels from running. The batch result is fail-closed, but this driver
returns zero so CI can always package partial evidence before a final assertion step.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import subprocess
import sys
import time


ROOT = pathlib.Path(__file__).resolve().parents[1]


def run(cmd: list[str], timeout: int = 900) -> dict:
    started = time.time()
    p = subprocess.run(
        cmd,
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=timeout,
    )
    return {
        "command": cmd,
        "returncode": p.returncode,
        "stdout_tail": p.stdout[-12000:],
        "stderr_tail": p.stderr[-12000:],
        "duration_seconds": round(time.time() - started, 3),
    }


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True, type=pathlib.Path)
    ap.add_argument("--fake-client", required=True, type=pathlib.Path)
    ap.add_argument("--identity", required=True, type=pathlib.Path)
    ap.add_argument("--batch", required=True, type=pathlib.Path)
    ap.add_argument("--out", required=True, type=pathlib.Path)
    ap.add_argument("--game-version", default="1.15.34.1")
    ap.add_argument("--campaign-seed", default="QYZG6V1-01")
    ap.add_argument("--source-commit", default="")
    args = ap.parse_args()

    manifest = json.loads(args.batch.read_text(encoding="utf-8"))
    if manifest.get("schema") != "qyz.g6.vessel-batch.v1":
        raise SystemExit("batch schema mismatch")
    vessels = manifest.get("vessels") or []
    if not vessels:
        raise SystemExit("batch has no vessels")

    args.out.mkdir(parents=True, exist_ok=True)
    records = []
    seen_keys = set()
    seen_wids = set()

    for ordinal, vessel in enumerate(vessels, start=1):
        key = str(vessel.get("key") or "").strip()
        sub = str(vessel.get("submarine") or "").strip()
        wid = str(vessel.get("vessel_workshop_id") or "").strip()
        if not key or not sub or not wid:
            records.append({
                "ordinal": ordinal, "key": key, "submarine": sub,
                "vessel_workshop_id": wid, "pass": False,
                "error": "manifest vessel missing key/submarine/vessel_workshop_id",
            })
            continue
        if key in seen_keys or wid in seen_wids:
            records.append({
                "ordinal": ordinal, "key": key, "submarine": sub,
                "vessel_workshop_id": wid, "pass": False,
                "error": "duplicate key or vessel_workshop_id in manifest",
            })
            continue
        seen_keys.add(key)
        seen_wids.add(wid)

        out = args.out / key
        out.mkdir(parents=True, exist_ok=True)
        save_name = f"qyz-g6-{manifest.get('batch_key','batch')}-{ordinal:02d}-{key}".lower()
        rec = {
            "ordinal": ordinal,
            "key": key,
            "submarine": sub,
            "vessel_workshop_id": wid,
            "out": str(out),
            "save_name": save_name,
            "steps": {},
        }

        probe = run([
            sys.executable, str(ROOT / "scripts/probe_station_transition_g6.py"),
            "--server", str(args.server),
            "--fake-client", str(args.fake_client),
            "--out", str(out),
            "--save-name", save_name,
            "--sub", sub,
            "--campaign-seed", args.campaign_seed,
        ])
        rec["steps"]["probe"] = probe
        result = out / "RESULT.json"
        if probe["returncode"] != 0 or not result.exists():
            rec.update({"pass": False, "error": "probe failed or RESULT.json missing"})
            records.append(rec)
            continue

        strict = run([
            sys.executable, str(ROOT / "scripts/validate_g6_result.py"), str(result)
        ], timeout=60)
        rec["steps"]["strict_validate"] = strict
        if strict["returncode"] != 0:
            rec.update({"pass": False, "error": "strict G6 result validation failed"})
            records.append(rec)
            continue

        runtime = out / "RUNTIME_IDENTITY.json"
        runtime_step = run([
            sys.executable, str(ROOT / "scripts/validate_g6_runtime_logs.py"),
            "--phase1-log", str(out / "phase1.server.txt"),
            "--phase2-log", str(out / "phase2.server.txt"),
            "--expected-version", args.game_version,
            "--expected-submarine", sub,
            "--result", str(result),
            "--out", str(runtime),
        ], timeout=60)
        rec["steps"]["runtime_identity"] = runtime_step
        if runtime_step["returncode"] != 0:
            rec.update({"pass": False, "error": "runtime version/vessel identity failed"})
            records.append(rec)
            continue

        acceptance = out / "ACCEPTANCE_RECEIPT.json"
        pack_cmd = [
            sys.executable, str(ROOT / "scripts/pack_g6_receipt.py"),
            "--result", str(result),
            "--identity", str(args.identity),
            "--runtime-log-identity", str(runtime),
            "--game-version", args.game_version,
            "--out", str(acceptance),
            "--variant", key,
            "--submarine", sub,
            "--vessel-workshop-id", wid,
            "--source-commit", args.source_commit,
            "--evidence-status", "PASS_PROFILE",
        ]
        source_proof = str(vessel.get("vessel_source_proof") or "").strip()
        if source_proof:
            source_proof_path = pathlib.Path(source_proof)
            if not source_proof_path.is_absolute():
                source_proof_path = ROOT / source_proof_path
            pack_cmd += ["--vessel-source-proof", str(source_proof_path)]
            rec["vessel_source_proof"] = str(source_proof_path)
        pack = run(pack_cmd, timeout=60)
        rec["steps"]["pack_receipt"] = pack
        if pack["returncode"] != 0 or not acceptance.exists():
            rec.update({"pass": False, "error": "acceptance receipt packing failed"})
            records.append(rec)
            continue

        packed = json.loads(acceptance.read_text(encoding="utf-8"))
        rec.update({
            "pass": packed.get("pass") is True,
            "acceptance_receipt": str(acceptance),
            "acceptance_receipt_sha256": sha256(acceptance),
            "recommended_registry_status": packed.get("recommended_registry_status"),
        })
        if not rec["pass"]:
            rec["error"] = "packed acceptance receipt is not passing"
        records.append(rec)

    result = {
        "schema": "qyz.g6.vessel-batch-result.v1",
        "batch_manifest": str(args.batch),
        "batch_manifest_sha256": sha256(args.batch),
        "profile_identity": str(args.identity),
        "profile_identity_sha256": sha256(args.identity),
        "campaign_seed": args.campaign_seed,
        "game_version": args.game_version,
        "source_commit": args.source_commit,
        "total": len(records),
        "passed": sum(bool(x.get("pass")) for x in records),
        "failed": sum(not bool(x.get("pass")) for x in records),
        "records": records,
    }
    result["pass"] = result["total"] > 0 and result["failed"] == 0
    (args.out / "BATCH_RESULT.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "schema": result["schema"],
        "total": result["total"],
        "passed": result["passed"],
        "failed": result["failed"],
        "pass": result["pass"],
        "records": [
            {
                "key": x.get("key"),
                "submarine": x.get("submarine"),
                "vessel_workshop_id": x.get("vessel_workshop_id"),
                "pass": x.get("pass"),
                "error": x.get("error"),
                "acceptance_receipt_sha256": x.get("acceptance_receipt_sha256"),
            }
            for x in records
        ],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
