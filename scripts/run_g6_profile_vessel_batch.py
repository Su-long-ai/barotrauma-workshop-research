#!/usr/bin/env python3
"""Run a canonical G6 vessel batch against one already-materialized exact profile.

Each vessel is isolated by save name, evidence directory, and a fresh copy of the
already-materialized exact server root. A failed vessel never prevents later vessels
from running. The batch result is fail-closed, but this driver returns zero so CI can
always package partial evidence before a final assertion step.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time


ROOT = pathlib.Path(__file__).resolve().parents[1]


def _tail(value, limit: int = 12000) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="replace")
    return str(value)[-limit:]


def run(cmd: list[str], timeout: int = 900) -> dict:
    started = time.time()
    try:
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
            "timed_out": False,
            "stdout_tail": _tail(p.stdout),
            "stderr_tail": _tail(p.stderr),
            "duration_seconds": round(time.time() - started, 3),
        }
    except subprocess.TimeoutExpired as e:
        return {
            "command": cmd,
            "returncode": 124,
            "timed_out": True,
            "timeout_seconds": timeout,
            "stdout_tail": _tail(e.stdout),
            "stderr_tail": _tail(e.stderr),
            "duration_seconds": round(time.time() - started, 3),
        }


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clone_server_root(template: pathlib.Path, key: str) -> tuple[pathlib.Path, pathlib.Path]:
    """Clone the immutable materialized profile into one disposable vessel root."""
    parent = pathlib.Path(tempfile.mkdtemp(prefix=f"qyz-g6-{key.lower()}-"))
    root = parent / "server"
    shutil.copytree(template, root, symlinks=True)
    return parent, root


def write_snapshot(args, manifest: dict, records: list[dict], *, complete: bool) -> dict:
    expected_total = len(manifest.get("vessels") or [])
    result = {
        "schema": "qyz.g6.vessel-batch-result.v1",
        "batch_manifest": str(args.batch),
        "batch_manifest_sha256": sha256(args.batch),
        "profile_identity": str(args.identity),
        "profile_identity_sha256": sha256(args.identity),
        "campaign_seed": args.campaign_seed,
        "game_version": args.game_version,
        "source_commit": args.source_commit,
        "expected_total": expected_total,
        "total": len(records),
        "completed_records": len(records),
        "complete": bool(complete and len(records) == expected_total),
        "passed": sum(bool(x.get("pass")) for x in records),
        "failed": sum(not bool(x.get("pass")) for x in records),
        "records": records,
    }
    result["pass"] = (
        result["complete"]
        and result["expected_total"] > 0
        and result["failed"] == 0
    )
    target = args.out / "BATCH_RESULT.json"
    tmp = target.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(target)
    return result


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
            write_snapshot(args, manifest, records, complete=False)
            continue
        if key in seen_keys or wid in seen_wids:
            records.append({
                "ordinal": ordinal, "key": key, "submarine": sub,
                "vessel_workshop_id": wid, "pass": False,
                "error": "duplicate key or vessel_workshop_id in manifest",
            })
            write_snapshot(args, manifest, records, complete=False)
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

        server_parent = None
        try:
            server_parent, vessel_server = clone_server_root(args.server, key)
            rec["isolated_server_root"] = True
            rec["server_template"] = str(args.server)
            probe = run([
                sys.executable, str(ROOT / "scripts/probe_station_transition_g6.py"),
                "--server", str(vessel_server),
                "--fake-client", str(args.fake_client),
                "--out", str(out),
                "--save-name", save_name,
                "--sub", sub,
                "--campaign-seed", args.campaign_seed,
            ])
        except Exception as exc:
            probe = {
                "command": [],
                "returncode": 125,
                "timed_out": False,
                "stdout_tail": "",
                "stderr_tail": repr(exc),
                "duration_seconds": 0,
            }
        finally:
            if server_parent is not None:
                shutil.rmtree(server_parent, ignore_errors=True)
        rec["steps"]["probe"] = probe
        result = out / "RESULT.json"
        if probe["returncode"] != 0 or not result.exists():
            rec.update({"pass": False, "error": "probe failed or RESULT.json missing"})
            records.append(rec)
            write_snapshot(args, manifest, records, complete=False)
            continue

        strict = run([
            sys.executable, str(ROOT / "scripts/validate_g6_result.py"), str(result)
        ], timeout=60)
        rec["steps"]["strict_validate"] = strict
        if strict["returncode"] != 0:
            rec.update({"pass": False, "error": "strict G6 result validation failed"})
            records.append(rec)
            write_snapshot(args, manifest, records, complete=False)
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
            write_snapshot(args, manifest, records, complete=False)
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
            write_snapshot(args, manifest, records, complete=False)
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
        write_snapshot(args, manifest, records, complete=False)

    result = write_snapshot(args, manifest, records, complete=True)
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
