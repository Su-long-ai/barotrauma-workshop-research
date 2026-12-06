import pathlib,sys,re,json,datetime,hashlib
APPID="602960"
ROOT_ID="3822006749";PATCHES=["3828292242","3831027736","3847136078"]
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
sr=steamlib/"steamapps"/"workshop"/"content"/APPID
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"latest_unrestricted_cn_2026-12-07"/"kubek_cn_audit"/"KUBEK_LUA_PATCH_MECHANISMS_V1.json"

def read(p):
    try:return p.read_text(encoding="utf-8",errors="ignore")
    except:return ""
def info(p,base):
    txt=read(p);lines=txt.splitlines()
    return {
      "path":str(p.relative_to(base)).replace("\\","/"),
      "bytes":p.stat().st_size,
      "lines":len(lines),
      "sha256":hashlib.sha256(p.read_bytes()).hexdigest(),
      "requires":sorted(set(re.findall(r'require\s*\(\s*["\']([^"\']+)["\']\s*\)',txt))),
      "hooks":sorted(set(re.findall(r'hook\.Add\s*\(\s*["\']([^"\']+)["\']',txt,re.I))),
      "dofile_loadfile":sorted(set(re.findall(r'(?:dofile|loadfile)\s*\(\s*["\']([^"\']+)["\']',txt,re.I))),
      "assigns_package_loaded":bool(re.search(r'package\.loaded',txt)),
      "debug_getupvalue":bool(re.search(r'debug\.(?:getupvalue|setupvalue|upvaluejoin)',txt)),
      "root_module_refs":sorted(set(re.findall(r'SBAI\.[A-Za-z0-9_./]+',txt)))[:100],
      "textmanager_calls":len(re.findall(r'TextManager\.',txt)),
      "gui_literals":len(re.findall(r'GUI\.',txt)),
      "first_160_lines":"\n".join(lines[:160])
    }

rootbase=sr/ROOT_ID
rootlua={str(p.relative_to(rootbase)).replace("\\","/"):info(p,rootbase) for p in rootbase.rglob("*.lua")}
report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"root_id":ROOT_ID,"patches":{}}
for pid in PATCHES:
    base=sr/pid
    files=[p for p in base.rglob("*.lua")]
    rec={"id":pid,"lua_file_count":len(files),"files":[]}
    for p in files:
        i=info(p,base)
        # Add rough current-root counterpart candidates by basename.
        basename=p.name.lower()
        matches=[rp for rp in rootlua if pathlib.PurePosixPath(rp).name.lower()==basename]
        i["current_root_same_basename"]=matches
        i["current_root_same_basename_info"]=[{"path":m,"lines":rootlua[m]["lines"],"sha256":rootlua[m]["sha256"]} for m in matches]
        rec["files"].append(i)
    report["patches"][pid]=rec
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
# concise console
compact={}
for pid,r in report["patches"].items():
    compact[pid]=[]
    for f in r["files"]:
        compact[pid].append({k:f[k] for k in ("path","lines","requires","hooks","assigns_package_loaded","debug_getupvalue","textmanager_calls","gui_literals","current_root_same_basename_info")})
print(json.dumps(compact,ensure_ascii=False,indent=2))
