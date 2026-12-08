#!/usr/bin/env python3
"""Current-B0 fixed-seed semantic A/B for the cleanup support success path.

CONTROL is the exact pinned B0 profile.
CLEANUP is the exact pinned B0 profile plus QYZ Enhanced Loading Exception Cleanup.
A test-only generation fingerprint probe is appended to both arms.
The run order is CONTROL, CLEANUP, CLEANUP, CONTROL.

Live Item/MapEntity snapshots are retained as observations but excluded from the
semantic gate because runtime content can create them after RoundStarted.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import pexpect
import re
import shutil
import signal
import time
import xml.etree.ElementTree as ET

CLEANUP_FOLDER = "QYZ_ENLO_CLEANUP"
DYNAMIC_KEYS = {"overall_sha256", "mapentities_sha256", "mapentity_count", "item_count"}
HARD_RE = re.compile(
    r"error CS\d{4}|Compilation failed|Package Error:|Unhandled Exception|Fatal Error|"
    r"\[GenerationFingerprint\] ERROR|failed to load content|duplicate identifier",
    re.I,
)


def read_fp(path: pathlib.Path) -> dict[str, str]:
    out = {}
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        if "=" in raw:
            k, v = raw.split("=", 1)
            out[k] = v
    return out


def differences(a: dict, b: dict) -> dict:
    keys = sorted(set(a) | set(b))
    return {k: {"left": a.get(k), "right": b.get(k)} for k in keys if a.get(k) != b.get(k)}


def generation_core(d: dict[str, str]) -> dict[str, str]:
    return {k: v for k, v in d.items() if k not in DYNAMIC_KEYS}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True)
    ap.add_argument("--library", required=True)
    ap.add_argument("--profile-json", required=True)
    ap.add_argument("--local-root", required=True)
    ap.add_argument("--config-template", required=True)
    ap.add_argument("--server-settings", required=True)
    ap.add_argument("--probe", required=True)
    ap.add_argument("--cleanup", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", default="qyz-current-b0-cleanup-semantic-v1")
    args = ap.parse_args()

    sv = pathlib.Path(args.server)
    lib = pathlib.Path(args.library)
    rows = json.loads(pathlib.Path(args.profile_json).read_text(encoding="utf-8"))
    local_root = pathlib.Path(args.local_root)
    config_template = pathlib.Path(args.config_template)
    server_settings = pathlib.Path(args.server_settings)
    probe_src = pathlib.Path(args.probe)
    outdir = pathlib.Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)

    local_sources = {}
    for fl in local_root.glob("*/filelist.xml"):
        try:
            name = ET.parse(fl).getroot().attrib.get("name", "")
        except ET.ParseError:
            continue
        if name:
            local_sources[name] = fl.parent

    def materialize(arm: str) -> list[dict]:
        lm = sv / "LocalMods"
        shutil.rmtree(lm, ignore_errors=True)
        lm.mkdir()
        tree = ET.parse(config_template)
        root = tree.getroot()
        root.set("language", "English")
        root.set("verboselogging", "true")
        root.set("savedebugconsolelogs", "true")
        root.set("autoordermodlist", "false")
        regs = root.find("contentpackages").find("regularpackages")
        regs.clear()
        materialized = []
        for i, row in enumerate(rows):
            if row["type"] == "Vanilla":
                continue

            if row["type"] == "Workshop":
                src = lib / "steamapps/workshop/content/602960" / row["id"]
                folder = row["id"]
            else:
                src = local_sources.get(row["name"])
                if src is None:
                    raise RuntimeError("missing local package " + row["name"])
                folder = src.name
            shutil.copytree(src, lm / folder, dirs_exist_ok=True)
            ET.SubElement(regs, "package", {"path": f"LocalMods/{folder}/filelist.xml", "enabled": "true"})
            materialized.append({"index": i, **row, "folder": folder})

        if arm == "CLEANUP":
            cleanup_src = pathlib.Path(args.cleanup)
            shutil.copytree(cleanup_src, lm / CLEANUP_FOLDER, dirs_exist_ok=True)
            ET.SubElement(
                regs,
                "package",
                {"path": f"LocalMods/{CLEANUP_FOLDER}/filelist.xml", "enabled": "true"},
            )

        shutil.copytree(probe_src, lm / "QYZ_GenerationFingerprintProbe", dirs_exist_ok=True)
        ET.SubElement(
            regs,
            "package",
            {"path": "LocalMods/QYZ_GenerationFingerprintProbe/filelist.xml", "enabled": "true"},
        )
        ET.indent(tree, space="  ")
        tree.write(sv / "config_player.xml", encoding="utf-8", xml_declaration=True)
        shutil.copy(server_settings, sv / "serversettings.xml")
        return materialized

    def run_arm(arm: str, rep: int) -> dict:
        materialized = materialize(arm)
        fp_path = sv / "GenerationFingerprint.txt"
        if fp_path.exists():
            fp_path.unlink()
        log_path = outdir / f"{arm}_{rep}.server.txt"
        error = None
        server_started = False
        round_started = False
        fingerprint_signal = False

        with log_path.open("w", encoding="utf-8", errors="replace") as log:
            child = pexpect.spawn(
                str(sv / "DedicatedServer"),
                cwd=str(sv),
                env={**os.environ, "TERM": "xterm"},
                encoding="utf-8",
                codec_errors="replace",
                timeout=5,
            )
            child.logfile_read = log

            def pump(seconds: float) -> bool:
                nonlocal server_started, round_started, fingerprint_signal
                deadline = time.monotonic() + seconds
                while time.monotonic() < deadline and child.isalive():
                    try:
                        i = child.expect(
                            [
                                r"\x1b\[6n",
                                r"Server started",
                                r"Round started\.",
                                r"\[GenerationFingerprint\] wrote",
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
                        server_started = True
                    elif i == 2:
                        round_started = True
                    elif i == 3:
                        fingerprint_signal = True
                    elif i == 4:
                        return False
                return child.isalive()

            try:
                deadline = time.monotonic() + 120
                while time.monotonic() < deadline and not server_started:
                    pump(0.5)
                if not server_started:
                    raise RuntimeError("server did not start")
                for cmd, settle in (
                    ("enablecheats", 0.5),
                    ("gamemode sandbox", 0.5),
                    ("sub Dugong", 0.5),
                    (f"seed {args.seed}", 0.5),
                    ("start", 2.0),
                ):
                    child.sendline(cmd)
                    pump(settle)
                deadline = time.monotonic() + 180
                while time.monotonic() < deadline and not fingerprint_signal:
                    pump(0.5)
                if not fingerprint_signal or not fp_path.exists():
                    raise RuntimeError("generation fingerprint not produced")
                round_started = True
            except Exception as exc:
                error = repr(exc)
            finally:
                try:
                    child.sendline("quit")
                    pump(1.5)
                except Exception:
                    pass
                if child.isalive():
                    try:
                        child.sendcontrol("c")
                        child.close(force=True)
                    except Exception:
                        try:
                            child.kill(signal.SIGKILL)
                        except Exception:
                            pass

        body = log_path.read_text(encoding="utf-8", errors="replace")
        hard = [line for line in body.splitlines() if HARD_RE.search(line)]
        fp = read_fp(fp_path) if fp_path.exists() else {}
        rec = {
            "arm": arm,
            "rep": rep,
            "seed": args.seed,
            "materialized_count": len(materialized),
            "cleanup_present": arm == "CLEANUP",
            "server_started": server_started,
            "round_started": round_started,
            "fingerprint_signal": fingerprint_signal,
            "probe_error": error,
            "hard_errors": hard[-100:],
            "fingerprint": fp,
        }
        rec["valid"] = bool(
            server_started
            and round_started
            and fingerprint_signal
            and error is None
            and not hard
            and fp.get("overall_sha256")
        )
        (outdir / f"{arm}_{rep}.json").write_text(
            json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return rec

    order = [("CONTROL", 1), ("CLEANUP", 1), ("CLEANUP", 2), ("CONTROL", 2)]
    runs = [run_arm(arm, rep) for arm, rep in order]

    def fp(arm: str, rep: int) -> dict:
        return next(x["fingerprint"] for x in runs if x["arm"] == arm and x["rep"] == rep)

    valid = all(x["valid"] for x in runs)
    control_repeat_equal = valid and generation_core(fp("CONTROL", 1)) == generation_core(fp("CONTROL", 2))
    cleanup_repeat_equal = valid and generation_core(fp("CLEANUP", 1)) == generation_core(fp("CLEANUP", 2))
    diff = {}
    semantic_equal = False
    if control_repeat_equal and cleanup_repeat_equal:
        a = generation_core(fp("CONTROL", 1))
        b = generation_core(fp("CLEANUP", 1))
        diff = {
            k: {"control": a.get(k), "cleanup": b.get(k)}
            for k in sorted(set(a) | set(b))
            if a.get(k) != b.get(k)
        }
        semantic_equal = not diff

    dyn = {
        "CONTROL_repeat": differences(
            {k: v for k, v in fp("CONTROL", 1).items() if k in DYNAMIC_KEYS},
            {k: v for k, v in fp("CONTROL", 2).items() if k in DYNAMIC_KEYS},
        ) if valid else {},
        "CLEANUP_repeat": differences(
            {k: v for k, v in fp("CLEANUP", 1).items() if k in DYNAMIC_KEYS},
            {k: v for k, v in fp("CLEANUP", 2).items() if k in DYNAMIC_KEYS},
        ) if valid else {},
        "CONTROL_vs_CLEANUP": differences(
            {k: v for k, v in fp("CONTROL", 1).items() if k in DYNAMIC_KEYS},
            {k: v for k, v in fp("CLEANUP", 1).items() if k in DYNAMIC_KEYS},
        ) if valid else {},
    }

    result = {
        "schema": "qyz.performance.current-b0-cleanup-success-semantics.v1",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "target_game_version": "1.15.34.1-current-linux-dedicated-server",
        "scope": "PINNED_B0_PLUS_CLEANUP_SUCCESS_PATH_ABBA",
        "cleanup_support": "QYZ Enhanced Loading Exception Cleanup",
        "seed": args.seed,
        "run_order": [f"{a}#{b}" for a, b in order],
        "all_runs_valid": valid,
        "control_repeat_equal": control_repeat_equal,
        "cleanup_repeat_equal": cleanup_repeat_equal,
        "semantic_equal": semantic_equal,
        "differences": diff,
        "ignored_dynamic_runtime_keys": sorted(DYNAMIC_KEYS),
        "dynamic_runtime_observations": dyn,
        "runs": [
            {
                "arm": x["arm"],
                "rep": x["rep"],
                "valid": x["valid"],
                "cleanup_present": x["cleanup_present"],
                "overall_sha256": x["fingerprint"].get("overall_sha256"),
                "level_cells_sha256": x["fingerprint"].get("level_cells_sha256"),
                "submarines_sha256": x["fingerprint"].get("submarines_sha256"),
                "probe_error": x["probe_error"],
                "hard_errors": x["hard_errors"],
            }
            for x in runs
        ],
        "interpretation": (
            "PASS means the pinned current-B0 profile is semantically stable across an "
            "CONTROL-CLEANUP-CLEANUP-CONTROL where the only composition difference is the "
            "narrow cleanup support. Dynamic post-RoundStarted Item/MapEntity observations are not gates."
        ),
    }
    (outdir / "RESULT.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if valid and control_repeat_equal and cleanup_repeat_equal and semantic_equal else 2


if __name__ == "__main__":
    raise SystemExit(main())
