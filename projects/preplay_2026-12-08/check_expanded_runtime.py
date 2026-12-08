"""Require real lifecycle, exact composition, and relevant server-side plugin receipts."""
from hashlib import sha256
from pathlib import Path
import json
import os
import re
import sys

HERE = Path(__file__).resolve().parent
MARKERS = {
    "LuaCs": r"LuaCs running state entered",
    "T.S.M": r"Instantiating[^\n]{0,150}TSM|Lua/Autorun/tsm_reload\.lua",
    "New Wrecks CN": r"\[QYZ New Wrecks CN\] runtime support loaded",
    "ADV Beacon CN": r"\[QYZ ADV CN\] runtime support loaded",
    "Enhanced Loading server assembly": r"Compiling assembly[^\n]+ContentPackage Enhanced Loading",
    "Kubek AI runtime": r"\[Kubek's Advanced AI\]\s+Log file:"
}
B_MARKERS = {
    "Anti-Rubberband server assembly": r"Compiling assembly[^\n]+ContentPackage Barotrauma Performance & Anti-Rubberband",
    "Bastion code package": r"\bInstantiating Bastion(?:RoundStartSync|PowerDispatch)\b"
}
DOCK = re.compile(r"Creating hulls between docking ports failed",re.I)


def main(out, tier):
    src = json.loads((HERE/f"CANDIDATE_EXPANDED_{tier}.json").read_bytes())
    raw = (out/"server.json").read_bytes()
    r = json.loads(raw)
    order=[x.get("workshop_id") or x["profile_name"] for x in r["normalized_load_order"]]
    common = r.get("status")=="PASS" and r.get("checked_out_sha")==os.environ.get("GITHUB_SHA",r.get("checked_out_sha")) and r["profile_file_sha256"]==src["target_digest"] and order==src["profile_order"][1:]
    deps = r["filelist_dependency_checks"]
    if not deps or not all(x["pass"] for x in deps):
        common=False
    marker_set = MARKERS | (B_MARKERS if tier=="B" else {"Bastion code package":B_MARKERS["Bastion code package"]} if tier=="B0" else {})
    report={"status":"FAIL","scope":"Windows isolated server, client-only display and input untested",
            "tier":tier,"source_profile_sha256":src["target_digest"],
            "server_json_sha256":sha256(raw).hexdigest(),"workshop_active_count":src["workshop"],
            "local_support_count":src["local"],"workshop_subscribe_only":src["subscription_only_not_enabled"],
            "requested_vessel":r.get("requested_submarine"),"same_profile_and_load_order":common,
            "loaded_markers":{},"conditions":[]}
    if r.get("requested_submarine") not in src["test_vessels"]:
        report["conditions"].append("unexpected requested vessel")
    if not common:
        report["conditions"].append("exact profile, source, dependency or materialization mismatch")
    for log,label in (("server-conpty.log","fresh_windows_lifecycle"),("server-reload-conpty.log","reload_windows_lifecycle")):
        rawlog=(out/log).read_text("utf-8",errors="replace")
        row=r[label]
        report["loaded_markers"][label]={k:bool(re.search(regex,rawlog,re.I)) for k,regex in marker_set.items()}
        if not all(report["loaded_markers"][label].values()):
            report["conditions"].append("applicable dedicated server plugin missing marker: "+label)
        if row.get("normal_exit_code")!=0 or row.get("round_sustained_seconds",0)<20 or not row.get("actual_round_submarine_confirmed") or not row.get("requested_submarine_confirmed") or row.get("material_errors"):
            report["conditions"].append("lifecycle, errors or actual vessel mismatch: "+label)
        if tier=="B0" and ("3848036735" in order or re.search(B_MARKERS["Anti-Rubberband server assembly"],rawlog,re.I)):
            report["conditions"].append("anti-rubberband unexpectedly active in its off control")
        if DOCK.search(rawlog):
            report["conditions"].append("docking geometry warning: "+label)
    reload=r.get("reload_windows_lifecycle",{})
    fresh=r.get("fresh_windows_lifecycle",{})
    before = r.get("reloaded_save_input")
    if not before or before not in fresh.get("fresh_campaign_save_receipts",[]) or not reload.get("listed_save_path_and_sha256_match"):
        report["conditions"].append("campaign save identity not verified")
    if not report["conditions"]:
        report["status"]="PASS"
    (out/"expanded-qualified.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n","utf-8")
    print(json.dumps(report,ensure_ascii=True,indent=2))
    return int(report["status"]!="PASS") * 2


if __name__=="__main__":
    sys.exit(main(Path(sys.argv[1]),sys.argv[2]))
