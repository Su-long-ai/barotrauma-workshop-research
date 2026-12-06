import pathlib,re,json,datetime

BASE=pathlib.Path(__file__).resolve().parents[1]/"projects"/"latest_unrestricted_cn_2026-12-07"
SRC=BASE/"server_runtime_optional_matrix"
KEYS=["NEUTRAL","KUBEK","NTCS","REAL_SONAR","EK_REMASTERED","VWO","BAROVERHAUL","COL"]

def classify(lines):
    material=[]
    benign=[]
    for i,line in enumerate(lines):
        low=line.lower()
        is_benign=(
            "couldn't load xml document \"serversettings.xml\"" in low
            or ("directorynotfoundexception" in low and "serversettings.xml" in "\n".join(lines[max(0,i-8):i+2]).lower())
            or "dlopen failed trying to load:" in low
            or "steamnetworkingutils004 before steamapi_init succeeded" in low
        )
        is_material=(
            "moonsharp.interpreter.netruntimeexception" in low
            or ("directorynotfoundexception" in low and "serversettings.xml" not in "\n".join(lines[max(0,i-8):i+2]).lower())
            or re.search(r"^\[sv\].*exception",line,re.I)
            or re.search(r"^\[sv\]\s+username .*exception",line,re.I)
            or "assembly compilation failed" in low
            or "plugin failed" in low
            or "unhandled exception" in low
            or "fatal error" in low
            or "failed to load content" in low
            or "could not load content" in low
        )
        if is_material and not is_benign:
            material.append(line)
        elif is_benign:
            benign.append(line)
    return material,benign

old=json.loads((SRC/"RESULT.json").read_text(encoding="utf-8"))
out={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"source":"RESULT.json + saved *_TAIL.txt","profiles":{}}
for key in KEYS:
    lines=(SRC/f"{key}_TAIL.txt").read_text(encoding="utf-8",errors="ignore").splitlines()
    material,benign=classify(lines)
    oldrec=old["profiles"][key]
    rec={
      "server_started":oldrec["server_started"],
      "runtime_rc":oldrec["runtime_rc"],
      "material_error_count":len(material),
      "material_errors":material,
      "benign_environment_error_count":len(benign),
      "pass":bool(oldrec["server_started"] and not material),
      "notes":[]
    }
    if key=="KUBEK" and material:
        rec["notes"].append("Kubek 3.5 Lua initialization hits a Linux dedicated-server user-data path DirectoryNotFoundException; Windows runtime remains unproven.")
    out["profiles"][key]=rec
out["pass"]=all(x["pass"] for x in out["profiles"].values())
(SRC/"RESULT_REVIEWED_V2.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(out,ensure_ascii=False,indent=2))
