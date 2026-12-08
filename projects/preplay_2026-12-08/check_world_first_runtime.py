"""Bind the world pack's own string/Lua checks to the actual two-process runtime artifact."""
import hashlib
import json
from pathlib import Path
from sys import argv

ROOT = Path(__file__).resolve().parents[2]
CANDIDATE = ROOT / "projects/preplay_2026-12-08/CANDIDATE_WORLD.json"
MARKERS = {"ADV": "[QYZ ADV CN] runtime support loaded",
           "New Wrecks": "[QYZ New Wrecks CN] runtime support loaded"}

def main(folder):
    raw = (folder / "server.json").read_bytes()
    test = json.loads(raw)
    observed_file = Path(test["profile_path"]).name
    allowed = {"QYZ_ONE_CLICK_PREPLAY_WORLD_NO_BT_V1.xml": CANDIDATE.with_name("CANDIDATE_WORLD_NO_BT.json"),
               "QYZ_ONE_CLICK_PREPLAY_WORLD_V1.xml": CANDIDATE}
    source = json.loads(allowed[observed_file].read_bytes())
    if test["profile_file_sha256"] != source["target_digest"]:
        raise ValueError("Windows proof is for another exact profile")
    dependencies = test["filelist_dependency_checks"]
    if test.get("status") != "PASS" or not dependencies or not all(x["pass"] for x in dependencies):
        raise ValueError("Windows campaign or live filelist dependency gate did not pass")
    got = [r.get("workshop_id") or r["profile_name"] for r in test["normalized_load_order"]]
    if got != source["profile_order"][1:]:
        raise ValueError("materialized profile order differs")
    report = {"schema": 1, "checked_out_sha": test["checked_out_sha"], "profile_file_sha256": test["profile_file_sha256"],
              "server_json_sha256": hashlib.sha256(raw).hexdigest(), "sandbox": "isolated Windows Dedicated Server",
              "workshop_packages": sum(str(r.get("workshop_id") or "").isdigit() for r in test["normalized_load_order"]),
              "actual_language_scope": "Simplified-Chinese XML presence/coverage and both translation hooks active; no client rendering or gameplay claimed.",
              "world_smoke": "English server console for reliable parsing; random campaign seed is not coverage of all beacons/wrecks.",
              "run_id": test.get("run_id"), "observed_markers": {}, "status": "FAIL"}
    for log in ("server-conpty.log", "server-reload-conpty.log"):
        content = (folder / log).read_text("utf-8")
        report["observed_markers"][log] = {
           mod: {"runtime_support_loaded": marker in content}
           for mod, marker in MARKERS.items()
        }
    good = all(state["runtime_support_loaded"] for parts in report["observed_markers"].values() for state in parts.values())
    report["status"] = "PASS" if good else "FAIL"
    (folder / "world_language_smoke.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", "utf-8")
    if not good:
        raise ValueError("required world localization hook did not initialize in both processes")
    print(json.dumps(report, ensure_ascii=True, indent=2))

if __name__ == "__main__":
    main(Path(argv[1]))
