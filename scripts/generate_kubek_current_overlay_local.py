import argparse, pathlib, json, re, shutil, hashlib, xml.etree.ElementTree as ET

REPO=pathlib.Path(__file__).resolve().parents[1]
BASE=REPO/"projects"/"latest_unrestricted_cn_2026-12-07"
REPORT=BASE/"kubek_current_overlay"/"KUBEK_CURRENT_OVERLAY_BUILD_V1.json"

EXPECTED_ROOT_ID="3822006749"
EXPECTED_MODVERSION="3.5.0"
EXPECTED_GAMEVERSION="1.15.34.1"
PACKAGE_NAME="QYZ Kubek CN Current UI Overlay 3.5.0"

STR_RE=re.compile(r'(["\'])(?:\\.|(?!\1).)*?\1')

def parse_filelist(root):
    tr=ET.parse(root/"filelist.xml"); r=tr.getroot()
    return {
      "name":r.attrib.get("name",""),
      "modversion":r.attrib.get("modversion",""),
      "gameversion":r.attrib.get("gameversion",""),
      "steamworkshopid":r.attrib.get("steamworkshopid",""),
    }

def skeleton(line):
    s=STR_RE.sub(lambda m:m.group(0)[0]+"<STR>"+m.group(0)[-1],line)
    return re.sub(r"\s+"," ",s.strip())

def literal_records(line):
    out=[]
    for m in STR_RE.finditer(line):
        raw=m.group(0); q=raw[0]
        out.append({"start":m.start(),"end":m.end(),"quote":q,"content":raw[1:-1]})
    return out

def encode_content(s,q):
    return s.replace("\\","\\\\").replace(q,"\\"+q).replace("\n","\\n").replace("\r","\\r")

