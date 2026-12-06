import argparse, pathlib, json, re, shutil, hashlib, xml.etree.ElementTree as ET, sys

REPO=pathlib.Path(__file__).resolve().parents[1]
BASE=REPO/"projects"/"latest_unrestricted_cn_2026-12-07"
REPORT=BASE/"kubek_current_overlay"/"KUBEK_CURRENT_OVERLAY_BUILD_V1.json"
STRING_MAP=BASE/"kubek_current_overlay"/"KUBEK_CURRENT_OVERLAY_STRING_MAP_V1.json"

EXPECTED_ROOT_ID="3822006749"
EXPECTED_MODVERSION="3.5.0"
PACKAGE_NAME="QYZ Kubek CN Current UI Overlay 3.5.0"

def tn(t): return t.split("}")[-1]
def parse_filelist(root):
    p=root/"filelist.xml"
    tr=ET.parse(p); r=tr.getroot()
    return {
      "name":r.attrib.get("name",""),
      "modversion":r.attrib.get("modversion",""),
      "gameversion":r.attrib.get("gameversion",""),
      "steamworkshopid":r.attrib.get("steamworkshopid",""),
    }

def lua_quote(s):
    return '"' + s.replace("\\","\\\\").replace('"','\\"').replace("\n","\\n").replace("\r","\\r") + '"'

def replace_exact_literals(text, pairs, module):
    applied=[]
    missing=[]
    # Replace exact quoted literal content only, preserving quote style.
    for rec in pairs:
        en=rec["english"]; zh=rec["chinese"]
        candidates=[
          ('"', '"' + en.replace("\\","\\\\").replace('"','\\"').replace("\n","\\n") + '"'),
          ("'", "'" + en.replace("\\","\\\\").replace("'","\\'").replace("\n","\\n") + "'"),
        ]
        found=False
        for q,needle in candidates:
            if needle in text:
                replacement=q + zh.replace("\\","\\\\").replace(q,"\\"+q).replace("\n","\\n") + q
                count=text.count(needle)
                if count!=1:
                    raise RuntimeError(f"{module}: expected unique literal {en!r}, found {count}")
                text=text.replace(needle,replacement,1)
                applied.append(en);found=True;break
        if not found: missing.append(en)
    if missing:
        raise RuntimeError(f"{module}: {len(missing)} expected current English literals missing; root changed. First: {missing[:5]}")
    return text,applied

