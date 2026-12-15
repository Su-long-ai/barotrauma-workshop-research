#!/usr/bin/env python3
import json, os, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, r"D:\cpod\qyz_renderer")
import qyz_editor, qyz_iterate

PY=pathlib.Path(r"C:\Users\33086\AppData\Local\Programs\Python\Python311\python.exe")
GAME=pathlib.Path(r"D:\Steam\steamapps\common\Barotrauma")
ITER=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop")
REV=pathlib.Path(os.environ["QYZ_G6_SOURCE"])
PROBE=pathlib.Path(r"D:\cpod\qyz_renderer\probe_r0008_g6_canonical_windows.py")
FAKE=pathlib.Path(r"D:\cpod\qyz_renderer\g6_fakeclient_bin_v2\fakeclients.dll")
MOD=GAME/"LocalMods"/"QYZCandidateG6Canonical"
CFG=GAME/"config_player.xml"
SETTINGS=GAME/"serversettings.xml"
OUT=pathlib.Path(os.environ["QYZ_G6_OUT"])
SAVE_DIR=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"
SAVE_NAME=os.environ.get("QYZ_G6_SAVE","qyz-candidate-g6-canonical")
SUB_NAME=os.environ.get("QYZ_G6_SUB","QYZ OMEGA CANDIDATE G6")
SEED=os.environ.get("QYZ_G6_SEED","QYZCANDIDATEG6-01")

OUT.mkdir(parents=True,exist_ok=True)
cfg_bytes=CFG.read_bytes()
settings_bytes=SETTINGS.read_bytes()
(OUT/"config_player.before.xml").write_bytes(cfg_bytes)
(OUT/"serversettings.before.xml").write_bytes(settings_bytes)

def cleanup_saves():
    removed=[]
    for p in SAVE_DIR.glob(SAVE_NAME+"*"):
        if p.is_file():
            removed.append(str(p))
            try:p.unlink()
            except Exception:pass
    return removed

def assert_idle():
    cp=subprocess.run(
        ["powershell","-NoProfile","-Command",
         "Get-Process DedicatedServer -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Id"],
        capture_output=True,text=True)
    ids=[x.strip() for x in cp.stdout.splitlines() if x.strip()]
    if ids:
        raise RuntimeError("pre-existing DedicatedServer process IDs: "+",".join(ids))

def setup():
    if MOD.exists(): shutil.rmtree(MOD)
    MOD.mkdir(parents=True)
    root=qyz_editor._load_root(REV)
    root.set("name",SUB_NAME)
    qyz_iterate.assign_stable_checkval(root)
    qyz_editor._write_sub(MOD/"ship.sub",root)
    (MOD/"filelist.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<contentpackage name="QYZ Candidate G6 Canonical Vessel" corepackage="false" modversion="1.0.0" gameversion="1.15.38.1">\n'
        '  <Submarine file="%ModDir%/ship.sub" />\n'
        '</contentpackage>\n',encoding="utf-8")

    txt=cfg_bytes.decode("utf-8-sig")
    regular=(
        "    <regularpackages>\n"
        "      <!--Home & Harbor Expansion-->\n"
        "      <package path=\"DLC/Home &amp; Harbor/filelist.xml\" />\n"
        "      <!--QYZ Candidate G6 Canonical Vessel-->\n"
        "      <package path=\"LocalMods/QYZCandidateG6Canonical/filelist.xml\" />\n"
        "    </regularpackages>"
    )
    txt,n=re.subn(r"\s*<regularpackages>.*?</regularpackages>","\n"+regular,txt,count=1,flags=re.S)
    if n!=1: raise RuntimeError("regularpackages block not found")
    CFG.write_text(txt,encoding="utf-8")

    st=settings_bytes.decode("utf-8-sig")
    st,n=re.subn(r'RequireAuthentication="[^"]*"', 'RequireAuthentication="False"', st, count=1, flags=re.I)
    if n!=1: raise RuntimeError("RequireAuthentication attr missing")
    st=re.sub(r'IsPublic="[^"]*"', 'IsPublic="False"', st, count=1, flags=re.I)
    st=re.sub(r'EnableUPnP="[^"]*"', 'EnableUPnP="False"', st, count=1, flags=re.I)
    SETTINGS.write_text(st,encoding="utf-8")

result={"source":str(REV),"sub":SUB_NAME,"save":SAVE_NAME,"seed":SEED,"started_at":time.strftime("%Y-%m-%dT%H:%M:%S")}
rc=2
try:
    assert_idle()
    result["removed_stale_saves"]=cleanup_saves()
    setup()
    cmd=[
        str(PY),str(PROBE),
        "--server",str(GAME),
        "--fake-client",str(FAKE),
        "--out",str(OUT/"probe"),
        "--save-name",SAVE_NAME,
        "--sub",SUB_NAME,
        "--campaign-seed",SEED,
        "--client-ingame-timeout","120",
    ]
    cp=subprocess.run(cmd,cwd=str(PROBE.parent),capture_output=True,text=True,timeout=1200)
    (OUT/"probe.stdout.txt").write_text(cp.stdout,encoding="utf-8",errors="replace")
    (OUT/"probe.stderr.txt").write_text(cp.stderr,encoding="utf-8",errors="replace")
    result["probe_exit_code"]=cp.returncode
    result_path=OUT/"probe"/"RESULT.json"
    if result_path.exists():
        result["probe"]=json.loads(result_path.read_text(encoding="utf-8"))
    else:
        result["probe_stdout_tail"]=cp.stdout[-12000:]
        result["probe_stderr_tail"]=cp.stderr[-12000:]
    result["pass"]=bool(cp.returncode==0 and (result.get("probe") or {}).get("pass"))
    rc=0 if result["pass"] else 2
except Exception as e:
    result["runner_error"]=repr(e)
    result["pass"]=False
finally:
    try:CFG.write_bytes(cfg_bytes)
    except Exception as e:result["config_restore_error"]=repr(e)
    try:SETTINGS.write_bytes(settings_bytes)
    except Exception as e:result["settings_restore_error"]=repr(e)
    try:
        if MOD.exists():shutil.rmtree(MOD)
    except Exception as e:result["mod_cleanup_error"]=repr(e)
    result["removed_test_saves_after"]=cleanup_saves()
    result["finished_at"]=time.strftime("%Y-%m-%dT%H:%M:%S")
    (OUT/"RUN_RESULT.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=True,indent=2))
sys.exit(rc)
