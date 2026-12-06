import json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"/"kubek_cn_audit"
j=json.loads((BASE/"KUBEK_TRANSLATION_CONTEXT_V1.json").read_text(encoding="utf-8"))
out=BASE/"missing_groups";out.mkdir(exist_ok=True)
for group,rows in j["missing_groups"].items():
    (out/(group+".json")).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
print({k:len(v) for k,v in j["missing_groups"].items()})
