import pathlib,sys,re,json,difflib,datetime,hashlib,shutil

ROOT_ID="3822006749"; PATCH_ID="3847136078"; APPID="602960"
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
sr=steamlib/"steamapps"/"workshop"/"content"/APPID
rootdir=sr/ROOT_ID; patchdir=sr/PATCH_ID
repo=pathlib.Path(__file__).resolve().parents[1]
base=repo/"projects"/"latest_unrestricted_cn_2026-12-07"
work=base/"kubek_current_overlay"
work.mkdir(parents=True,exist_ok=True)
generated=work/"generated"
if generated.exists():shutil.rmtree(generated)
generated.mkdir(parents=True)

# Parse redirect map from the translation patch's Autorun.
autoruns=list(patchdir.rglob("KubekZh.lua"))
if not autoruns: raise SystemExit("translation Autorun not found")
atxt=autoruns[0].read_text(encoding="utf-8",errors="ignore")
pairs=re.findall(r'\["([^"]+)"\]\s*=\s*"([^"]+)"',atxt)
if not pairs: raise SystemExit("redirect map empty")

str_re=re.compile(r'(["\'])(?:\\.|(?!\1).)*?\1')
han_re=re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
ascii_word=re.compile(r"[A-Za-z]{2,}")

def module_path(base,name):
    p=base/("Lua/"+name.replace(".","/")+".lua")
    if p.exists():return p
    # Translation package sometimes flattens Client/Server module names; fall back to basename.
    bn=name.split(".")[-1].lower()+".lua"
    ms=[x for x in base.rglob("*.lua") if x.name.lower()==bn]
    return ms[0] if len(ms)==1 else None

def literals(line):
    out=[]
    for m in str_re.finditer(line):
        raw=m.group(0);q=raw[0];content=raw[1:-1]
        out.append((m.start(),m.end(),q,content))
    return out

def skeleton(line):
    # Keep code shape; normalize only string contents and whitespace.
    s=str_re.sub(lambda m:m.group(0)[0]+"<STR>"+m.group(0)[-1],line)
    s=re.sub(r"\s+"," ",s.strip())
    return s

def replace_line(cur,oldzh):
    cl=literals(cur);zl=literals(oldzh)
    if len(cl)!=len(zl):return cur,[]
    repl=[];parts=[];pos=0
    for c,z in zip(cl,zl):
        cs,ce,cq,cv=c;zs,ze,zq,zv=z
        parts.append(cur[pos:cs])
        # Only port an actual Chinese translation over an English-ish current literal.
        if han_re.search(zv) and ascii_word.search(cv) and cv!=zv:
            # Preserve current quote style and escape that quote in translated content.
            nv=zv.replace("\\","\\\\").replace(cq,"\\"+cq)
            parts.append(cq+nv+cq)
            repl.append({"english":cv,"chinese":zv})
        else:
            parts.append(cur[cs:ce])
        pos=ce
    parts.append(cur[pos:])
    return "".join(parts),repl

