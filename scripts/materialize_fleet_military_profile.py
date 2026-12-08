#!/usr/bin/env python3
import argparse,hashlib,json,pathlib,shutil,xml.etree.ElementTree as ET

def treehash(p:pathlib.Path)->str:
    h=hashlib.sha256()
    for f in sorted(x for x in p.rglob("*") if x.is_file()):
        h.update(f.relative_to(p).as_posix().encode());h.update(b"\0")
        with f.open("rb") as fh:
            for b in iter(lambda:fh.read(1024*1024),b""):h.update(b)
    return h.hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--profile",required=True)
    ap.add_argument("--server-source",required=True)
    ap.add_argument("--workshop-root",required=True)
    ap.add_argument("--out-root",required=True)
    ap.add_argument("--identity-out",required=True)
    ap.add_argument("--local-root",action="append",default=[])
    ap.add_argument("--server-name",default="QYZ Fleet Military Gate")
    ap.add_argument("--auto-order",choices=["true","false"],default="false")
    a=ap.parse_args()

    profile=pathlib.Path(a.profile);server_src=pathlib.Path(a.server_source)
    ws=pathlib.Path(a.workshop_root);root=pathlib.Path(a.out_root)
    if root.exists():shutil.rmtree(root)
    shutil.copytree(server_src,root)
    lm=root/"LocalMods"
    if lm.exists():shutil.rmtree(lm)
    lm.mkdir(parents=True,exist_ok=True)

    localmap={}
    for sr in map(pathlib.Path,a.local_root):
        if not sr.exists():continue
        for fl in sr.rglob("filelist.xml"):
            try:
                name=ET.parse(fl).getroot().attrib.get("name","")
                if name:localmap[name]=fl.parent
            except Exception:pass

    regular=[];packages=[]
    for e in ET.parse(profile).getroot():
        tag=e.tag.split("}")[-1]
        if tag=="Vanilla":continue
        if tag=="Workshop":
            wid=e.attrib["id"];src=ws/wid;dst=lm/wid
            if not src.exists():raise SystemExit(f"missing workshop root {wid}: {src}")
        elif tag=="Local":
            name=e.attrib["name"]
            if name not in localmap:raise SystemExit(f"missing local package: {name}")
            src=localmap[name];dst=lm/src.name
        else:continue
        shutil.copytree(src,dst,dirs_exist_ok=True)
        fl=dst/"filelist.xml"
        if not fl.exists():
            matches=list(dst.rglob("filelist.xml"))
            if len(matches)!=1:raise SystemExit(f"{src}: filelist count={len(matches)}")
            fl=matches[0]
        rel=fl.relative_to(root).as_posix()
        regular.append(rel)
        packages.append({
            "type":tag,"id":e.attrib.get("id"),"name":e.attrib.get("name",""),
            "tree_sha256":treehash(src),"filelist":rel
        })

    cfg=['<?xml version="1.0" encoding="utf-8"?>',
         f'<config version="1.15.34.1" language="Simplified Chinese" verboselogging="true" savedebugconsolelogs="true" autoordermodlist="{a.auto_order}">',
         '  <contentpackages>','    <corepackage path="Content/ContentPackages/Vanilla.xml" />','    <regularpackages>']
    cfg += [f'      <package path="{x}" enabled="true" />' for x in regular]
    cfg += ['    </regularpackages>','  </contentpackages>','</config>']
    (root/"config_player.xml").write_text("\n".join(cfg)+"\n",encoding="utf-8")
    (root/"serversettings.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        f'<serversettings name="{a.server_name}" ServerName="{a.server_name}" IsPublic="False" password="" port="27015" queryport="27016" enableupnp="false" RequireAuthentication="False" StartWhenClientsReady="False" AllowSpectating="True" MaxPlayers="8" AutoRestart="False" />\n',
        encoding="utf-8")

    profile_bytes=profile.read_bytes()
    # Windows checkout can materialize repository LF text as CRLF. Preserve
    # the raw worktree hash, but expose a line-ending-stable profile identity
    # so Windows runtime evidence binds to the same composition as Linux gates.
    canonical_profile_bytes=profile_bytes.replace(b"\r\n",b"\n")
    identity={
        "profile":str(profile),
        "profile_sha256":hashlib.sha256(canonical_profile_bytes).hexdigest(),
        "profile_worktree_sha256":hashlib.sha256(profile_bytes).hexdigest(),
        "server_exe_sha256":hashlib.sha256((root/"DedicatedServer.exe").read_bytes()).hexdigest(),
        "packages":packages
    }
    out=pathlib.Path(a.identity_out);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"profile_sha256":identity["profile_sha256"],"server_exe_sha256":identity["server_exe_sha256"],"package_count":len(packages)},indent=2))

if __name__=="__main__":
    main()
