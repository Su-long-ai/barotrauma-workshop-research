#!/usr/bin/env python3
"""Deterministically find a vanilla campaign seed with A -> station B -> distinct C.

This is topology preflight only. It never counts as G6 evidence.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import pathlib
import time


ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "g6_probe", ROOT / "scripts" / "probe_station_transition_g6.py"
)
G6 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(G6)


def save_file(save_name: str):
    return pathlib.Path.home() / ".local/share/Daedalic Entertainment GmbH/Barotrauma/Multiplayer" / f"{save_name}.save"


def candidate_path(info):
    a = info.get("current_index")
    station_bs = [
        b for b in (info.get("adjacent_indices") or [])
        if G6._station_location(info, b)
    ]
    for b in station_bs:
        onward = [c for c in G6._adjacent_for(info, b) if c != a]
        if onward:
            # Prefer a station C for diagnostics, but G6 only requires a real onward route.
            onward.sort(key=lambda c: (not G6._station_location(info, c), c))
            return {"a": a, "b": b, "c": onward[0], "b_station": True,
                    "c_station": G6._station_location(info, onward[0])}
    return None


def probe(server_root: pathlib.Path, outdir: pathlib.Path, seed: str, ordinal: int):
    save_name = f"qyz-g6-seed-{ordinal:02d}"
    save = save_file(save_name)
    save.parent.mkdir(parents=True, exist_ok=True)
    try:
        save.unlink()
    except FileNotFoundError:
        pass

    server = G6.Server(server_root, outdir / f"{ordinal:02d}-{seed}.server.txt")
    receipt = {"seed": seed, "save_name": save_name}
    try:
        if not server.wait_for(r"Server started", 90):
            raise RuntimeError("server did not start")
        server.send('sub "Dugong"', 0.5)
        mark = server.mark()
        server.send(f'seed "{seed}"', 0.5)
        receipt["seed_command_window"] = G6.clean(server.since(mark))[-2000:]
        server.send("gamemode campaign", 0.5)
        if not server.wait_for(r"Do you want to start a new campaign", 15):
            raise RuntimeError("campaign setup prompt missing")
        server.send("y", 0.5)
        if not server.wait_for(r"Enter a save name", 15):
            raise RuntimeError("save-name prompt missing")
        start_mark = server.mark()
        server.send(save_name, 0.5)
        if not server.wait_for_new(r"Campaign started!", 90, start_mark):
            raise RuntimeError("campaign did not start")
        info = G6.wait_save(save_name, lambda x: x.get("current_index", -1) >= 0, 30)
        if not info:
            raise RuntimeError("campaign save missing")
        route = candidate_path(info)
        receipt.update({
            "map": info,
            "route": route,
            "pass": route is not None,
        })
    except Exception as exc:
        receipt.update({"pass": False, "error": repr(exc)})
    finally:
        server.stop()
        time.sleep(0.5)
    try:
        save.unlink()
    except FileNotFoundError:
        pass
    return receipt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True, type=pathlib.Path)
    ap.add_argument("--out", required=True, type=pathlib.Path)
    ap.add_argument("--count", type=int, default=12)
    ap.add_argument("--prefix", default="QYZG6V1")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    attempts = []
    selected = None
    for i in range(1, args.count + 1):
        seed = f"{args.prefix}-{i:02d}"
        receipt = probe(args.server, args.out, seed, i)
        attempts.append(receipt)
        if receipt.get("pass"):
            selected = receipt
            break

    result = {
        "schema": "qyz.g6.seed-preflight.v1",
        "scope": "topology-only; NOT G6 evidence",
        "selected_seed": selected.get("seed") if selected else None,
        "selected_route": selected.get("route") if selected else None,
        "attempts": attempts,
        "pass": selected is not None,
    }
    (args.out / "RESULT.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if selected else 2)


if __name__ == "__main__":
    main()
