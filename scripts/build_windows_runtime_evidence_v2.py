import json,pathlib,datetime

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
PROFILES=["NEUTRAL","KUBEK","NTCS","REAL_SONAR","TACTICAL_SONAR","EK_REMASTERED","VWO","BAROVERHAUL","COL"]

def load(p):
    p=BASE/p
    if not p.exists(): return None
    try:return json.loads(p.read_text(encoding="utf-8-sig"))
    except Exception:return None

matrix=load("windows_runtime_matrix_v1/RESULT.json") or {}
kubek=load("kubek_windows_server_probe/RESULT.json")
target_dir=BASE/"windows_runtime_targeted_v1"

out={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"profiles":{}}
for key in PROFILES:
    evidence=[]
    m=(matrix.get("profiles") or {}).get(key)
    if m:
        evidence.append({"source":"windows_runtime_matrix_v1","pass":bool(m.get("pass")),"server_started":bool(m.get("server_started")),"material_errors":m.get("material_errors",[]),"state":m.get("state","")})
    if key=="KUBEK" and kubek:
        evidence.append({"source":"kubek_windows_server_probe","pass":bool(kubek.get("pass")),"server_started":bool(kubek.get("serverStarted")),"material_errors":kubek.get("materialErrors",[])})
    p=target_dir/f"{key}.json"
    if p.exists():
        try:t=json.loads(p.read_text(encoding="utf-8-sig"))
        except Exception:t=None
        if t:
            evidence.append({"source":"windows_runtime_targeted_v1","pass":bool(t.get("pass")),"server_started":bool(t.get("server_started")),"material_errors":t.get("material_errors",[]),"state":t.get("state","")})
    passing=[e for e in evidence if e["pass"] and e["server_started"] and not e["material_errors"]]
    out["profiles"][key]={"pass":bool(passing),"passing_sources":[e["source"] for e in passing],"evidence":evidence}
out["pass"]=all(v["pass"] for v in out["profiles"].values())
out["failed_profiles"]=[k for k,v in out["profiles"].items() if not v["pass"]]
dst=BASE/"windows_runtime_evidence"
dst.mkdir(parents=True,exist_ok=True)
(dst/"WINDOWS_RUNTIME_EVIDENCE_V2.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(out,ensure_ascii=False,indent=2))
