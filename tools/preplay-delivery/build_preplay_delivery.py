#!/usr/bin/env python3
"""Deterministic, evidence-gated package from pinned Git objects."""
import argparse
from collections import deque
import csv
import io
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

from install_preplay import digest, json_bytes, safe_name, tree_digest, explicit_xml_crlf, read_cache_policy, SHA

BASE = "release/steam-ready-v1/"
PKGS = BASE + "workshop_packages/"
PROFILES = BASE + "profiles/"
COLLECTION = "https://steamcommunity.com/sharedfiles/filedetails/?id=3852311895"
EXACT_GATES = {"static_dependencies","windows_dedicated_server","true_round_start","installer_smoke","vessel_safety"}
SUFFIXES = {".xml",".lua",".cs",".md",".txt",".json",".csv",".tsv",".png",".jpg",".jpeg",".webp"}
MAX = 30 * 1024 * 1024
ID = re.compile(r"[1-9][0-9]{0,18}")


def game_entries(raw):
    root = ET.fromstring(raw)
    if root.tag != "mods" or not list(root):
        raise ValueError("expected <mods> XML profile")
    seq, seen = [], set()
    for el in root:
        if list(el) or (el.text or "").strip():
            raise ValueError("unexpected profile content")
        if el.tag == "Vanilla":
            if seq or el.attrib:
                raise ValueError("Vanilla must be first and unique")
            key = label = "Vanilla"
        elif el.tag == "Workshop":
            key = el.attrib["id"]
            if not ID.fullmatch(key):
                raise ValueError("invalid workshop ID")
            label = el.get("name",key)
        elif el.tag == "Local":
            key = label = el.attrib["name"]
            if not key.startswith("QYZ "):
                raise ValueError("only QYZ-owned local packages are deliverable")
        else:
            raise ValueError(f"unexpected profile entry {el.tag}")
        if key.casefold() in seen:
            raise ValueError("duplicate profile entry")
        seen.add(key.casefold())
        seq.append((el.tag,key,label))
    if seq[0][0]!="Vanilla":
        raise ValueError("missing leading Vanilla")
    flat = {"root":{"tag":"mods","attrs":sorted(root.attrib.items())},
            "entries":[{"tag":e.tag,"attrs":sorted(e.attrib.items())} for e in root]}
    semantic = digest(json.dumps(flat,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode())
    return seq, semantic


class Repo:
    def __init__(self, path, sha):
        self.path,self.sha = path,sha
        if not re.fullmatch(r"[a-f0-9]{40}",sha) or self.git("rev-parse",sha+"^{commit}").decode().strip()!=sha:
            raise ValueError("use a full exact Git commit SHA")
    def git(self,*args):
        return subprocess.check_output(["git","-C",str(self.path),*args])
    def read(self,path):
        return self.git("cat-file","blob",f"{self.sha}:{path}")
    def files(self,path):
        for line in filter(None,self.git("ls-tree","-r","-z",self.sha,"--",path).split(b"\0")):
            h,n = line.split(b"\t",1)
            mode,kind,oid=h.decode().split()
            if mode not in {"100644","100755"} or kind!="blob":
                raise ValueError("non-file Git object in source package tree")
            yield n.decode(),oid
    def body(self,oid):
        if int(self.git("cat-file","-s",oid))>MAX:
            raise ValueError("oversized source asset")
        return self.git("cat-file","blob",oid)


def local_payload(repo,entries):
    wanted={key for kind,key,_ in entries if kind=="Local"}
    tree=list(repo.files(PKGS))
    packages,payload={},{}
    for p,oid in tree:
        rel=p.removeprefix(PKGS)
        if len(rel.split("/"))!=2 or not rel.endswith("/filelist.xml"):
            continue
        node=ET.fromstring(repo.body(oid))
        name=node.get("name","")
        if name not in wanted:
            continue
        if name in packages or node.get("steamworkshopid") not in {None,"","0"}:
            raise ValueError(f"ambiguous/Steam-owned package {name}")
        folder=safe_name(rel.split("/")[0])
        if not folder.startswith("QYZ_"):
            raise ValueError("not a first-party QYZ package")
        files,raw_files,seen={},{},set()
        for full,foid in tree:
            if not full.startswith(PKGS+folder+"/"):
                continue
            n=full.removeprefix(PKGS+folder+"/")
            for part in PurePosixPath(n).parts:
                safe_name(part)
            if n.casefold() in seen or PurePosixPath(n).suffix.lower() not in SUFFIXES:
                raise ValueError(f"unsupported/colliding support asset {n}")
            seen.add(n.casefold())
            raw=repo.body(foid)
            files[n]=digest(raw)
            raw_files[n]=raw
            payload[f"local_packages/{folder}/{n}"]=raw
        packages[name]={"name":name,"directory":folder,"files":files,"tree_sha256":tree_digest(files)}
        variant=explicit_xml_crlf(raw_files)
        if variant and variant!=files:
            packages[name]["accepted_existing_xml_crlf"]=variant
    if packages.keys() != wanted:
        raise ValueError(f"missing local support: {sorted(wanted-packages.keys())}")
    return [packages[key] for k,key,_ in entries if k=="Local"],payload


def steam_closure(raw,active):
    receipt=json.loads(raw)
    if receipt.get("application")!="Barotrauma App ID 602960":
        raise ValueError("wrong Steam App ID")
    rows={}
    for row in receipt["workshop_public_rows"]:
        wid=row["id"]
        if row["visibility"]!="Public" or row["status"]!="OK" or row["declaredChildren"]!=len(row["children"]):
            continue
        if wid in rows or not ID.fullmatch(wid) or any(not ID.fullmatch(x) for x in row["children"]):
            raise ValueError("bad Steam receipt ID")
        rows[wid]=row
    todo=deque(active)
    ids=list(active)
    extra={}
    while todo:
        wid=todo.popleft()
        if wid not in rows:
            raise ValueError("incomplete public Required Items evidence")
        for child in rows[wid]["children"]:
            if child in active:
                continue
            extra.setdefault(child,[]).append(wid)
            if child not in ids:
                ids.append(child)
                todo.append(child)
    return ids,extra


def approval_checks(raw,expected,identity,local,ids,active):
    if not raw:
        return {},None
    if not expected or digest(raw)!=expected:
        raise ValueError("approval digest missing/mismatched")
    a=json.loads(raw)
    if a["schema"]!=1 or any(a[k]!=v for k,v in identity.items()):
        raise ValueError("approval is for a different exact source/profile")
    if a["local_tree_sha256"]!={x["directory"]:x["tree_sha256"] for x in local}:
        raise ValueError("approval is for different local package bytes")
    if not re.fullmatch(r"[1-9][0-9]{0,12}",a["steam_client_build_id"]):
        raise ValueError("missing Steam client build ID")
    if a.get("user_gameplay_unclaimed") is not True or set(a["gates"])!=EXACT_GATES:
        raise ValueError("approval gate set or scope mismatch")
    for gate,r in a["gates"].items():
        if (r["status"]!="PASS" or r["profile_sha256"]!=identity["profile_sha256"]
                or r["checked_out_sha"]!=identity["source_commit"] or not SHA.fullmatch(r["evidence_sha256"])
                or not re.fullmatch(r"https://github\.com/Su-long-ai/barotrauma-workshop-research/actions/runs/\d+(?:/artifacts/\d+)?",r["evidence_url"])):
            raise ValueError(f"gate {gate} is not an exact PASS")
    workshop=a["workshop"]
    if workshop.keys()!=set(ids):
        raise ValueError("approval missing full Workshop inventory")
    for wid,hashes in workshop.items():
        if (not SHA.fullmatch(hashes["filelist_sha256"])
                or (wid in active and not SHA.fullmatch(hashes["tree_sha256"]))):
            raise ValueError("missing exact workshop filelist/tree hashes")
    return workshop,a["steam_client_build_id"]


def csv_bytes(header,rows):
    tmp=io.StringIO(newline="")
    writer=csv.writer(tmp,lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return tmp.getvalue().encode("utf-8-sig")


def archive(out,payload):
    if sum(map(len,payload.values()))>MAX:
        raise ValueError("bundle too large: no original Workshop assets allowed")
    side=out.with_suffix(".zip.sha256")
    if out.exists() or side.exists():
        raise ValueError("refusing to overwrite existing ZIP/sidecar")
    with zipfile.ZipFile(out,"x",compression=zipfile.ZIP_STORED) as z:
        for path,raw in sorted(payload.items()):
            info=zipfile.ZipInfo(path,date_time=(1980,1,1,0,0,0))
            info.create_system=3
            info.external_attr=(0o100644 << 16)
            z.writestr(info,raw)
    h=digest(out.read_bytes())
    with side.open("x",encoding="ascii") as f: f.write(f"{h}  {out.name}\n")
    return h


def build(rep,profile,candidate_path,receipt_path,out,version="1.15.34.1",approval=None,approval_hash=None):
    if not re.fullmatch(r"QYZ_ONE_CLICK_PREPLAY_[A-Z0-9_]*V1\.xml",profile):
        raise ValueError("explicit PREPLAY profile required")
    candidate=json.loads(rep.read(candidate_path))
    raw=rep.read(PROFILES+profile)
    h=digest(raw)
    entries,semantic=game_entries(raw)
    if candidate["target"]!=profile or candidate["target_digest"]!=h or candidate["profile_order"]!=[k for _,k,_ in entries]:
        raise ValueError("candidate digest/order mismatch")
    active=[wid for kind,wid,_ in entries if kind=="Workshop"]
    local,payload=local_payload(rep,entries)
    if not active or (len(active),len(local),len(entries))!=(candidate["workshop"],candidate["local"],candidate["entries"]):
        raise ValueError("candidate count mismatch")
    receipt=rep.read(receipt_path)
    ids,extra=steam_closure(receipt,active)
    catalog=set(rep.read(BASE+"collection/WORKSHOP_IDS_V2.txt").decode("utf-8-sig").split())
    if not set(ids)<=catalog:
        raise ValueError("owner subscription manifest lacks required Steam items")
    identity={"source_commit":rep.sha,"profile_sha256":h,"semantic_sha256":semantic,"game_version":version,
              "steam_required_items_receipt_sha256":digest(receipt)}
    ws,buildid=approval_checks(approval,approval_hash,identity,local,ids,active)
    name=f"QYZ_PREPLAY_{h[:12]}.xml"
    sd=json.loads(receipt)
    update_times={r["id"]:r["update"] for r in sd["workshop_public_rows"] if type(r.get("update")) is int and r["update"]>0}
    items=[{"id":wid,"steam_updated_unix":update_times.get(wid),"url":f"https://steamcommunity.com/sharedfiles/filedetails/?id={wid}",
            "activation":"ACTIVE" if wid in active else "SUBSCRIBE_ONLY",
            "required_by":extra.get(wid,[]),**{k:v for k,v in ws.get(wid,{}).items() if k in {"filelist_sha256","tree_sha256"}}} for wid in ids]
    status="PREPLAY_CHECKED" if approval else "DIAGNOSTIC_NOT_FOR_INSTALL"
    index={"schema":1,**identity,"classification":status,"profile_name":name,"local_packages":local,
           "steam_client_build_id":buildid,"workshop":{"collection_url":COLLECTION,"items":items},
           "profile_order":entries,"approval_sha256":approval_hash}
    if approval:
        approved=json.loads(approval)
        policy=read_cache_policy(approved.get("workshop_cache_policy"),approved,index)
        if policy:
            index["workshop_cache_policy"]=policy
    payload["BUNDLE.json"]=json_bytes(index)
    payload[f"profile/{name}"]=raw
    payload["evidence/candidate.json"]=json_bytes(candidate)
    # Publish only public workshop rows and aggregated metadata; never carry a raw owner-session receipt.
    sd=json.loads(receipt)
    payload["evidence/steam_public_workshop.json"]=json_bytes({"generated_utc":sd["generated_utc"],
        "workshop_public_rows":[{k:r[k] for k in ("id","children","declaredChildren","status","visibility","update") if k in r}
                                for r in sd["workshop_public_rows"] if r["id"] in ids],"receipt_sha256":digest(receipt)})
    if approval:
        payload["evidence/preplay_approval.json"]=approval
    payload["LOAD_ORDER.csv"]=csv_bytes(["position","type","id_or_name","display_name"],
                                        ((i,*r) for i,r in enumerate(entries,1)))
    payload["WORKSHOP_SUBSCRIPTIONS.csv"]=csv_bytes(["activation","id","url","required_by"],
        ((r["activation"],r["id"],r["url"]," ".join(r["required_by"])) for r in items))
    explanation=("诊断候选：缺少这一精确配置的游玩前验证，不允许安装。" if not approval
                 else "已验证游玩前门禁，不代表实际客户端战役/用户游玩通过。")
    readme=(
        f"# QYZ 潜渊症 预游玩配置｜{status}\n{explanation}\n\n"
        f"- 游戏版本：{version}；Git：{rep.sha}；配置 SHA256：{h}\n"
        f"- 启用 {len(active)} 个 Workshop 项目、{len(local)} 个 QYZ 本地支持包；"
        f"另 {len(extra)} 个仅用于 Steam 订阅闭包，不启用。\n"
        f"- 唯一私人 Steam 合集：{COLLECTION}。此包不创建、发布或修改 Steam 合集。\n"
        "- WORKSHOP_SUBSCRIPTIONS.csv 给出逐项链接，LOAD_ORDER.csv 给出精确启用次序。"
        "不要以合集顺序替代 XML；SUBSCRIBE_ONLY 不启用。\n"
        "- 正式通过时先完成 Steam 下载并退出游戏，解压后运行 Install-QYZ.cmd（Windows、Python 3.11+）。"
        f"安装后在游戏 Mod 菜单选 {name}。该工具不改当前 config_player.xml、存档或订阅。\n"
        "- 找不到 Steam 或数据目录时：py -3 install_preplay.py install --data-dir \"游戏数据目录\" "
        "--workshop-dir \"库\\steamapps\\workshop\\content\\602960\"。\n"
        "- 有历史项目链接时，先用 --check，只可通过 --readonly-project-root 指定经核实的 baro_mod_sources 根。 "
        "不允许借链接写入或打开其他个人目录。\n"
        "- 发现同名冲突、缓存版本不符、游戏运行会拒绝。已安装完全相同内容则不改。"
        "仅回退本次新建、未改动的文件：py -3 install_preplay.py rollback --receipt \"安装输出的 rollback.json 路径\"。\n")
    payload["README_CN.md"]=readme.encode()
    payload["install_preplay.py"]=Path(__file__).with_name("install_preplay.py").read_bytes().replace(b"\r\n",b"\n")
    cmd=("@echo off\r\npushd \"%~dp0\"\r\nwhere py >nul 2>nul\r\n"
         "if errorlevel 1 (python \"%~dp0install_preplay.py\" {arg} %*) else (py -3 \"%~dp0install_preplay.py\" {arg} %*)\r\n"
         "set \"qyz_result=%errorlevel%\"\r\npopd\r\nexit /b %qyz_result%\r\n")
    payload["Inspect-QYZ.cmd"]=cmd.format(arg="plan").encode("ascii")
    if approval:
        payload["Install-QYZ.cmd"]=cmd.format(arg="install").encode("ascii")
    result=archive(out,payload)
    print(f"{status} {out.name} sha256={result}, {len(active)} active Workshop, {len(extra)} subscription-only")
    return index,result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,required=True)
    p.add_argument("--commit",required=True)
    p.add_argument("--profile",required=True)
    p.add_argument("--candidate",required=True,help="tracked candidate path at exact commit")
    p.add_argument("--receipt",required=True,help="tracked Steam evidence path at exact commit")
    p.add_argument("--game-version",default="1.15.34.1")
    p.add_argument("--approval",type=Path)
    p.add_argument("--approval-sha256")
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    try:
        if not re.fullmatch(r"\d+(?:\.\d+){3}",a.game_version):
            raise ValueError("bad target version")
        if bool(a.approval) != bool(a.approval_sha256):
            raise ValueError("approval and digest must be supplied together")
        if a.out.suffix!=".zip":
            raise ValueError("expected a fresh .zip output")
        build(Repo(a.repo,a.commit),a.profile,a.candidate,a.receipt,a.out,a.game_version,
              a.approval.read_bytes() if a.approval else None,a.approval_sha256)
    except (OSError, ValueError, KeyError, TypeError, ET.ParseError, subprocess.SubprocessError) as exc:
        print(f"QYZ: {exc}",file=sys.stderr)
        return 2
    return 0


if __name__=="__main__":
    sys.exit(main())
