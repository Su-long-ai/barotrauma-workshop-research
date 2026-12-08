#!/usr/bin/env python3
"""Read Git objects, never check out or run code from observed branches."""
import argparse
import csv
import json
import re
import subprocess
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import yaml   # PyYAML==6.0.3; use BaseLoader, so the key 'on' stays a string.


def git(*args):
    return subprocess.check_output(["git", *args], encoding="utf-8").rstrip("\n")


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def refs_now():
    prefix = "refs/remotes/origin/"
    lines = git("for-each-ref", "--format=%(refname) %(objectname) %(symref)", prefix)
    return {line.split()[0][len(prefix):]: line.split()[1] for line in lines.splitlines()
            if len(line.split()) == 2}


@lru_cache(maxsize=None)
def tree(sha):
    records = subprocess.check_output(["git","ls-tree","-r","-z",sha]).split(b"\0")
    result={}
    for record in filter(None,records):
        meta,path=record.split(b"\t",1)
        result[path.decode("utf-8","backslashreplace")]=meta.split()[2].decode("ascii")
    return result


def is_workflow(path):
    return re.fullmatch(r"\.github/workflows/[^/]+\.(?:yaml|yml)", path, re.I) is not None


def stable(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def strings(obj):
    if isinstance(obj, list):
        return obj
    if obj is None:
        return []
    return [obj]


def event_map(data):
    event = data.get("on")
    return event if isinstance(event, dict) else {k: "" for k in strings(event)}


@lru_cache(maxsize=None)
def spec(oid):
    raw = git("cat-file", "blob", oid)
    try:
        data = yaml.load(raw, Loader=yaml.BaseLoader)
        events = event_map(data)
        jobs = data["jobs"]
        if not isinstance(jobs, dict) or not events:
            raise ValueError("missing jobs or triggers")
        runners, exports, checkouts, perms, refs = [], [], [], [], set()
        for job in jobs.values():
            if "runs-on" in job:
                runners.append(job["runs-on"])
            if "permissions" in job:
                perms.append(job["permissions"])
            for step in job.get("steps", []):
                uses, opts = step.get("uses", ""), step.get("with", {})
                if uses.startswith("actions/checkout@"):
                    checkouts.append(opts.get("ref", "(event ref)"))
                if uses.startswith("actions/upload-artifact@"):
                    exports.append({k: opts[k] for k in ("name", "path", "retention-days") if k in opts})
                if isinstance(step.get("run"), str):
                    refs.update(re.findall(r"(?<![\w./])(?:\./)?(scripts/[\w./-]+\.(?:py|ps1|sh|js))\b",step["run"]))
        # Never export full inline commands, token values, env, workflow inputs' defaults or run logs.
        triggers = {}
        for ev, filters in events.items():
            safe = {}
            for k,v in (filters.items() if isinstance(filters, dict) else []):
                if k in ("paths","paths-ignore","branches","branches-ignore","tags","tags-ignore","types","workflows"):
                    safe[k] = v
                elif k in ("inputs","secrets","outputs") and isinstance(v,dict):
                    safe[k] = sorted(v)
            if ev == "schedule" and isinstance(filters,list):
                safe["cron"] = [x["cron"] for x in filters if isinstance(x,dict) and "cron" in x]
            triggers[ev] = safe
        return dict(name=data.get("name",""),events=triggers,jobs=sorted(jobs),runners=runners,
                    permissions=data.get("permissions","inherited"),job_permissions=perms,
                    checkout=checkouts,artifacts=exports,referenced_scripts=sorted(refs),
                    secret_names=sorted(set(re.findall(r"\bsecrets\.([A-Za-z_]\w*)",raw,re.I))),
                    write_indicators=sorted({tag for tag,pattern in {
                        "git push":r"\bgit\s+push\b","gh write":r"\bgh\s+(?:release\s+(?:create|upload)|pr\s+(?:create|merge))",
                        "repo write permission":r"\b(?:contents|actions|pull-requests):\s*write\b"}.items() if re.search(pattern,raw,re.I)}),
                    parse="OK")
    except (yaml.YAMLError,KeyError,ValueError,AttributeError,TypeError) as e:
        mark=getattr(e,"problem_mark",None)
        detail=(":line "+str(mark.line+1)) if mark else ""
        return {"parse":"UNKNOWN: "+type(e).__name__+detail,"name":"","events":{},"referenced_scripts":[]}


# Curated navigation by investigation area, NOT proof that two tests are equivalent.
GROUPS = (
    ("治理", r"govern", "repo-governance.yml"),
    ("Kubek", r"kubek", "kubek_current_cn_revalidate.yml"),
    ("舰队/DLC", r"harbor|fleet|vessel|submarine|dtvn", "integration_fleet_vessels.yml"),
    ("军工", r"^ea_|military|tidebreaker|npcset", "military_crossroute_hardening_v1.yml"),
    ("性能", r"performance|rebound", "performance_source_audit_v1.yml"),
    ("中文", r"cn_|_cn|translation|locali[sz]|language", "localization_closure.yml"),
    ("依赖/冲突", r"dependency|collision|crossroute|compat", "integration_crossroute_content.yml"),
    ("Windows/运行时", r"windows|server|runtime|round|csharp|luacs", "integration_composed_windows_runtime.yml"),
    ("晋级/组合", r"profile|release|modlist|gate", "integration_global_gate.yml"),
    ("发现/清单", r"unrestricted|workshop|enrich|collection|triage", "unrestricted_day_scan.yml"),
)


def candidate(path, current):
    fname = path.rsplit("/",1)[-1]
    for group, pattern, other in GROUPS:
        if re.search(pattern,fname,re.I):
            target=".github/workflows/"+other
            return group, target if target in current else ""
    return "专项/待核", ""


def make_report(refs, roles):
    if any(not re.fullmatch(r"[a-f0-9]{40}", s) for s in refs.values()):
        raise ValueError("inventory requires immutable full SHA inputs")
    if not set(roles.values()) <= set(refs):
        raise ValueError("fetched remotes do not contain the configured authority branches")
    authorities={k:tree(refs[v]) for k,v in roles.items()}
    variants, occurrences, branches={},defaultdict(list),[]
    for name,sha in sorted(refs.items()):
        files=tree(sha); ws={p:b for p,b in files.items() if is_workflow(p)}
        for path,oid in ws.items():
            variants[oid]=spec(oid)
            occurrences[(path,oid)].append(name)
        reach={}
        for key,authority in roles.items():
            only,behind=map(int,git("rev-list","--left-right","--count",sha+"..."+refs[authority]).split())
            dest=authorities[key]
            reach[key]={"unique_commits":only,"behind_commits":behind,
                        "same_path_blobs":sum(dest.get(p)==b for p,b in files.items()),
                        "branch_only_paths":len(files.keys()-dest.keys()),
                        "changed_shared_paths":sum(files[p]!=dest[p] for p in files.keys()&dest.keys())}
        branches.append({"name":name,"head":sha,"files":len(files),"workflow_paths":len(ws),"relation":reach})
    version_rows=[{"path":p,"blob":b,"branches":ns} for (p,b),ns in sorted(occurrences.items())]
    return {"schema":1,"roles":roles,"branches":branches,"workflow_versions":variants,"occurrences":version_rows}


def category(p):
    parts=p.split("/")
    if is_workflow(p): return "workflow"
    if parts[0]=="archive": return "archive"
    if parts[-1].lower() in ("status.md","status.json","state.md","agents.md","readme.md","readme_cn.md"): return "entry"
    if parts[0]=="release": return "delivery"
    if parts[0] in ("scripts","tools"): return "tool"
    if parts[0]=="docs" or parts[0]==".github": return "governance"
    if parts[0]=="global_compat": return "integration"
    if parts[0]=="projects": return "research"
    if parts[0]=="data": return "data"
    return "other"


def emit_catalog(report,out):
    # One row per distinct path/version; files stay in Git.
    found=defaultdict(list)
    for branch in report["branches"]:
        for path,oid in tree(branch["head"]).items():
            found[(path,oid)].append(branch["name"])
    with (out/"catalog.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["path","kind","git_blob","authority_roles","branches"])
        for (p,b),names in sorted(found.items()):
            w.writerow([p,category(p),b,";".join(k for k,v in report["roles"].items() if v in names),";".join(names)])
    return len({p for p,_ in found}),len(found)


def emit(report, out):
    out.mkdir(parents=True, exist_ok=True)
    (out/"inventory.json").write_text(dump(report),encoding="utf-8")
    path_count,version_count=emit_catalog(report,out)
    rows=report["branches"]; roles=report["roles"]; versions=report["workflow_versions"]
    current={r:{i["path"]:i["blob"] for i in report["occurrences"] if n in i["branches"]} for r,n in roles.items()}
    paths=sorted(set.union(*(set(m) for m in current.values())))
    cross=current["release"] | current["integration"]
    header=["workflow","area","main_blob","integration_blob","release_blob","main_events","main_permissions","candidate_only","disposition","reason"]
    with (out/"workflows.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,lineterminator="\n");w.writerow(header)
        for p in paths:
            m,i,r=(current[k].get(p,"") for k in ("main","integration","release"))
            area,hint=candidate(p,cross); sp=versions.get(m,{})
            if not m:
                disp,why="TRACK","现行集成或发布工作流；不涉及旧分支退役"
            elif m and m in (i,r):
                disp,why="KEEP","同路径同 Git blob；执行环境、触发 ref 和输入仍可不同"
            elif i or r:
                disp,why="KEEP","同路径不同内容，不能按名称覆盖"
            elif sp.get("parse")!="OK":
                disp,why="UNKNOWN","定义未能解析；冻结原件"
            else:
                disp,why="KEEP","主线独有定义；保留可复现入口，未证明等价" if hint else "主线独有定义；无已确认现行替代"
            w.writerow([p,area,m,i,r,";".join(sorted(sp.get("events",{}))),stable(sp.get("permissions","")) if m else "",
                        (p if (i or r) and m else hint) if m else "",disp,why])
    lines=["# 全仓库分支与工作流索引","","由 Git 对象生成。实时结果看 [只读巡检](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/workflows/repo-inventory.yml)；这里是冻结的基线，不是在线状态。","",
           f"{len(rows)} 个分支；全仓各分支合并去重有 {len(set(x['path'] for x in report['occurrences']))} 个工作流路径、{len(versions)} 种文件内容。只比文件树，不执行这些工作流。","",
           "| 权威分支 | SHA | 工作流数 |","|---|---|---:|"]
    for role,branch in roles.items():
        b=next(x for x in rows if x["name"]==branch)
        lines.append(f"| {role} | [{b['head'][:12]}](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/{b['head']}) | {len(current[role])} |")
    lines += ["",f"全文件目录覆盖 {path_count} 个不同路径、{version_count} 个路径与内容版本组合。CI 产物 catalog.csv 可按路径、用途、权威角色、分支筛选；文件内容不复制。"]
    bad=[(row["path"],versions[row["blob"]]["parse"],row["branches"]) for row in report["occurrences"] if versions[row["blob"]]["parse"]!="OK"]
    if bad:
        lines += ["","### 未能解析的工作流（保持原样，不属于通过）",""]+[f"- {path}：{reason}；来源 {', '.join(names)}" for path,reason,names in bad]
    lines+=["","[逐工作流保留/候选映射](workflows.csv)覆盖三个权威分支的并集；其他研究分支的每个工作流版本、触发、权限、脚本、产物和引用见 CI 的 inventory.json。候选只供人工核验，不代表等价或允许删除。","",
            "| 分支 | 版本 | 文件 / 工作流 | 哪些权威分支已包含该提交 |","|---|---|---:|---|"]
    for b in rows:
        included=", ".join(k for k in roles if not b["relation"][k]["unique_commits"]) or "无（也可能已 squash / 选择性合入）"
        lines.append(f"| {b['name']} | [{b['head'][:9]}](https://github.com/Su-long-ai/barotrauma-workshop-research/commit/{b['head']}) | {b['files']} / {b['workflow_paths']} | {included} |")
    (out/"INDEX.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(f"{len(rows)} refs; {len(paths)} authority workflow paths; {len(versions)} unique workflow blobs")
    return out


def gate_state(report):
    return {
        "paths": sorted({p["path"] for p in report["occurrences"]}),
        "unparseable": sorted([p["path"],p["blob"]] for p in report["occurrences"]
                              if report["workflow_versions"][p["blob"]]["parse"]!="OK")
    }


def drift(before, ref_now, old_state, new_state):
    """Compare retained receipts; old branch objects may no longer exist on GitHub."""
    bad0={tuple(row) for row in old_state["unparseable"]};bad1={tuple(row) for row in new_state["unparseable"]}
    bp,lp=set(old_state["paths"]),set(new_state["paths"])
    return {"branches_added":sorted(ref_now.keys()-before.keys()),"branches_removed":sorted(before.keys()-ref_now.keys()),
            "heads_changed":sorted(b for b in ref_now.keys()&before.keys() if ref_now[b]!=before[b]),
            "workflow_paths_added":sorted(lp-bp),"workflow_paths_removed":sorted(bp-lp),
            "new_unparseable":sorted(bad1-bad0),"historical_unparseable_still_present":sorted(bad1&bad0)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--refs",type=Path,help="pinned ref-to-SHA file; otherwise read origin refs")
    p.add_argument("--save-refs",type=Path,help="write immutable snapshot separately")
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--compare-refs",type=Path,help="compare against an immutable baseline and fail on new unparseable definitions")
    args=p.parse_args()
    status=json.loads(Path("STATUS.json").read_text(encoding="utf-8"))["authority"]
    roles=json.loads((args.refs.parent/"roles.json").read_text()) if args.refs else {"main":status["default_branch"],"integration":status["integration_branch"],"release":status["release_branch"]}
    refs=json.loads(args.refs.read_text()) if args.refs else refs_now()
    if args.save_refs: args.save_refs.write_text(dump(refs),encoding="utf-8")
    result=make_report(refs,roles)
    emit(result,args.out)
    (args.out/"gate-state.json").write_text(dump(gate_state(result)),encoding="utf-8")
    if args.compare_refs:
        pinned_refs=json.loads(args.compare_refs.read_text())
        old_state=json.loads((args.compare_refs.parent/"gate-state.json").read_text())
        delta=drift(pinned_refs,refs,old_state,gate_state(result))
        (args.out/"drift.json").write_text(dump(delta),encoding="utf-8")
        print("Baseline delta:",", ".join(f"{k}={len(v)}" for k,v in delta.items()))
        if delta["new_unparseable"]: raise SystemExit("FAIL: new invalid/unsupported definitions; see drift.json")


if __name__ == "__main__":
    main()
