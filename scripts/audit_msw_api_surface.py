import pathlib,re,json,hashlib,sys,datetime
root=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2]);out.parent.mkdir(parents=True,exist_ok=True)
report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"files":[],"hooks":[],"harmony_targets":[],"identifiers":[],"keywords":{},"assignment_targets":{},"member_calls":{}}
kw=["sell","sale","wreck","recover","recovery","dock","transition","level","hook","client","server","position","move","reward","money","experience","zone"]
for p in sorted(x for x in root.rglob("*") if x.is_file()):
    raw=p.read_bytes()
    rec={"path":str(p.relative_to(root)).replace("\\","/"),"size":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
    if p.suffix.lower() in [".lua",".cs"]:
        text=raw.decode("utf-8",errors="replace")
        rec["language"]=p.suffix.lower()[1:]
        if p.suffix.lower()==".lua":
            for m in re.finditer(r'Hook\.Add\s*\(\s*["\']([^"\']+)["\']\s*,\s*["\']([^"\']+)["\']',text):
                report["hooks"].append({"file":rec["path"],"event":m.group(1),"id":m.group(2)})
            for m in re.finditer(r'\b(?:local\s+)?function\s+([A-Za-z_][A-Za-z0-9_\.:]*)',text):
                name=m.group(1)
                if any(k in name.lower() for k in kw):
                    report["identifiers"].append({"file":rec["path"],"kind":"lua_function","name":name})
        else:
            for m in re.finditer(r'\[\s*HarmonyPatch\s*\(\s*typeof\(([^)]+)\)\s*,\s*["\']([^"\']+)["\']',text):
                report["harmony_targets"].append({"file":rec["path"],"type":m.group(1).strip(),"method":m.group(2)})
            for m in re.finditer(r'\b(?:public|private|internal|protected)\s+(?:static\s+)?(?:[\w<>,\[\]\?\.]+\s+)+([A-Za-z_][A-Za-z0-9_]*)\s*\(',text):
                name=m.group(1)
                if any(k in name.lower() for k in kw):
                    report["identifiers"].append({"file":rec["path"],"kind":"cs_method","name":name})
        low=text.lower()
        report["keywords"][rec["path"]]={k:low.count(k) for k in kw if low.count(k)}
        assigns=sorted(set(m.group(1) for m in re.finditer(r'\.([A-Za-z_][A-Za-z0-9_]*)\s*=',text)))
        calls=sorted(set(m.group(1) for m in re.finditer(r'\.([A-Za-z_][A-Za-z0-9_]*)\s*\(',text)))
        if assigns: report["assignment_targets"][rec["path"]]=assigns
        if calls: report["member_calls"][rec["path"]]=calls
    report["files"].append(rec)
report["summary"]={
  "file_count":len(report["files"]),
  "lua_files":sum(x.get("language")=="lua" for x in report["files"]),
  "cs_files":sum(x.get("language")=="cs" for x in report["files"]),
  "hook_count":len(report["hooks"]),
  "harmony_target_count":len(report["harmony_targets"]),
  "interesting_identifier_count":len(report["identifiers"]),
  "assignment_target_count":sum(len(v) for v in report["assignment_targets"].values()),
  "member_call_count":sum(len(v) for v in report["member_calls"].values())
}
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"summary":report["summary"],"hooks":report["hooks"],"harmony_targets":report["harmony_targets"],"identifiers":report["identifiers"]},ensure_ascii=True,indent=2))
