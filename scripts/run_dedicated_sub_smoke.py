#!/usr/bin/env python3
"""Run a headless Barotrauma Dedicated Server smoke test for one submarine."""
from __future__ import annotations

import argparse
import json
import pathlib
import queue
import subprocess
import threading
import time


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True)
    ap.add_argument("--sub-name", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--receipt", required=True)
    ap.add_argument("--startup-timeout", type=float, default=90)
    ap.add_argument("--round-timeout", type=float, default=150)
    args = ap.parse_args()

    exe = pathlib.Path(args.server).resolve()
    cwd = exe.parent
    log_path = pathlib.Path(args.log)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    receipt_path = pathlib.Path(args.receipt)
    receipt_path.parent.mkdir(parents=True, exist_ok=True)

    lines: list[str] = []
    q: queue.Queue[str] = queue.Queue()
    proc = subprocess.Popen(
        [str(exe)],
        cwd=str(cwd),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
    )

    def reader() -> None:
        assert proc.stdout is not None
        for line in proc.stdout:
            line = line.rstrip("\r\n")
            lines.append(line)
            print(line, flush=True)
            q.put(line)

    thread = threading.Thread(target=reader, daemon=True)
    thread.start()

    def wait_for(needle: str, timeout: float) -> bool:
        deadline = time.monotonic() + timeout
        if any(needle.lower() in x.lower() for x in lines):
            return True
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                return False
            try:
                line = q.get(timeout=min(1.0, max(0.05, deadline - time.monotonic())))
            except queue.Empty:
                continue
            if needle.lower() in line.lower():
                return True
        return False

    def send(command: str) -> None:
        if proc.stdin is None:
            raise RuntimeError("server stdin unavailable")
        print(f">>> {command}", flush=True)
        proc.stdin.write(command + "\n")
        proc.stdin.flush()

    status = "FAIL"
    failure = None
    selected = False
    round_started = False
    try:
        if not wait_for("Server started", args.startup_timeout):
            raise RuntimeError("Dedicated Server did not reach 'Server started'")
        send("gamemode 0")
        time.sleep(0.5)
        send(f"sub {args.sub_name}")
        selected = wait_for(f"Selected sub: {args.sub_name}", 15)
        if not selected:
            raise RuntimeError(f"server did not select submarine {args.sub_name!r}")
        send("start")
        round_started = wait_for("Round started.", args.round_timeout)
        if not round_started:
            tail = "\n".join(lines[-120:])
            raise RuntimeError("round did not start\n" + tail)
        status = "PASS"
    except Exception as exc:
        failure = str(exc)
    finally:
        if proc.poll() is None:
            try:
                send("end")
                time.sleep(1)
                send("quit")
                proc.wait(timeout=20)
            except Exception:
                proc.kill()
                proc.wait(timeout=10)
        thread.join(timeout=3)
        log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    error_markers = [
        line for line in lines
        if any(token in line.lower() for token in (
            "error loading submarine",
            "loading submarine",
            "exception",
            "could not find item prefab",
            "could not find structure prefab",
            "failed to start a new round",
        ))
    ]
    # A successful round start is the primary runtime gate, but preserve all
    # suspicious lines for review rather than silently discarding them.
    receipt = {
        "schema": "qyz.dedicated-smoke.v1",
        "status": status,
        "sub_name": args.sub_name,
        "selected": selected,
        "round_started": round_started,
        "process_exit_code": proc.returncode,
        "failure": failure,
        "suspicious_lines": error_markers[-100:],
        "log": str(log_path),
    }
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False))
    if status != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
