#!/usr/bin/env python3
"""Fault-injection proof for QYZ Enhanced Loading exception cleanup.

The server directory must already contain the exact target composition plus:
- QYZ Enhanced Loading Exception Cleanup Hardening
- QYZ Enhanced Hardening Current-B0 Fault Probe

This probe deliberately throws once from Level.Generate after Enhanced Loading has
entered its cleanup state. It proves cleanup only; it never attributes a historical
freeze and it is not a normal-game G8 receipt.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import re
import signal
import time

import pexpect

HARD_RE = re.compile(
    r"error CS\d{4}|Compilation failed|Package Error:|Fatal Error|"
    r"failed to load content|duplicate identifier|failed to add the prefab",
    re.I,
)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", default="qyz-current-b0-enlo-cleanup-v1")
    args = ap.parse_args()

    sv = pathlib.Path(args.server)
    outdir = pathlib.Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    log_path = outdir / "server.txt"

    state = {
        "server_started": False,
        "hardening_initialized": False,
        "probe_initialized": False,
        "before": None,
        "before_throw": None,
        "observer_finalizer": None,
        "hardening_before": None,
        "hardening_after": None,
        "hardening_exception_type": None,
        "gameversion_responsive_after_fault": False,
        "probe_error": None,
    }

    with log_path.open("w", encoding="utf-8", errors="replace") as logf:
        child = pexpect.spawn(
            str(sv / "DedicatedServer"),
            cwd=str(sv),
            env={**os.environ, "TERM": "xterm"},
            encoding="utf-8",
            codec_errors="replace",
            timeout=5,
        )
        child.logfile_read = logf

        def pump(seconds: float) -> bool:
            deadline = time.monotonic() + seconds
            while time.monotonic() < deadline and child.isalive():
                try:
                    i = child.expect(
                        [
                            r"\x1b\[6n",
                            r"Server started",
                            r"1\.15\.34\.1",
                            r"\[EnLoHardening\] initialized",
                            r"\[EnLoHardeningProbe\] initialized",
                            r"\[EnLoHardeningProbe\] BEFORE=(\w+)",
                            r"\[EnLoHardeningProbe\] BEFORE_THROW=(\w+)",
                            r"\[EnLoHardeningProbe\] OBSERVER_FINALIZER=(\w+) BEFORE=(\w+) EX=([^\s]+)",
                            r"\[EnLoHardening\] exception cleanup before=(\w+) after=(\w+) ex=([^\s]+)",
                            pexpect.EOF,
                            pexpect.TIMEOUT,
                        ],
                        timeout=min(1.0, max(0.05, deadline - time.monotonic())),
                    )
                except Exception:
                    continue
                if i == 0:
                    child.send("\x1b[1;1R")
                elif i == 1:
                    state["server_started"] = True
                elif i == 2:
                    state["gameversion_responsive_after_fault"] = True
                elif i == 3:
                    state["hardening_initialized"] = True
                elif i == 4:
                    state["probe_initialized"] = True
                elif i == 5:
                    state["before"] = child.match.group(1)
                elif i == 6:
                    state["before_throw"] = child.match.group(1)
                elif i == 7:
                    state["observer_finalizer"] = child.match.group(1)
                elif i == 8:
                    state["hardening_before"] = child.match.group(1)
                    state["hardening_after"] = child.match.group(2)
                    state["hardening_exception_type"] = child.match.group(3)
                elif i == 9:
                    return False
            return child.isalive()

        try:
            deadline = time.monotonic() + 120
            while time.monotonic() < deadline and not state["server_started"]:
                pump(0.5)
            if not state["server_started"]:
                raise RuntimeError("server did not start")

            for command, settle in (
                ("enablecheats", 1),
                ("gamemode sandbox", 1),
                ("sub Dugong", 1),
                (f"seed {args.seed}", 1),
                ("start", 45),
            ):
                child.sendline(command)
                pump(settle)
                if state["hardening_after"] is not None:
                    break

            if state["hardening_after"] is None:
                pump(30)
            child.sendline("gameversion")
            pump(6)
        except Exception as exc:
            state["probe_error"] = repr(exc)
        finally:
            try:
                child.sendline("quit")
                child.expect(pexpect.EOF, timeout=5)
            except Exception:
                if child.isalive():
                    try:
                        child.sendcontrol("c")
                        pump(1)
                        child.close(force=True)
                    except Exception:
                        try:
                            child.kill(signal.SIGKILL)
                        except Exception:
                            pass

    body = log_path.read_text(encoding="utf-8", errors="replace")
    hard = [line for line in body.splitlines() if HARD_RE.search(line)]

    valid = bool(
        state["server_started"]
        and state["hardening_initialized"]
        and state["probe_initialized"]
        and state["before"] is not None
        and state["before_throw"] is not None
        and state["hardening_before"] is not None
        and state["hardening_after"] is not None
        and state["probe_error"] is None
        and not hard
    )
    fixed = bool(
        valid
        and state["before"] != "SustainedLowLatency"
        and state["before_throw"] == "SustainedLowLatency"
        and state["hardening_before"] == "SustainedLowLatency"
        and state["hardening_after"] == state["before"]
        and state["gameversion_responsive_after_fault"]
    )

    result = {
        "schema": "qyz.performance.enhanced-cleanup-current-b0-fault.v1",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "target_game_version": "1.15.34.1-current-dedicated-server",
        "scope": "CURRENT_B0_PLUS_CLEANUP_PLUS_FAULT_PROBE_NOT_G8",
        "enhanced_loading_workshop_id": "3623124595",
        "historical_freeze_attribution": "UNATTRIBUTED",
        **state,
        "hard_errors": hard[-100:],
        "valid": valid,
        "exception_cleanup_hardening_confirmed": fixed,
        "interpretation": (
            "PASS means the current-B0 overlay reached Enhanced Loading's stale "
            "SustainedLowLatency exception path, the narrow finalizer restored the "
            "pre-generation mode, the original exception path remained observable, "
            "and the server stayed responsive. It is not a historic freeze cause claim."
        ),
    }
    (outdir / "RESULT.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if fixed else 2


if __name__ == "__main__":
    raise SystemExit(main())
