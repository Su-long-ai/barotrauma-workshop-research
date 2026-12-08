#!/usr/bin/env python3
"""Run canonical G6 once for an already-materialized exact non-vessel profile.

The caller owns profile materialization and protocol-client compilation. This driver
clones the immutable server template, runs the canonical transition probe, validates
runtime identity, packs an immutable PASS_PROFILE receipt, and deletes the clone.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]


def tail(value, limit=12000):
    if value is None:
        return ""
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="replace")
    return str(value)[-limit:]


def run(cmd, timeout):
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
            "stdout_tail": tail(p.stdout),
            "stderr_tail": tail(p.stderr),
            "duration_seconds": round(time.time() - started, 3),
        }
    except subprocess.TimeoutExpired as e:
        return {
            "command": cmd,
            "returncode": 124,
            "timed_out": True,
            "timeout_seconds": timeout,
            "stdout_tail": tail(e.stdout),
            "stderr_tail": tail(e.stderr),
            "duration_seconds": round(time.time() - started, 3),
        }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True, type=pathlib.Path)
    ap.add_argument("--fake-client", required=True, type=pathlib.Path)
    ap.add_argument("--identity", required=True, type=pathlib.Path)
    ap.add_argument("--out", required=True, type=pathlib.Path)
    ap.add_argument("--variant", required=True)
    ap.add_argument("--source-commit", required=True)
    ap.add_argument("--game-version", default="1.15.34.1")
    ap.add_argument("--sub", default="Dugong")
    ap.add_argument("--campaign-seed", default="QYZG6V1-01")
    ap.add_argument("--client-ingame-timeout", type=int, default=90)
    ap.add_argument("--probe-timeout", type=int, default=900)
    args = ap.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    save_name = "qyz-g6-profile-" + "".join(
        c.lower() if c.isalnum() else "-" for c in args.variant
    ).strip("-")[:48]

    parent = pathlib.Path(tempfile.mkdtemp(prefix="qyz-g6-profile-"))
    server = parent / "server"
    records = {}
    passed = False
    try:
        shutil.copytree(args.server, server, symlinks=True)
        probe = run([
            sys.executable,
            str(ROOT / "scripts/probe_station_transition_g6.py"),
            "--server", str(server),
            "--fake-client", str(args.fake_client),
            "--out", str(args.out),
            "--save-name", save_name,
            "--sub", args.sub,
            "--campaign-seed", args.campaign_seed,
            "--client-ingame-timeout", str(args.client_ingame_timeout),
        ], args.probe_timeout)
        records["probe"] = probe
        if probe["returncode"] != 0:
            raise RuntimeError("canonical G6 probe failed")

        result = args.out / "RESULT.json"
        strict = run([
            sys.executable,
            str(ROOT / "scripts/validate_g6_result.py"),
            str(result),
        ], 60)
        records["strict"] = strict
        if strict["returncode"] != 0:
            raise RuntimeError("strict G6 result validation failed")

        runtime = args.out / "RUNTIME_IDENTITY.json"
        runtime_check = run([
            sys.executable,
            str(ROOT / "scripts/validate_g6_runtime_logs.py"),
            "--phase1-log", str(args.out / "phase1.server.txt"),
            "--phase2-log", str(args.out / "phase2.server.txt"),
            "--expected-version", args.game_version,
            "--expected-submarine", args.sub,
            "--result", str(result),
            "--out", str(runtime),
        ], 60)
        records["runtime_identity"] = runtime_check
        if runtime_check["returncode"] != 0:
            raise RuntimeError("runtime version/vessel identity failed")

        acceptance = args.out / "ACCEPTANCE.json"
        packed = run([
            sys.executable,
            str(ROOT / "scripts/pack_g6_receipt.py"),
            "--result", str(result),
            "--identity", str(args.identity),
            "--runtime-log-identity", str(runtime),
            "--game-version", args.game_version,
            "--variant", args.variant,
            "--submarine", args.sub,
            "--source-commit", args.source_commit,
            "--evidence-status", "PASS_PROFILE",
            "--out", str(acceptance),
        ], 60)
        records["pack"] = packed
        if packed["returncode"] != 0:
            raise RuntimeError("acceptance receipt packing failed")

        receipt = json.loads(acceptance.read_text(encoding="utf-8"))
        passed = receipt.get("pass") is True
        if not passed:
            raise RuntimeError("acceptance receipt is not passing")
    except Exception as exc:
        records["error"] = repr(exc)
    finally:
        shutil.rmtree(parent, ignore_errors=True)

    summary = {
        "schema": "qyz.g6.generic-profile-run.v1",
        "variant": args.variant,
        "submarine": args.sub,
        "game_version": args.game_version,
        "campaign_seed": args.campaign_seed,
        "client_ingame_timeout": args.client_ingame_timeout,
        "source_commit": args.source_commit,
        "server_template": str(args.server),
        "identity": str(args.identity),
        "acceptance_receipt": str(args.out / "ACCEPTANCE.json"),
        "isolated_server_root": True,
        "steps": records,
        "pass": passed,
    }
    (args.out / "PROFILE_RESULT.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
