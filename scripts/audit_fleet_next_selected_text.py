#!/usr/bin/env python3
import argparse,datetime,json,pathlib,re,xml.etree.ElementTree as ET
from audit_sub_visible_text import collect_cn_keys,read_sub,classify

def lua_unescape(s):
    return s.replace(r'\"','"').replace(r"\\","\\")

def runtime_label_map(path):
    maps={};current=None
    for raw in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        m=re.match(r'^\s{4}\["((?:\\.|[^"])*)"\]\s*=\s*\{\s*$',raw)
        if m:
            current=lua_unescape(m.group(1));maps.setdefault(current,{})
            continue
        if current and re.match(r'^\s{4}\},?\s*$',raw):
            current=None;continue
        if current:
            m=re.match(r'^\s{8}\["((?:\\.|[^"])*)"\]\s*=\s*"((?:\\.|[^"])*)"',raw)
            if m: maps[current][lua_unescape(m.group(1))]=lua_unescape(m.group(2))
    return maps

def root_name(root):
    return (root.attrib.get("name") or root.attrib.get("Name") or "").strip()

def description_needs_translation(text):
    state=classify(text)
    if state=="ENGLISH_ONLY":
        return True
    if state!="MIXED":
        return False
    cjk=len(re.findall(r"[\u3400-\u9fff]",text))
    latin=len(re.findall(r"[A-Za-z]",text))
    # Chinese-dominant descriptions may contain author/model tokens such as ICU or Hamster0.
    # Keep blocking genuinely English-heavy mixed descriptions.
    return not (cjk>=20 and cjk>=latin*2)

def parse_selected(steam_root,ids,wanted):
    found={};parse_errors=[]
    for wid in ids:
        mod=steam_root/wid
        if not mod.exists():continue
        for p in mod.rglob("*.sub"):
            try:r=ET.fromstring(read_sub(p))
            except Exception as e:
                parse_errors.append({"workshop_id":wid,"file":str(p.relative_to(mod)),"error":repr(e)});continue
            name=root_name(r)
            if name in wanted:
                if name in found:
                    found[name]["duplicates"].append({"workshop_id":wid,"file":str(p.relative_to(mod))})
                else:
                    found[name]={"workshop_id":wid,"file":str(p.relative_to(mod)).replace("\\","/"),"root":r,"duplicates":[]}
    return found,parse_errors

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--steam-root",type=pathlib.Path,required=True)
    ap.add_argument("--spec",type=pathlib.Path,required=True)
    ap.add_argument("--runtime-lua",type=pathlib.Path,required=True)
    ap.add_argument("--localization-root",type=pathlib.Path,action="append",default=[])
    ap.add_argument("--out",type=pathlib.Path,required=True)
    a=ap.parse_args()
    spec=json.loads(a.spec.read_text(encoding="utf-8"))
    wanted=list(spec["vessels"])
    ids=[x["id"] for x in spec["additions"]]
    if "2852411866" not in ids:ids.append("2852411866")
    cn_keys,cn_files=collect_cn_keys(a.localization_root)
    runtime=runtime_label_map(a.runtime_lua)
    allow_cfg=spec.get("visible_text_allowlist",{})
    found,parse_errors=parse_selected(a.steam_root,ids,set(wanted))
    records=[];by_sub={};missing_subs=[]
    for sub in wanted:
        rec={"submarine":sub,"found":sub in found,"workshop_id":None,"file":None,"description_blockers":[],
             "itemlabel_blockers":[],"runtime_covered":[],"cn_key_resolved":[],"allowed_literals":[],"duplicates":[]}
        if sub not in found:
            missing_subs.append(sub);by_sub[sub]=rec;continue
        f=found[sub];r=f["root"];rec["workshop_id"]=f["workshop_id"];rec["file"]=f["file"];rec["duplicates"]=f["duplicates"]
        desc=(r.attrib.get("description") or r.attrib.get("Description") or "").strip()
        if desc and description_needs_translation(desc):
            rec["description_blockers"].append(desc)
        for e in r.iter():
            if str(e.tag).split("}")[-1].lower()!="itemlabel":continue
            text=(e.attrib.get("Text") or e.attrib.get("text") or "").strip()
            if not text or classify(text) not in {"ENGLISH_ONLY","MIXED"}:continue
            ignore=str(e.attrib.get("IgnoreLocalization",e.attrib.get("ignorelocalization","false"))).lower()=="true"
            if not ignore and text in cn_keys:
                rec["cn_key_resolved"].append({"source":text,"cn":cn_keys[text]["sample"]});continue
            if text in runtime.get(sub,{}):
                rec["runtime_covered"].append({"source":text,"replacement":runtime[sub][text]});continue
            allowed={x.get("text"):x.get("reason","explicit allowlist") for x in allow_cfg.get(sub,{}).get("itemlabel",[]) if isinstance(x,dict)}
            if text in allowed:
                rec["allowed_literals"].append({"text":text,"reason":allowed[text]});continue
            rec["itemlabel_blockers"].append({"text":text,"ignore_localization":ignore})
        rec["pass"]=not rec["description_blockers"] and not rec["itemlabel_blockers"] and not rec["duplicates"]
        by_sub[sub]=rec;records.append(rec)
    report={"schema":1,"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "spec":str(a.spec),"selected_count":len(wanted),"cn_localization_key_count":len(cn_keys),"cn_localization_files":cn_files,
            "runtime_mapping_counts":{k:len(v) for k,v in runtime.items()},
            "missing_submarines":missing_subs,"parse_errors":parse_errors,"results":[by_sub[x] for x in wanted]}
    report["pass"]=not missing_subs and not parse_errors and all(x.get("pass",False) for x in report["results"])
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"pass":report["pass"],"selected":len(wanted),"missing":missing_subs,
                      "results":[{"submarine":x["submarine"],"found":x["found"],"description_blockers":len(x["description_blockers"]),
                                  "itemlabel_blockers":len(x["itemlabel_blockers"]),"runtime_covered":len(x["runtime_covered"]),
                                  "cn_key_resolved":len(x["cn_key_resolved"]),"duplicates":len(x["duplicates"])} for x in report["results"]]},ensure_ascii=False,indent=2))
    raise SystemExit(0 if report["pass"] else 2)
if __name__=="__main__":main()
