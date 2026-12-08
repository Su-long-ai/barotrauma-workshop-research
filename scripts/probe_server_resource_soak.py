#!/usr/bin/env python3
"""Controlled dedicated-server resource soak for performance G7 evidence.

This is intentionally a runtime probe, not a G7 promotion by itself. It keeps the
server console responsive while sampling CPU/RSS/thread state and records exact
round lifecycle signals plus any material errors.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import re
import statistics
import time

import pexpect
import psutil

HARD_RE = re.compile(
    r"error CS\d{4}|Compilation failed|Package Error:|Unhandled Exception|Fatal Error|"
    r"plugin failed|failed to load content|duplicate identifier|failed to add the prefab",
    re.I,
)


def percentile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    xs = sorted(values)
    idx = max(0, min(len(xs) - 1, math.ceil(q * len(xs)) - 1))
    return xs[idx]


def sample_tree(root: psutil.Process) -> dict:
    procs = [root]
    try:
        procs += root.children(recursive=True)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass

    rss = 0
    threads = 0
    cpu = 0.0
    alive = 0
    for p in procs:
        try:
            with p.oneshot():
                rss += p.memory_info().rss
                threads += p.num_threads()
                cpu += p.cpu_percent(None)
                alive += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return {
        "t_monotonic": time.monotonic(),
        "processes": alive,
        "rss_mb": rss / (1024 * 1024),
        "threads": threads,
        "cpu_pct": cpu,
    }


def summarize(samples: list[dict]) -> dict:
    if not samples:
        return {}
    rss = [float(s["rss_mb"]) for s in samples]
    threads = [int(s["threads"]) for s in samples]
    cpu = [float(s["cpu_pct"]) for s in samples]
    q = max(1, len(samples) // 4)
    first_rss = statistics.fmean(rss[:q])
    last_rss = statistics.fmean(rss[-q:])
    first_threads = statistics.fmean(threads[:q])
    last_threads = statistics.fmean(threads[-q:])
    nondecreasing_threads = all(b >= a for a, b in zip(threads, threads[1:]))
    return {
        "sample_count": len(samples),
        "rss_mb_mean": statistics.fmean(rss),
        "rss_mb_peak": max(rss),
        "rss_mb_first_quartile_mean": first_rss,
        "rss_mb_last_quartile_mean": last_rss,
        "rss_mb_quartile_delta": last_rss - first_rss,
        "threads_first_quartile_mean": first_threads,
        "threads_last_quartile_mean": last_threads,
        "threads_quartile_delta": last_threads - first_threads,
        "threads_peak": max(threads),
        "threads_strictly_nondecreasing": nondecreasing_threads,
        "cpu_pct_mean": statistics.fmean(cpu),
        "cpu_pct_p95": percentile(cpu, 0.95),
    }


class Server:
    def __init__(self, server: pathlib.Path, log_path: pathlib.Path):
        self.server = server
        self.log_path = log_path
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self.logf = log_path.open("w", encoding="utf-8", errors="replace")
        self.proc = pexpect.spawn(
            str(server / "DedicatedServer"),
            cwd=str(server),
            env={**os.environ, "TERM": "xterm"},
            encoding="utf-8",
            codec_errors="replace",
            timeout=5,
        )
        self.proc.logfile_read = self.logf
        self.server_started = False
        self.round_started = False
        self.round_ended = False

    def pump(self, seconds: float) -> None:
        end = time.monotonic() + seconds
        while time.monotonic() < end and self.proc.isalive():
            timeout = min(1.0, max(0.05, end - time.monotonic()))
            try:
                i = self.proc.expect(
                    [
                        r"\x1b\[6n",
                        r"Server started",
                        r"Round started\.",
                        r"Round ended\.",
                        pexpect.EOF,
                        pexpect.TIMEOUT,
                    ],
                    timeout=timeout,
                )
            except Exception:
                continue
            if i == 0:
                self.proc.send("\x1b[1;1R")
            elif i == 1:
                self.server_started = True
            elif i == 2:
                self.round_started = True
            elif i == 3:
                self.round_ended = True
            elif i == 4:
                break
        self.logf.flush()

    def wait_flag(self, attr: str, timeout: float) -> bool:
        end = time.monotonic() + timeout
        while time.monotonic() < end and self.proc.isalive():
            self.pump(min(1.0, end - time.monotonic()))
            if getattr(self, attr):
                return True
        return bool(getattr(self, attr))

    def send(self, command: str, settle: float = 1.0) -> None:
        self.proc.sendline(command)
        self.pump(settle)

    def text(self) -> str:
        self.logf.flush()
        return self.log_path.read_text(encoding="utf-8", errors="replace")

    def stop(self) -> None:
        try:
            if self.proc.isalive():
                self.proc.sendline("exit")
                self.pump(2)
        except Exception:
            pass
        try:
            if self.proc.isalive():
                self.proc.close(force=True)
        except Exception:
            pass
        self.logf.close()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seconds", type=int, default=120)
    ap.add_argument("--interval", type=float, default=1.0)
    ap.add_argument("--spawn-crawlers", type=int, default=20)
    ap.add_argument("--seed", default="qyz-performance-g7-resource-smoke")
    args = ap.parse_args()

    server_dir = pathlib.Path(args.server)
    outdir = pathlib.Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    log_path = outdir / "server.txt"

    sv = Server(server_dir, log_path)
    root = psutil.Process(sv.proc.pid)
    # Prime cpu_percent so subsequent samples represent intervals.
    try:
        root.cpu_percent(None)
    except psutil.Error:
        pass

    samples: list[dict] = []
    error = None
    responsive_checks = []
    try:
        if not sv.wait_flag("server_started", 100):
            raise RuntimeError("server did not start")

        for cmd, settle in [
            ("gamemode sandbox", 1),
            ("sub Dugong", 1),
            (f"seed {args.seed}", 1),
            ("start", 2),
        ]:
            sv.send(cmd, settle)

        if not sv.wait_flag("round_started", 180):
            raise RuntimeError("round did not start")

        sv.send("enablecheats", 1)
        sv.send("godmode_mainsub", 1)
        for _ in range(max(0, args.spawn_crawlers)):
            sv.send("spawn crawler outside", 0.12)

        start = time.monotonic()
        next_sample = start
        next_barrier = start + 20
        while time.monotonic() - start < args.seconds:
            now = time.monotonic()
            if now >= next_sample:
                try:
                    samples.append(sample_tree(root))
                except psutil.Error as exc:
                    raise RuntimeError(f"resource sample failed: {exc}") from exc
                next_sample += args.interval
            if now >= next_barrier:
                mark = len(sv.text())
                sv.send("showseed", 0.8)
                tail = sv.text()[mark:]
                ok = not re.search(r"No level loaded", tail, re.I) and not sv.round_ended
                responsive_checks.append({"elapsed_s": now - start, "ok": ok, "tail": tail[-1200:]})
                if not ok:
                    raise RuntimeError("active-round responsiveness barrier failed")
                next_barrier += 20
            sv.pump(0.20)

        sv.send("end", 2)
        sv.wait_flag("round_ended", 30)
    except Exception as exc:
        error = repr(exc)
    finally:
        sv.stop()

    text = log_path.read_text(encoding="utf-8", errors="replace")
    hard = [line for line in text.splitlines() if HARD_RE.search(line)]
    result = {
        "schema": "qyz.performance.resource-soak.v1",
        "scope": "INFRA_SMOKE_NOT_G7_PROMOTION",
        "game_target": "1.15.34.1-current-dedicated-server",
        "seed": args.seed,
        "requested_seconds": args.seconds,
        "sample_interval_seconds": args.interval,
        "spawned_crawlers": args.spawn_crawlers,
        "server_started": sv.server_started,
        "round_started": sv.round_started,
        "round_ended": sv.round_ended,
        "responsive_checks": responsive_checks,
        "probe_error": error,
        "hard_errors": hard[-100:],
        "summary": summarize(samples),
        "samples": samples,
    }
    result["valid"] = bool(
        error is None
        and sv.server_started
        and sv.round_started
        and sv.round_ended
        and not hard
        and len(samples) >= max(10, int(args.seconds / max(args.interval, 0.1)) * 0.8)
        and responsive_checks
        and all(x["ok"] for x in responsive_checks)
    )
    (outdir / "RESULT.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "samples"}, ensure_ascii=False, indent=2))
    return 0 if result["valid"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
