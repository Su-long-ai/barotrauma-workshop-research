#!/usr/bin/env python3
"""Extract data-only, bounded native comparison proof from digest-verified Actions ZIPs."""
from collections import Counter
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

TARGETS = {"watcherold", "charybdisdol", "watcherwanderer", "yellowboy_hatchling"}
EVIDENCE_LIMIT = 8 * 1024 * 1024

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def source_row(row):
    return {
        "event_id": row["event_id"],
        "xml_index": row.get("xml_index"),
        "path": row["source_path"],
        "owner": row["effective_package"],
        "fixture": row["phase"],
        "species": row["species_requested"],
        "min": int(row["native_min"]),
        "max": int(row["native_max"]),
        "init_count": row.get("native_init_count"),
        **{stage: dict(sorted(Counter(value["species"] for value in row.get(stage, {}).values()).items()))
           for stage in ("created", "released", "active")},
    }

def evidence(item):
    run, job, artifact, expected, name = item.split(",", maxsplit=4)
    path = Path(name)
    actual = digest(path)
    if actual != expected:
        raise ValueError(f"ZIP digest mismatch for artifact {artifact}")
    with ZipFile(path) as z:
        proof = z.getinfo("bt-event-evidence.json")
        if proof.file_size > EVIDENCE_LIMIT:
            raise ValueError("evidence JSON exceeds bound")
        doc = json.loads(z.read(proof))
    if str(doc.get("run_id")) != run or not all(x.isdecimal() for x in (run, job, artifact)):
        raise ValueError("run ID mismatch or invalid IDs")
    native = doc.get("unmodified_campaign_lifecycle", {})
    early, second = native.get("fresh", {}), native.get("reload", {})
    rounds = []
    probe = doc.get("instrumented_mission", {})
    for r in probe.get("rounds", []):
        natural = r["natural"].get("event_instances", [])
        wins = []
        for window in r["force_windows"]:
            source = window["exact_source"]
            species = source["source_species"]
            matching = [i for i in window["source_instances"] if i["species_requested"] == species]
            if species in TARGETS:
                matching = [i for i in matching if i["source_path"].casefold() == "2518816103/events/randommissionevents.xml"]
            wins.append({
                "source": source,
                "native_call_receipts": window.get("force_results", []),
                "legacy_console_initialized": window.get("native_console_initialized"),
                "window_seconds": window["force_window_seconds"],
                "source_instances": [source_row(i) for i in matching],
                "source_match": bool(matching),
                "target_errors": [l[:350] for l in window["bad_target_messages"] if species in l.casefold()],
                "observer_error_count": len(window["observer_errors"]),
            })
        rounds.append({
            "requested_seed": r["requested_seed"], "observed_engine_seeds": r["engine_level_seeds"],
            "actual_boat": r["actual_submarine"],
            "natural_seconds": r["natural_window_seconds"],
            "natural_observer_instances": len(natural),
            "natural_target_instances": [source_row(i) for i in natural if i["species_requested"] in TARGETS],
            "forced": wins,
        })
    bt_scan = next((r for r in doc.get("active_registered_character_scan", []) if r["identity"] == "2518816103"), {})
    other = [r for r in bt_scan.get("other_canonical_event_references", []) if r["source_species"] in TARGETS]
    stock = [r for r in bt_scan.get("production_events", []) if r["source_species"] in TARGETS]
    all_scan = doc.get("active_registered_character_scan", [])
    found = {species: [{"package": r["identity"], "path": f["xml_path"], "sha256": f["sha256"]}
                       for r in all_scan for f in r["registered_target_files"] if species in f["root_declared_names"]]
             for species in sorted(TARGETS)}
    return {
        "run": int(run), "job": int(job), "artifact": int(artifact), "artifact_sha256": actual,
        "source_commit": doc["checked_out_sha"], "runner": doc["runner"], "suite": doc["suite"],
        "recorded_status_not_release": doc["status"], "variant": doc.get("diagnostic_variant", "NONE"),
        "profile_sha256": doc["profile_file_sha256"], "active_plan_sha256": doc["test_active_order_sha256"],
        "engine_exe_sha256": doc.get("server_exe_sha256"), "package_drift": doc.get("package_source_drift_after_experiment"),
        "game_versions": sorted(set(early.get("observed_server_versions", [])+probe.get("runtime", {}).get("observed_server_versions", []))),
        "lifecycle": {
            "status": native.get("status"),
            "campaign_seed": early.get("requested_campaign_seed"),
            "matching_fresh_boat": early.get("actual_round_submarine_confirmed"),
            "matching_reload_boat": second.get("actual_round_submarine_confirmed"),
            "save": native.get("first_process_save"),
            "same_save_sha_verified_by_second_process": second.get("listed_save_path_and_sha256_match"),
            "fresh_material_error_count": len(early.get("material_errors", [])),
            "reload_material_error_count": len(second.get("material_errors", [])),
        },
        "registered_character_file_count": sum(r["declared_character_files"] for r in all_scan),
        "static_target_suppliers": found,
        "stock_event_references": dict(sorted(Counter(r["source_species"] for r in stock).items())),
        "stock_campaign_target_references": dict(sorted(Counter(r["source_species"] for r in other).items())),
        "native_target_registry": probe.get("native_target_registry"),
        "observer_start": probe.get("observer_ready"), "observer_error_count": len(probe.get("observer_errors_all", [])),
        "observer_failure": probe.get("failure"),
        "linux_terminal_cursor_answers": probe.get("linux_terminal_cursor_answers"),
        "normal_exit": probe.get("normal_exit"), "rounds": rounds,
    }

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", action="append", required=True, help="RUN,JOB,ARTIFACT,SHA256,ZIP")
    p.add_argument("--out", type=Path, required=True)
    a=p.parse_args()
    receipts=[evidence(item) for item in a.input]
    p_target = a.out
    p_target.write_text(json.dumps({"warning":"Evidence only. Does not approve Steam distribution or a release; absent observations do not prove absent production behavior.", "receipts":receipts}, ensure_ascii=True, indent=2, sort_keys=True)+"\n", encoding="utf-8")
if __name__=="__main__": main()