def patch_line(line,repls,module,line_no):
    lits=literal_records(line)
    used=set(); spans=[]
    for rec in repls:
        en=rec["english"];zh=rec["chinese"]
        matches=[i for i,x in enumerate(lits) if i not in used and x["content"]==en]
        if not matches:
            raise RuntimeError(f"{module}:{line_no}: expected literal {en!r} not found at audited line")
        i=matches[0];used.add(i);x=lits[i]
        spans.append((x["start"],x["end"],x["quote"]+encode_content(zh,x["quote"])+x["quote"]))
    for s,e,r in sorted(spans,reverse=True):
        line=line[:s]+r+line[e:]
    return line

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("kubek_workshop_dir",type=pathlib.Path)
    ap.add_argument("localmods_dir",type=pathlib.Path)
    ap.add_argument("--force-output-replace",action="store_true")
    args=ap.parse_args()
    root=args.kubek_workshop_dir.resolve()
    out=(args.localmods_dir/PACKAGE_NAME).resolve()

    meta=parse_filelist(root)
    if meta["steamworkshopid"] and meta["steamworkshopid"]!=EXPECTED_ROOT_ID:
        raise SystemExit(f"Wrong Workshop root: {meta}")
    if meta["modversion"]!=EXPECTED_MODVERSION or meta["gameversion"]!=EXPECTED_GAMEVERSION:
        raise SystemExit(f"Refusing overlay: audited {EXPECTED_MODVERSION}/{EXPECTED_GAMEVERSION}, found {meta}")

    report=json.loads(REPORT.read_text(encoding="utf-8"))
    modules=[x for x in report["modules"] if x.get("status")=="generated" and x.get("replacement_count",0)>0]

    if out.exists():
        if not args.force_output_replace:
            raise SystemExit(f"Output exists: {out}; back it up or use --force-output-replace")
        shutil.rmtree(out)
    (out/"Lua"/"Autorun").mkdir(parents=True)
    (out/"Lua"/"QYZKubekCurrent").mkdir(parents=True)

    redirects={}; audit={"root":meta,"package":PACKAGE_NAME,"modules":{}}
    for rec in modules:
        module=rec["original_module"]
        rp=root/pathlib.PurePosixPath(rec["root_path"])
        if not rp.exists(): raise SystemExit(f"{module}: current source missing: {rp}")
        raw=rp.read_bytes()
        sha=hashlib.sha256(raw).hexdigest()
        if sha!=rec.get("current_sha256"):
            raise SystemExit(f"{module}: source SHA changed ({sha} != audited {rec.get('current_sha256')}); re-audit first")
        source=raw.decode("utf-8")
        lines=source.splitlines()

        grouped={}
        for x in rec["replacements"]:
            grouped.setdefault(int(x["root_line"]),[]).append(x)
        for line_no,repls in grouped.items():
            idx=line_no-1
            if idx<0 or idx>=len(lines):
                raise SystemExit(f"{module}: audited line {line_no} out of range")
            before=lines[idx]
            after=patch_line(before,repls,module,line_no)
            if skeleton(before)!=skeleton(after):
                raise SystemExit(f"{module}:{line_no}: non-string code skeleton changed")
            lines[idx]=after

        translated="\n".join(lines)+"\n"
        if "\n".join(skeleton(x) for x in source.splitlines()) != "\n".join(skeleton(x) for x in translated.splitlines()):
            raise SystemExit(f"{module}: module skeleton changed")

        rel=module[len("SBAI."):].replace(".","/")+".lua"
        gp=out/"Lua"/"QYZKubekCurrent"/pathlib.PurePosixPath(rel)
        gp.parent.mkdir(parents=True,exist_ok=True)
        gp.write_text(translated,encoding="utf-8",newline="\n")
        redirect="QYZKubekCurrent."+module[len("SBAI."):]
        redirects[module]=redirect
        audit["modules"][module]={
          "root_path":rec["root_path"],
          "output":str(gp.relative_to(out)).replace("\\","/"),
          "replacement_count":rec["replacement_count"],
          "source_sha256":sha,
          "output_sha256":hashlib.sha256(translated.encode()).hexdigest(),
          "skeleton_identical":True,
        }

    def q(s): return '"'+s.replace("\\","\\\\").replace('"','\\"')+'"'
    red=["local REDIRECT = {"]
    for k in sorted(redirects): red.append(f"  [{q(k)}] = {q(redirects[k])},")
    red += [
      "}",
      "if _G.__QYZ_KUBEK_CURRENT_ZH_PATCHED == true then return end",
      "local realRequire = require",
      "if type(realRequire) ~= \"function\" then return end",
      "local function patched(name)",
      "  if type(name) == \"string\" and REDIRECT[name] ~= nil then",
      "    local ok, mod = pcall(realRequire, REDIRECT[name])",
      "    if ok and mod ~= nil then return mod end",
      "    print(\"[QYZ Kubek CN] current translated module failed; fallback: \"..tostring(name)..\" / \"..tostring(mod))",
      "  end",
      "  return realRequire(name)",
      "end",
      "require = patched",
      "_G.__QYZ_KUBEK_CURRENT_ZH_PATCHED = true",
      "print(\"[QYZ Kubek CN] current-source UI overlay active\")",
    ]
    (out/"Lua"/"Autorun"/"QYZKubekCurrentZh.lua").write_text("\n".join(red)+"\n",encoding="utf-8")

    filelist=f'''<?xml version="1.0" encoding="utf-8"?>
<contentpackage name="{PACKAGE_NAME}" modversion="1.0.0" corepackage="False" gameversion="1.15.34.1">
  <Dependency identifier="kubekai" names="Advanced AI - Smarter Bots (AI Mining Order)" ids="3822006749" SteamAppIds="" isoptional="False" order="Above" />
  <Dependency identifier="luacs" names="LuaCsForBarotrauma" ids="2559634234" SteamAppIds="" isoptional="False" order="Above" />
  <Lua file="%ModDir%/Lua/Autorun/QYZKubekCurrentZh.lua" />
</contentpackage>
'''
    (out/"filelist.xml").write_text(filelist,encoding="utf-8")
    audit["redirects"]=redirects
    audit["portable_replacements"]=sum(x["replacement_count"] for x in audit["modules"].values())
    audit["redirected_modules_with_changes"]=len(redirects)
    audit["generated_code_is_current_root_plus_string_only_changes"]=all(x["skeleton_identical"] for x in audit["modules"].values())
    audit["text_package_separate"]="QYZ Kubek CN Full 3.5.0"
    (out/"GENERATION_AUDIT.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"output":str(out),"modules":len(redirects),"replacements":audit["portable_replacements"],"pass":True},ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