report={"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "root_id":ROOT_ID,"translation_source_id":PATCH_ID,"modules":[]}
all_replacements=[]
for original,translated in pairs:
    rp=module_path(rootdir,original);zp=module_path(patchdir,translated)
    rec={"original_module":original,"translated_module":translated,
         "root_path":str(rp.relative_to(rootdir)).replace("\\","/") if rp else "",
         "translation_path":str(zp.relative_to(patchdir)).replace("\\","/") if zp else "",
         "status":"","aligned_lines":0,"replacement_count":0,"replacements":[]}
    if not rp or not zp:
        rec["status"]="missing_source";report["modules"].append(rec);continue
    rlines=rp.read_text(encoding="utf-8",errors="ignore").splitlines()
    zlines=zp.read_text(encoding="utf-8",errors="ignore").splitlines()
    rs=[skeleton(x) for x in rlines];zs=[skeleton(x) for x in zlines]
    sm=difflib.SequenceMatcher(a=rs,b=zs,autojunk=False)
    out_lines=list(rlines);changed=[]
    for block in sm.get_matching_blocks():
        for off in range(block.size):
            i=block.a+off;j=block.b+off
            nl,repl=replace_line(rlines[i],zlines[j])
            if repl:
                out_lines[i]=nl
                rec["aligned_lines"]+=1
                for x in repl:
                    x={**x,"root_line":i+1,"translation_line":j+1}
                    rec["replacements"].append(x);changed.append(x)
    rec["replacement_count"]=len(changed)
    if changed:
        op=generated/pathlib.PurePosixPath(rec["root_path"])
        op.parent.mkdir(parents=True,exist_ok=True)
        op.write_text("\n".join(out_lines)+"\n",encoding="utf-8")
        # Verify only strings changed: skeleton per line must be identical to current root.
        genlines=op.read_text(encoding="utf-8",errors="ignore").splitlines()
        rec["skeleton_identical_to_current"]=(len(genlines)==len(rlines) and all(skeleton(a)==skeleton(b) for a,b in zip(rlines,genlines)))
        rec["current_sha256"]=hashlib.sha256(rp.read_bytes()).hexdigest()
        rec["generated_sha256"]=hashlib.sha256(op.read_bytes()).hexdigest()
        rec["status"]="generated"
    else:
        rec["skeleton_identical_to_current"]=True
        rec["status"]="no_portable_strings"
    report["modules"].append(rec)
    all_replacements.extend([{"module":original,**x} for x in changed])

# Human-review shortlist of current hardcoded strings still left in generated current modules.
visible_markers=re.compile(r"(AddTextBlock|AddButton|GUI\.MessageBox|ToolTip|Tooltip|title|tip|label|choices|showPrompt|showStatus|MessageBox)",re.I)
remaining=[]
for rec in report["modules"]:
    if rec["status"]!="generated":continue
    gp=generated/pathlib.PurePosixPath(rec["root_path"])
    for i,line in enumerate(gp.read_text(encoding="utf-8",errors="ignore").splitlines(),1):
        if not visible_markers.search(line):continue
        for _,_,_,v in literals(line):
            if ascii_word.search(v) and not han_re.search(v) and len(v)>=3:
                if re.fullmatch(r"[A-Za-z0-9_.:/\\{}\[\](),+*?!<>=\-]+",v):continue
                remaining.append({"module":rec["original_module"],"path":rec["root_path"],"line":i,"text":v,"excerpt":line.strip()[:500]})

report["total_redirect_modules"]=len(pairs)
report["generated_modules"]=sum(x["status"]=="generated" for x in report["modules"])
report["portable_translation_count"]=len(all_replacements)
report["all_generated_skeletons_identical"]=all(x.get("skeleton_identical_to_current",True) for x in report["modules"])
report["remaining_visible_candidates"]=remaining
report["remaining_visible_candidate_count"]=len(remaining)
(work/"KUBEK_CURRENT_OVERLAY_BUILD_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")

# Do NOT commit generated third-party module copies. Emit only patch hunks as a compact reproducible translation map.
mapping={}
for x in all_replacements:
    mapping.setdefault(x["module"],[]).append({"english":x["english"],"chinese":x["chinese"]})
(work/"KUBEK_CURRENT_OVERLAY_STRING_MAP_V1.json").write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding="utf-8")

print(json.dumps({
 "redirect_modules":report["total_redirect_modules"],
 "generated_modules":report["generated_modules"],
 "portable_translation_count":report["portable_translation_count"],
 "all_generated_skeletons_identical":report["all_generated_skeletons_identical"],
 "remaining_visible_candidate_count":report["remaining_visible_candidate_count"],
 "module_counts":{x["original_module"]:x["replacement_count"] for x in report["modules"]},
 "remaining_visible_candidates":remaining[:250]
},ensure_ascii=False,indent=2))
