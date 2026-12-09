#!/usr/bin/env python3
"""Run a Barotrauma Dedicated Server submarine smoke test through a real PTY.

Barotrauma intentionally ignores redirected stdin, so Windows CI must use
ConPTY/pywinpty rather than subprocess pipes for interactive console commands.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import queue
import re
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

    from winpty import PtyProcess

    exe = pathlib.Path(args.server).resolve()
    cwd = exe.parent
    log_path = pathlib.Path(args.log)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    receipt_path = pathlib.Path(args.receipt)
    receipt_path.parent.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    proc = PtyProcess.spawn([str(exe)], cwd=str(cwd), env=env, dimensions=(40, 160))

    lines: list[str] = []
    q: queue.Queue[str] = queue.Queue()

    def reader() -> None:
        pending = ""
        while True:
            try:
                chunk = proc.read(4096)
            except EOFError:
                break
            if not chunk:
                if not proc.isalive():
                    break
                continue
            pending += chunk.replace("\r\n", "\n").replace("\r", "\n")
            while "\n" in pending:
                line, pending = pending.split("\n", 1)
                line = line.rstrip()
                lines.append(line)
                print(line, flush=True)
                q.put(line)
        if pending:
            line = pending.rstrip()
            lines.append(line)
            print(line, flush=True)
            q.put(line)

    thread = threading.Thread(target=reader, daemon=True)
    thread.start()

    def wait_for(needle: str, timeout: float) -> bool:
        needle_l = needle.lower()
        if any(needle_l in x.lower() for x in lines):
            return True
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if not proc.isalive() and q.empty():
                return False
            try:
                line = q.get(timeout=min(1.0, max(0.05, deadline - time.monotonic())))
            except queue.Empty:
                continue
            if needle_l in line.lower():
                return True
        return False

    ansi_re = re.compile(r"\\x1b\\[[0-?]*[ -/]*[@-~]")

    def selection_names() -> list[str]:
        result = []
        for raw in lines:
            clean = ansi_re.sub("", raw)
            low = clean.lower()
            marker = "selected sub:"
            if marker in low:
                pos = low.index(marker)
                result.append(clean[pos + len(marker):].strip())
        return result

    def wait_for_selection_change(before: str | None, timeout: float) -> str | None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            names = selection_names()
            if names:
                current = names[-1]
                if before is None or current != before:
                    return current
            if not proc.isalive():
                return None
            time.sleep(0.1)
        return None

    def send(command: str) -> None:
        print(f">>> {command}", flush=True)
        proc.write(command + "\r\n")

    status = "FAIL"
    failure = None
    selected = False
    selected_console_name = None
    round_started = False
    server_started = False
    try:
        server_started = wait_for("Server started", args.startup_timeout)
        if not server_started:
            raise RuntimeError("Dedicated Server did not reach 'Server started'")
        send("gamemode 0")
        time.sleep(0.8)
        names_before = selection_names()
        selected_before = names_before[-1] if names_before else None
        send(f"sub {args.sub_name}")
        selected_console_name = wait_for_selection_change(selected_before, 20)
        selected = selected_console_name is not None
        if not selected:
            raise RuntimeError(
                f"server did not change selected submarine for {args.sub_name!r}; "
                f"before={selected_before!r}, after={selection_names()[-10:]}"
            )
        send("start")
        round_started = wait_for("Round started.", args.round_timeout)
        if not round_started:
            tail = "\n".join(lines[-160:])
            raise RuntimeError("round did not start\n" + tail)
        status = "PASS"
    except Exception as exc:
        failure = str(exc)
    finally:
        if proc.isalive():
            try:
                if round_started:
                    send("end")
                    time.sleep(1)
                send("quit")
                deadline = time.monotonic() + 20
                while proc.isalive() and time.monotonic() < deadline:
                    time.sleep(0.2)
            except Exception:
                pass
        if proc.isalive():
            try:
                proc.close(force=True)
            except Exception:
                pass
        thread.join(timeout=4)
        log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    suspicious = [
        line for line in lines
        if any(token in line.lower() for token in (
            "error loading submarine",
            "loading submarine",
            "could not find item prefab",
            "could not find structure prefab",
            "failed to start a new round",
            "exception",
        ))
        # Missing serversettings.xml on an ephemeral clean CI install is expected.
        and "serversettings.xml" not in line.lower()
    ]
    receipt = {
        "schema": "qyz.dedicated-smoke.v2",
        "status": status,
        "sub_name": args.sub_name,
        "server_started": server_started,
        "selected": selected,
        "selected_console_name": selected_console_name,
        "round_started": round_started,
        "process_exit_code": proc.exitstatus if not proc.isalive() else None,
        "failure": failure,
        "suspicious_lines": suspicious[-100:],
        "log": str(log_path),
    }
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=True))
    if status != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
