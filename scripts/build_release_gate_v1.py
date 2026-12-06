import json,pathlib,datetime

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"

def load(rel):
    p=BASE/rel
    if not p.exists(): return None
    try:return json.loads(p.read_text(encoding="utf-8-sig"))
    except Exception as e:return {"__parse_error__":repr(e)}

def gate(name,ok,detail,pending=False):
    return {"name":name,"pass":bool(ok) if not pending else False,"pending":bool(pending),"detail":detail}

summary=load("collection/COLLECTION_SUMMARY_V1.json")
live=load("collection/COLLECTION_VALIDATION_V1.json")
deps=load("collection_dependency_audit/COLLECTION_DEPENDENCY_AUDIT_V1.json")
cn=load("local_support/ALL_VALIDATION_V2.json")
profiles=load("profiles/PROFILE_VALIDATION_V3.json")
kubek=load("kubek_windows_server_probe/RESULT.json")
winmatrix=load("windows_runtime_evidence/WINDOWS_RUNTIME_EVIDENCE_V2.json") or load("windows_runtime_matrix_v1/RESULT.json")
snapshot=load("profiles/ACTIVE_WORKSHOP_SNAPSHOT_WINDOWS_V1.json") or load("profiles/ACTIVE_WORKSHOP_SNAPSHOT_V1.json")

g=[]
count=(summary or {}).get("collection_items_total")
g.append(gate("collection_live_validation",
    bool(live and count and live.get("requested")==count and live.get("api_valid")==count and not live.get("invalid_or_missing") and not live.get("duplicate_ids")),
    {"collection_count":count,"requested":(live or {}).get("requested"),"api_valid":(live or {}).get("api_valid"),
     "invalid":(live or {}).get("invalid_or_missing"),"duplicates":(live or {}).get("duplicate_ids")},
    pending=not bool(live and summary)))

dep_fresh=bool(deps and deps.get("collection_count")==count)
g.append(gate("full_required_dependency_closure",
    bool(dep_fresh and deps.get("pass_required_closure") and deps.get("missing_required_count")==0),
    {"audit_collection_count":(deps or {}).get("collection_count"),"current_collection_count":count,
     "missing_required_count":(deps or {}).get("missing_required_count"),"parse_failures":(deps or {}).get("parse_failures")},
    pending=not dep_fresh))

g.append(gate("all_current_cn_local_support",
    bool(cn and cn.get("pass")),
    {"pass":(cn or {}).get("pass"),"cases":{k:v.get("pass") for k,v in (cn or {}).get("cases",{}).items()}},
    pending=cn is None))

g.append(gate("active_profile_static_validation",
    bool(profiles and profiles.get("pass")),
    {"pass":(profiles or {}).get("pass")},
    pending=profiles is None))

g.append(gate("kubek_windows_runtime",
    bool(kubek and kubek.get("pass") and kubek.get("serverStarted") and not kubek.get("materialErrors")),
    {"pass":(kubek or {}).get("pass"),"serverStarted":(kubek or {}).get("serverStarted"),
     "materialErrors":(kubek or {}).get("materialErrors")},
    pending=kubek is None))

g.append(gate("windows_server_profile_matrix",
    bool(winmatrix and winmatrix.get("pass")),
    {"pass":(winmatrix or {}).get("pass"),
     "profiles":{k:v.get("pass") for k,v in (winmatrix or {}).get("profiles",{}).items()}},
    pending=winmatrix is None))

snap_ok=bool(snapshot and snapshot.get("fingerprinted")==snapshot.get("unique_workshop_ids") and not snapshot.get("missing"))
g.append(gate("active_workshop_behavior_snapshot",
    snap_ok,
    {"unique_workshop_ids":(snapshot or {}).get("unique_workshop_ids"),
     "fingerprinted":(snapshot or {}).get("fingerprinted"),"missing":(snapshot or {}).get("missing")},
    pending=snapshot is None))

cloud_pass=all(x["pass"] and not x["pending"] for x in g)
pending=[x["name"] for x in g if x["pending"]]
failed=[x["name"] for x in g if not x["pass"] and not x["pending"]]

out={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "target_game_version":"1.15.34.1",
 "collection_count":count,
 "gates":g,
 "cloud_release_candidate":cloud_pass,
 "ready_for_local_client_smoke":cloud_pass,
 "pending_cloud_gates":pending,
 "failed_cloud_gates":failed,
 "client_gates":{
   "windows_client_launch":"PENDING_LOCAL",
   "home_and_harbor_enabled_runtime":"PENDING_LOCAL",
   "new_campaign_generation":"PENDING_LOCAL",
   "visual_chinese_layout":"PENDING_LOCAL",
   "client_only_mod_rendering":"PENDING_LOCAL",
   "performance_on_target_laptop":"PENDING_LOCAL"
 }
}
(BASE/"RELEASE_GATE_V1.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(out,ensure_ascii=False,indent=2))
