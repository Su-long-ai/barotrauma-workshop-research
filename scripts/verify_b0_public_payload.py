"""Check public byte trees against the independently tested release; never load or run mods."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parents[1]
DATA = HERE / "docs/preplay/collection"
H = re.compile(r"[0-9a-f]{64}\Z")
ID = re.compile(r"[1-9][0-9]{5,12}\Z")
def digest(b): return hashlib.sha256(b).hexdigest()
def load(path): return json.loads(path.read_text(encoding="utf-8"))
def filehash(p):
    with p.open("rb") as f: return hashlib.file_digest(f, "sha256").hexdigest()

def require_current(lock, whole):
    r=whole.get("current_release") or {}; selected=whole.get("selected_first_release") or {}
    if (not whole.get("whole_collection_released") or r.get("version")!=lock.get("release") or
        r.get("visibility")!="Private" or selected.get("source_profile_sha256")!=lock.get("profile_sha256")):
        raise ValueError("STALE_GATE_REQUIRES_REVIEW: authoritative current release or profile differs from this lock")
def plan(lock, release):
    ids = [r["id"] for r in lock["active_public"]]
    soft = lock["subscribe_only_public_ids"]
    if (lock["profile_sha256"] != release["profile_sha256"] or ids != release["public_workshop_active"] or
        soft != release["public_workshop_subscription_only"] or len(ids)!=len(set(ids)) or
        len(soft)!=len(set(soft)) or set(soft)&set(ids) or not all(ID.fullmatch(i) for i in ids+soft)):
        raise ValueError("public input differs from pinned actual release")
    if not all(isinstance(r["files"],int) and r["files"]>0 and H.fullmatch(r["tree_sha256"]) and H.fullmatch(r["filelist_sha256"]) for r in lock["active_public"]):
        raise ValueError("invalid public hash or file count")
    return ids+soft

def inspect(root, rec, *, soft=False):
    wid=rec["id"]
    if not ID.fullmatch(wid): raise ValueError("unsafe public id")
    d=root/wid
    if d.is_symlink() or not d.is_dir() or not (d/"filelist.xml").is_file() or (d/"filelist.xml").is_symlink():
        return {"id":wid,"result":"UNAVAILABLE","reason":"missing or linked package or manifest"}
    try:
        info=ET.parse(d/"filelist.xml").getroot(); attrs={k.lower():v for k,v in info.attrib.items()}
        identifier=attrs.get("steamworkshopid")
        if identifier and identifier!=wid: return {"id":wid,"result":"IDENTITY_MISMATCH"}
        if soft: return {"id":wid,"result":"DOWNLOAD_ONLY_PRESENT","manifest_id_verified":bool(identifier),"filelist_sha256":filehash(d/"filelist.xml")}
        entries=list(d.rglob("*"))
        if any(p.is_symlink() for p in entries): return {"id":wid,"result":"UNAVAILABLE","reason":"symlink in content tree"}
        files=sorted((p for p in entries if p.is_file()),key=lambda p:tuple(v.lower() for v in p.relative_to(d).parts))
        table=[[p.relative_to(d).as_posix(),filehash(p)] for p in files]
        sha=digest(json.dumps(table,ensure_ascii=False,separators=(",",":")).encode())
        m=filehash(d/"filelist.xml")
        return {"id":wid,"result":"MATCH" if (len(files),m,sha)==(rec["files"],rec["filelist_sha256"],rec["tree_sha256"]) else "DRIFT",
                "expected_files":rec["files"],"actual_files":len(files),"expected_tree":rec["tree_sha256"],"actual_tree":sha,
                "manifest_matches":m==rec["filelist_sha256"],"declared_version":attrs.get("modversion"),"manifest_id_verified":bool(identifier)}
    except (OSError,ValueError,ET.ParseError) as ex: return {"id":wid,"result":"UNAVAILABLE","reason":type(ex).__name__}

def run(lock,release,roots):
    plan(lock,release)
    def one(rec,soft=False):
        for root in roots:
            if (root/rec["id"]/"filelist.xml").is_file(): return inspect(root,rec,soft=soft)
        return {"id":rec["id"],"result":"UNAVAILABLE","reason":"no official download"}
    a=[one(r) for r in lock["active_public"]]; b=[one({"id":i},True) for i in lock["subscribe_only_public_ids"]]
    return {"schema":1,"scope":"15 public active raw source trees plus 2 download-only availability checks; not a game test or private Steam readback",
            "profile_sha256":lock["profile_sha256"],"active":a,"subscribe_only":b,
            "outcome":"MATCH" if all(x["result"]=="MATCH" for x in a) and all(x["result"]=="DOWNLOAD_ONLY_PRESENT" for x in b) else "NOT_MATCHED"}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("mode",choices=["plan","check"]); p.add_argument("--content",type=Path,action="append",default=[]); p.add_argument("--out",type=Path,required=True)
    p.add_argument(
        "--metadata-root",
        type=Path,
        default=HERE,
        help="Repository root containing the authoritative B0 lock, server evidence, and STATUS.json.",
    )
    a=p.parse_args()
    meta=a.metadata_root.resolve()
    data=meta/"docs/preplay/collection"
    lock=load(data/"B0-public-payload-lock.json")
    ev=load(data/"B0-server-evidence.json")
    require_current(lock,load(meta/"STATUS.json")["whole_collection"])
    ids=plan(lock,ev)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    if a.mode=="plan": a.out.write_text("\n".join(ids)+"\n",encoding="utf8")
    else:
        if not a.content: p.error("check requires a public download root")
        r=run(lock,ev,a.content); a.out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
        for x in r["active"]+r["subscribe_only"]: print(x["id"],x["result"])
        raise SystemExit(0 if r["outcome"]=="MATCH" else 1)
