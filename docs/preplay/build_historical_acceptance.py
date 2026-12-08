#!/usr/bin/env python3
"""Join only verifiable scoped historical evidence, never certify a new profile."""
import argparse
import collections
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import tarfile
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parent
REPO="https://github.com/Su-long-ai/barotrauma-workshop-research"
CAMP="global_compat/candidate_runtime"
PREFIX="release/steam-ready-v1/profiles/"
TYPES=("client_acceptance","round","runtime","campaign","result","acceptance","gate")
SHA=re.compile(r"[0-9a-f]{40}\Z")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def git(repo,*args):
    return subprocess.check_output(["git","-C",str(repo),*args])


def data(repo, sha, path):
    require(SHA.fullmatch(sha), f"Require an immutable commit for {path}")
    value=git(repo,"show",f"{sha}:{path}")
    require(bool(value), f"Empty evidence {path}")
    return value


def link(sha,path):
    return f"{REPO}/blob/{sha}/{path}"


def hash_semantic(root):
    def node(x):
        return {"tag":x.tag.rsplit("}",1)[-1],"attrs":sorted(x.attrib.items())}
    d={"root":node(root),"entries":[node(x) for x in root]}
    return hashlib.sha256(json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def lines(blob):
    return list(csv.DictReader(io.StringIO(blob.decode("utf-8-sig"),newline="")))


def csv_write(path, items):
    with path.open("w",encoding="utf-8",newline="") as target:
        w=csv.DictWriter(target,fieldnames=list(items[0]),lineterminator="\n")
        w.writeheader()
        w.writerows({k:"'"+v if isinstance(v,str) and v.lstrip().startswith(("=","+","-","@")) else v
                     for k,v in row.items()} for row in items)


def ids(root):
    return {x.attrib["id"]:x.attrib.get("name",x.attrib["id"])
            for x in root if x.tag.rsplit("}",1)[-1]=="Workshop"}


def verify_references(repo, refs):
    facts=[]
    for ref in refs:
        raw=data(repo,ref["sha"],ref["path"]); expected=ref.get("eq",{})
        if expected:
            value=json.loads(raw)
            for key,want in expected.items():
                real=value
                for k in key.split("."): real=real[int(k) if isinstance(real,list) else k]
                require(real==want,f"{ref['path']} {key} differs: {real!r}")
            facts.append(value)
        else:
            facts.append(None)
    return facts


def specific_histories(repo,catalog,known):
    for c in catalog["sources"]:
        facts=verify_references(repo,c["sources"])
        sources=[link(x["sha"],x["path"]) for x in c["sources"]]+c.get("extra_urls",[])
        membership={}
        profile=c.get("profile")
        psha=""
        if profile:
            raw=data(repo,profile["sha"],profile["path"])
            root=ET.fromstring(raw)
            membership=ids(root)
            psha=hash_semantic(root)
            if c.get("semantic_result"):
                require(facts[0]["profile_sha256"]==psha,"profile/report hash mismatch: "+c["name"])
            if c.get("raw_result"):
                require(facts[0]["profile_sha256"]==hashlib.sha256(raw).hexdigest(),"profile/report raw hash mismatch: "+c["name"])
            sources.append(link(profile["sha"],profile["path"]))
        if profile and not c.get("source_asset_transform"):
            require(set(c["ids"])<=set(membership),"direct claims mismatch XML Workshop IDs: "+c["name"])
        group=membership if c.get("all_tested") else c["ids"]
        for item in group:
            if c.get("all_tested") and item not in known:
                continue
            yield (item,c["name"],c["scope"],c["verified"],c["limits"],psha,
                   ("MATCHES_RESULT_SEMANTIC_HASH" if c.get("semantic_result") else
                    "MATCHES_RESULT_RAW_PROFILE_HASH" if c.get("raw_result") else
                    "REFERENCE_PROFILE_HASH_NOT_IN_RESULT" if psha else "CHECK_OR_PATCH_SPECIFIC_NO_BOUND_PROFILE"),
                   "; ".join(sources),membership.get(item,known.get(item,"")))


def variant_histories(repo,catalog,known):
    """Automatic evidence: exact historical semantic hash AND a literal round marker.
    Report only presence within a tested configuration, never per-mod behavior."""
    rel=catalog["release"]
    paths=git(repo,"ls-tree","-r","--name-only",rel,CAMP).decode().splitlines()
    records=[]; outcomes={}
    for path in paths:
        if not path.endswith(".json") or path.endswith("/RESULT.json"):
            continue
        a=json.loads(data(repo,rel,path))
        name=a["variant"]
        if not a.get("pass"):
            outcomes[name]="RECORDED_FAIL_NOT_AUTO_JOINED"
            continue
        if (not a.get("server_started") or not a.get("round_started") or a.get("probe_error") or
            a.get("compile_or_package_errors") or a.get("start_rejections") or
            not any(re.search(r"\bRound started\.",s,re.I) for s in a.get("round_signals",[]))):
            outcomes[name]="MISSING_EXPLICIT_REAL_ROUND_NOT_AUTO_JOINED"
            continue
        ref=a["tested_commit"]
        profile_path=f"global_compat/generated/{a['profile']}.xml"
        try:
            root=ET.fromstring(data(repo,ref,profile_path))
        except subprocess.CalledProcessError:
            outcomes[name]="MISSING_TESTED_GIT_OBJECT_NOT_AUTO_JOINED"
            continue
        semantic=hash_semantic(root)
        if semantic!=a["profile_sha256"]:
            outcomes[name]="SEMANTIC_HASH_MISMATCH_NOT_AUTO_JOINED"
            continue
        outcomes[name]="EXACT_PROFILE_CONTEXT_PASS"
        for item,name_in_profile in ids(root).items():
            if item not in known:
                continue
            records.append((item,"LINUX_"+name,
                "LINUX_TRUE_ROUND_PROFILE_CONTEXT_PASS",
                f"旧 Linux 1.15.34.1 测试配置中启用；专服启动、明确 Round started.、无编译/包/启动拒绝；补丁模式 {a['patch_mode']}。",
                "只证明该模组出现在这套旧组合并能进入开局；不证明单个功能/默认配置/客户端。变更模组版、顺序、补丁或配置要重新复核。",
                semantic,"MATCHES_RESULT_SEMANTIC_HASH",
                f"{link(rel,path)}; {link(ref,profile_path)}",name_in_profile))
    return records,outcomes


def survey(repo, pins):
    if not pins:
        pins={a.split()[0][len("refs/remotes/origin/"):]:a.split()[1] for a in
              git(repo,"for-each-ref","--format=%(refname) %(objectname) %(symref)","refs/remotes/origin").decode().splitlines()
              if len(a.split())==2}
    all_evidence=set()
    for ref,sha in pins.items():
        require(SHA.fullmatch(sha), f"Not pinned: {ref}")
        for line in git(repo,"ls-tree","-r",sha,"projects","global_compat").decode().splitlines():
            fields,p=line.split("\t",1)
            if p.lower().endswith((".md",".json")) and any(t in p.lower() for t in TYPES):
                all_evidence.add((p,fields.split()[-1]))
    return pins,len(all_evidence),len({p for p,b in all_evidence})


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--survey-from",type=Path,help="Use committed survey refs; otherwise scan current origin branches.")
    a=p.parse_args()
    sources=json.loads((ROOT/"HISTORICAL_ACCEPTANCE_SOURCES.json").read_text())
    with tarfile.open(ROOT/"PREPLAY_SOURCE_SNAPSHOT_2026-12-08.tar.gz","r:gz") as t:
        old=lines(t.extractfile("PREPLAY_INTAKE.csv").read())
        opened=lines(t.extractfile("PREPLAY_OPEN_INTAKE.csv").read())
    known={r["WorkshopId"]:r["NameFromSource"] for r in opened}
    known.update({r["WorkshopId"]:r["Title"] for r in old})
    old_states={r["WorkshopId"]:r["PreplayDisposition"] for r in old}
    layouts={}
    for label,ref,n in [
        ("旧发布MAIN",sources["release"],"QYZ_ONE_CLICK_MAIN_V1.xml"),
        ("旧发布FLEET8",sources["release"],"QYZ_ONE_CLICK_FLEET_8_V1.xml"),
        ("候选Rich",sources["audit"],"QYZ_ONE_CLICK_PREPLAY_V1.xml"),
        ("候选Safe",sources["audit"],"QYZ_ONE_CLICK_PREPLAY_SAFE_V1.xml")]:
        root=ET.fromstring(data(a.repo,ref,PREFIX+n))
        layouts[label]=ids(root)
    specific=list(specific_histories(a.repo,sources,known)); auto,outcomes=variant_histories(a.repo,sources,known)
    grouped=collections.defaultdict(list)
    keys=("WorkshopId","EvidenceKey","TestScope","ProvenWithinScope","UnverifiedOrNonTransfer","HistoricalReferenceProfileSemanticSHA256","ProfileHashBinding","OriginalEvidenceURLs","WorkshopNameInSource")
    for item in [*specific,*auto]:
        grouped[item[0]].append(dict(zip(keys,item,strict=True)))
    require(any(x[0]=="3847199015" for x in specific),"3D direct client evidence was omitted")
    rows=[]
    for item in sorted(set(old_states)|{x for m in layouts.values() for x in m}|set(grouped),key=int):
        evid=grouped[item]
        direct=[z for z in evid if "PROFILE_CONTEXT" not in z["TestScope"]]
        context=[z for z in evid if "PROFILE_CONTEXT" in z["TestScope"]]
        which="；".join(k for k,m in layouts.items() if item in m) or "均未启用"
        readable="专项目的实证" if direct else "历史整包同组参与" if context else "本轮未复核到可严格绑定的原始运行证据"
        rows.append({
            "WorkshopId":item, "模组":known.get(item) or next((z["WorkshopNameInSource"] for z in evid),item),
            "复审结论":readable,"原154目录": "是" if item in old_states else "否",
            "发布与待验候选配置":which,
            "直接验收范围":"；".join(e["ProvenWithinScope"] for e in direct),
            "限制与再验条件":"；".join(e["UnverifiedOrNonTransfer"] for e in direct) or "不能从缺少本索引结果、同组历史或同名推论通过/未通过；需与目标配置重新绑定。",
            "范围确证条目":"; ".join(e["EvidenceKey"] for e in direct),
            "仅同配置历史":"; ".join(sorted({e["EvidenceKey"] for e in context})),
            "原证据链接":"; ".join(dict.fromkeys(u for e in direct for u in e["OriginalEvidenceURLs"].split("; "))) or "; ".join(
                    dict.fromkeys(e["OriginalEvidenceURLs"].split("; ")[0] for e in context))
        })
    pins,pairs,paths=survey(a.repo,json.loads(a.survey_from.read_text())["survey_refs"] if a.survey_from else None)
    out=a.out;out.mkdir(parents=True,exist_ok=True)
    r1=out/"HISTORICAL_MOD_ACCEPTANCE.csv";r2=out/"HISTORICAL_EVIDENCE_DETAIL.csv"
    csv_write(r1,rows)
    csv_write(r2,[e for item in sorted(grouped,key=int) for e in grouped[item]])
    runtime={
        "schema":1,"read_scope":"Selected direct cases + hash/literal-round verified candidate_runtime/*.json. Path discovery is NOT evidence adjudication for every file or commit.",
        "survey_refs":pins,"survey_paths":paths,"survey_unique_path_blob_pairs":pairs,
        "variant_checks":outcomes,"previous_catalog_items_preserved":len(old_states),
        "output_rows":len(rows),"direct_mods":len({x[0] for x in specific if "PROFILE_CONTEXT" not in x[2]}),
        "any_scoped_evidence_mods":sum(bool(v) for v in grouped.values()),
        "detailed_rows":sum(len(v) for v in grouped.values()),
        "current_candidate_historical_only_coverage":{
            label:{"workshop":len(m),"observed_in_history":sum(bool(grouped.get(k)) for k in m)}
            for label,m in layouts.items() if label in ("候选Rich","候选Safe")
        },
        "csv_sha256":{x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in (r1,r2)},
    }
    (out/"HISTORICAL_SCAN_RECEIPT.json").write_text(json.dumps(runtime,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in runtime.items() if k not in ("survey_refs","variant_checks")},ensure_ascii=False))


if __name__=="__main__":
    main()