def skeleton(text):
    # Strip string contents but retain line/code shape for a postcondition.
    pat=re.compile(r'(["\'])(?:\\.|(?!\1).)*?\1')
    return "\n".join(re.sub(r"\s+"," ",pat.sub(lambda m:m.group(1)+"<STR>"+m.group(1),line).strip()) for line in text.splitlines())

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
        raise SystemExit(f"Wrong Kubek Workshop root: {meta}")
    if meta["modversion"]!=EXPECTED_MODVERSION:
        raise SystemExit(f"Refusing overlay: expected Kubek {EXPECTED_MODVERSION}, found {meta['modversion']!r}. Re-audit first.")
    if meta["gameversion"]!="1.15.34.1":
        raise SystemExit(f"Refusing overlay: expected gameversion 1.15.34.1, found {meta['gameversion']!r}")

    report=json.loads(REPORT.read_text(encoding="utf-8"))
    mapping=json.loads(STRING_MAP.read_text(encoding="utf-8"))
    modules={x["original_module"]:x for x in report["modules"] if x.get("status")=="generated"}
    if set(mapping)!=set(modules):
        raise SystemExit("String-map/report module mismatch; re-run cloud audit")

    if out.exists():
        if not args.force_output_replace:
            raise SystemExit(f"Output exists: {out}. Pass --force-output-replace only after backing it up.")
        shutil.rmtree(out)
    (out/"Lua"/"Autorun").mkdir(parents=True)
    (out/"Lua"/"QYZKubekCurrent").mkdir(parents=True)

    redirects={}
    audit={"root":meta,"package":PACKAGE_NAME,"modules":{}}
    for module,pairs in mapping.items():
        if not pairs:
            continue
        rec=modules[module]
        rp=root/pathlib.PurePosixPath(rec["root_path"])
        if not rp.exists(): raise SystemExit(f"Current source missing: {rp}")
        source=rp.read_text(encoding="utf-8",errors="strict")
        translated,applied=replace_exact_literals(source,pairs,module)
        if skeleton(source)!=skeleton(translated):
            raise SystemExit(f"Code skeleton changed for {module}; refusing")
        rel=module.replace("SBAI.","").replace(".","/")+".lua"
        gp=out/"Lua"/"QYZKubekCurrent"/pathlib.PurePosixPath(rel)
        gp.parent.mkdir(parents=True,exist_ok=True)
        gp.write_text(translated,encoding="utf-8",newline="\n")
        redirect="QYZKubekCurrent."+module[len("SBAI."):].replace("/",".")
        redirects[module]=redirect
        audit["modules"][module]={
          "root_path":rec["root_path"],"output":str(gp.relative_to(out)).replace("\\","/"),
          "replacement_count":len(applied),
          "source_sha256":hashlib.sha256(source.encode()).hexdigest(),
          "output_sha256":hashlib.sha256(translated.encode()).hexdigest(),
          "skeleton_identical":True,
        }

    red_lines=["local REDIRECT = {"]
    for k in sorted(redirects):
        red_lines.append(f"  [{lua_quote(k)}] = {lua_quote(redirects[k])},")
    red_lines += [
      "}",
      "if _G.__QYZ_KUBEK_CURRENT_ZH_PATCHED == true then return end",
      "local realRequire = require",
      "if type(realRequire) ~= \"function\" then return end",
      "local function patched(name)",
      "  if type(name) == \"string\" and REDIRECT[name] ~= nil then",
      "    local ok, mod = pcall(realRequire, REDIRECT[name])",
      "    if ok and mod ~= nil then return mod end",
      "    print(\"[QYZ Kubek CN] translated current module failed, falling back: \"..tostring(name)..\" / \"..tostring(mod))",
      "  end",
      "  return realRequire(name)",
      "end",
      "require = patched",
      "_G.__QYZ_KUBEK_CURRENT_ZH_PATCHED = true",
      "print(\"[QYZ Kubek CN] current-source string overlay active\")",
    ]
    (out/"Lua"/"Autorun"/"QYZKubekCurrentZh.lua").write_text("\n".join(red_lines)+"\n",encoding="utf-8")

    filelist=f'''<?xml version="1.0" encoding="utf-8"?>
<contentpackage name="{PACKAGE_NAME}" modversion="1.0.0" corepackage="False" gameversion="1.15.34.1">
  <!-- Code-overlay package must initialize before Kubek's own Autorun. This mirrors
       the current 3.3.1 translation's proven redirect ordering. -->
  <Dependency identifier="kubekai" names="Advanced AI - Smarter Bots (AI Mining Order)" ids="3822006749" SteamAppIds="" isoptional="False" order="Above" />
  <Dependency identifier="luacs" names="LuaCsForBarotrauma" ids="2559634234" SteamAppIds="" isoptional="False" order="Above" />
  <Lua file="%ModDir%/Lua/Autorun/QYZKubekCurrentZh.lua" />
</contentpackage>
'''
    (out/"filelist.xml").write_text(filelist,encoding="utf-8")
    audit["redirects"]=redirects
    audit["portable_replacements"]=sum(x["replacement_count"] for x in audit["modules"].values())
    audit["generated_code_is_current_root_plus_string_only_changes"]=all(x["skeleton_identical"] for x in audit["modules"].values())
    audit["text_package_separate"]="QYZ Kubek CN Full 3.5.0"
    audit["redirected_modules_with_changes"]=len(redirects)
    (out/"GENERATION_AUDIT.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"output":str(out),"modules":len(redirects),"replacements":audit["portable_replacements"],"pass":True},ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
