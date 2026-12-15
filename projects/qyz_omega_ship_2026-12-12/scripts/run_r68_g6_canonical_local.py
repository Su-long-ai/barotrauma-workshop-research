#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,os,pathlib,re,shutil,subprocess,sys,xml.etree.ElementTree as ET

EXPECTED="18b471ebfb3c0439cdb6062fe89af08a4ffdfba6a43fd8f9d4973f7ee7e44ca4"
SUB_NAME="乾元·极 [R68 SHOULDER MAINT]"
if len(sys.argv)<3:
    raise SystemExit("usage: run_r68_g6_canonical_local.py <server_root> <r68.sub> [outdir]")
ROOT=pathlib.Path(sys.argv[1]).resolve();SRC=pathlib.Path(sys.argv[2]).resolve()
OUT=pathlib.Path(sys.argv[3]).resolve() if len(sys.argv)>3 else ROOT/"r68_g6_canonical"
OUT.mkdir(parents=True,exist_ok=True)
if hashlib.sha256(SRC.read_bytes()).hexdigest()!=EXPECTED:raise SystemExit("R68 SHA mismatch")
if not (ROOT/"DLC"/"Home & Harbor"/"filelist.xml").exists():raise SystemExit("licensed Home & Harbor missing")
PROBE=pathlib.Path(r"D:\cpod\qyz_renderer\probe_r0008_g6_canonical_windows.py")
FAKE=pathlib.Path(r"D:\cpod\qyz_renderer\g6_fakeclient_bin_v2\fakeclients.dll")
if not PROBE.exists():raise SystemExit(f"missing proven G6 probe: {PROBE}")
if not FAKE.exists():raise SystemExit(f"missing proven fake client: {FAKE}")
MOD=ROOT/"LocalMods"/"QYZ_OMEGA_R68_G6_ACCEPT";CFG=ROOT/"config_player.xml";SET=ROOT/"serversettings.xml"
cfg_before=CFG.read_bytes() if CFG.exists() else None;set_before=SET.read_bytes() if SET.exists() else None
save_name="qyz-r68-g6-canonical";save_root=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"
res={"candidate":"R68-SHOULDER-MAINT","sha256":EXPECTED,"seed":"QYZG6V1-01"}

def cleanup():
    removed=[]
    if save_root.exists():
        for p in save_root.glob(save_name+"*"):
            if p.is_file():
                removed.append(str(p))
                try:p.unlink()
                except Exception:pass
    return removed

try:
    res["removed_stale_saves"]=cleanup()
    ps=f"$q=Get-Process DedicatedServer -ErrorAction SilentlyContinue | Where-Object {{$_.Path -eq '{str(ROOT/'DedicatedServer.exe')}'}}; if($q){{$q|Stop-Process -Force}}; Start-Sleep -Milliseconds 500"
    subprocess.run(
        ["powershell","-NoProfile","-NonInteractive","-WindowStyle","Hidden","-Command",ps],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0),
    )
    if MOD.exists():shutil.rmtree(MOD)
    MOD.mkdir(parents=True);shutil.copy2(SRC,MOD/"QYZ-OMEGA-RUNTIME_R68.sub")
    (MOD/"filelist.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n<contentpackage name="QYZ OMEGA R68 G6 Accept" corepackage="false" modversion="R68" gameversion="1.15.38.1"><Submarine file="%ModDir%/QYZ-OMEGA-RUNTIME_R68.sub" /></contentpackage>\n',encoding="utf-8")
    root=ET.Element("config",{"version":"1.15.38.1","language":"Simplified Chinese","verboselogging":"false","savedebugconsolelogs":"true","autoordermodlist":"false"})
    cps=ET.SubElement(root,"contentpackages");ET.SubElement(cps,"corepackage",{"path":"Content/ContentPackages/Vanilla.xml"});rp=ET.SubElement(cps,"regularpackages")
    for p in ["DLC/Home & Harbor/filelist.xml","LocalMods/LuaCsForBarotrauma/filelist.xml","LocalMods/QYZ_OMEGA_R68_G6_ACCEPT/filelist.xml"]:
        if "LuaCs" in p and not (ROOT/"LocalMods"/"LuaCsForBarotrauma"/"filelist.xml").exists():continue
        ET.SubElement(rp,"package",{"path":p,"enabled":"true"})
    tree=ET.ElementTree(root);ET.indent(tree,space="  ");tree.write(CFG,encoding="utf-8",xml_declaration=True)
    if set_before is None:raise RuntimeError("serversettings.xml missing")
    st=set_before.decode("utf-8-sig")
    st=re.sub(r'RequireAuthentication="[^"]*"','RequireAuthentication="False"',st,count=1,flags=re.I)
    st=re.sub(r'IsPublic="[^"]*"','IsPublic="False"',st,count=1,flags=re.I)
    st=re.sub(r'EnableUPnP="[^"]*"','EnableUPnP="False"',st,count=1,flags=re.I)
    SET.write_text(st,encoding="utf-8")
    cmd=[sys.executable,str(PROBE),"--server",str(ROOT),"--fake-client",str(FAKE),"--out",str(OUT/"probe"),"--save-name",save_name,"--sub",SUB_NAME,"--campaign-seed","QYZG6V1-01","--client-ingame-timeout","120"]
    cp=subprocess.run(cmd,cwd=str(PROBE.parent),capture_output=True,text=True,timeout=1500)
    (OUT/"probe.stdout.txt").write_text(cp.stdout,encoding="utf-8",errors="replace");(OUT/"probe.stderr.txt").write_text(cp.stderr,encoding="utf-8",errors="replace")
    res["probe_exit_code"]=cp.returncode
    rp=OUT/"probe"/"RESULT.json";res["probe"]=json.loads(rp.read_text(encoding="utf-8")) if rp.exists() else None
    res["PASS"]=bool(cp.returncode==0 and isinstance(res["probe"],dict) and res["probe"].get("pass"))
except Exception as e:
    res["runner_error"]=repr(e);res["PASS"]=False
finally:
    try:
        if cfg_before is not None:CFG.write_bytes(cfg_before)
    except Exception as e:res["config_restore_error"]=repr(e)
    try:
        if set_before is not None:SET.write_bytes(set_before)
    except Exception as e:res["settings_restore_error"]=repr(e)
    try:
        if MOD.exists():shutil.rmtree(MOD)
    except Exception as e:res["mod_cleanup_error"]=repr(e)
    res["removed_test_saves_after"]=cleanup()
    (OUT/"R68_G6_RESULT.json").write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(res,ensure_ascii=False,indent=2))
raise SystemExit(0 if res.get("PASS") else 2)
