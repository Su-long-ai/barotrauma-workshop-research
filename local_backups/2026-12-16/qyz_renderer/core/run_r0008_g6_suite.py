#!/usr/bin/env python3
import json,os,pathlib,re,shutil,subprocess,sys,time
sys.path.insert(0,r"D:\cpod\qyz_renderer")
import qyz_editor, qyz_iterate

PY=pathlib.Path(r"C:\Users\33086\AppData\Local\Programs\Python\Python311\python.exe")
GAME=pathlib.Path(r"D:\Steam\steamapps\common\Barotrauma")
ITER=pathlib.Path(r"D:\cpod\qyz_renderer\iterations\r18-selfloop")
REV=ITER/"revisions"/"r0008"/"ship.sub"
PROBE=pathlib.Path(r"D:\cpod\qyz_renderer\probe_r0008_g6_transition.py")
HARNESS_SRC=pathlib.Path(r"D:\cpod\barotrauma-workshop-research-perf\projects\performance_stability_current_2026-12-09\g6_test_harness\CSharp\Server\FleetMilitaryG6TestHarness.cs")
MOD=GAME/"LocalMods"/"QYZR0008G6"
CFG=GAME/"config_player.xml"
SETTINGS=GAME/"serversettings.xml"
OUTDIR=ITER/"g6_r0008"
SAVE_DIR=pathlib.Path.home()/"AppData"/"Local"/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"
SAVE_NAME="qyz-r0008-g6"
SUB_NAME="QYZ OMEGA R0008 G6"
OUTDIR.mkdir(parents=True,exist_ok=True)

cfg_bytes=CFG.read_bytes()
settings_bytes=SETTINGS.read_bytes()
(OUTDIR/"config_player.before.xml").write_bytes(cfg_bytes)
(OUTDIR/"serversettings.before.xml").write_bytes(settings_bytes)

def cleanup_test_saves():
    removed=[]
    for p in SAVE_DIR.glob(SAVE_NAME+"*"):
        if p.is_file():
            removed.append(str(p))
            try:p.unlink()
            except Exception:pass
    return removed

def setup_mod():
    if MOD.exists(): shutil.rmtree(MOD)
    (MOD/"CSharp"/"Server").mkdir(parents=True)
    shutil.copy2(HARNESS_SRC,MOD/"CSharp"/"Server"/HARNESS_SRC.name)
    root=qyz_editor._load_root(REV)
    root.set("name",SUB_NAME)
    qyz_iterate.assign_stable_checkval(root)
    qyz_editor._write_sub(MOD/"QYZ-OMEGA-R0008-G6.sub",root)
    (MOD/"filelist.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<contentpackage name="QYZ R0008 G6 Runtime Harness" corepackage="false" modversion="1.0.0" gameversion="1.15.38.1">\n'
        '  <Submarine file="%ModDir%/QYZ-OMEGA-R0008-G6.sub" />\n'
        '</contentpackage>\n',encoding="utf-8")
    txt=cfg_bytes.decode("utf-8-sig")
    # G6 validates the submarine/transition state machine, not the full modpack.
    # Keep the real client/server profile intentionally minimal so unrelated
    # Workshop mods cannot dominate startup time or mask a ship-level result.
    luacs_path=r"C:/Users/33086/AppData/Local/Daedalic Entertainment GmbH/Barotrauma/WorkshopMods/Installed/2559634234/filelist.xml"
    minimal_regular = (
        "    <regularpackages>\n"
        "      <!--Home & Harbor Expansion-->\n"
        "      <package path=\"DLC/Home &amp; Harbor/filelist.xml\" />\n"
        "      <!--LuaCsForBarotrauma-->\n"
        f"      <package path=\"{luacs_path}\" />\n"
        "      <!--QYZ R0008 G6 Runtime Harness-->\n"
        "      <package path=\"LocalMods/QYZR0008G6/filelist.xml\" />\n"
        "    </regularpackages>"
    )
    txt,n=re.subn(r"\s*<regularpackages>.*?</regularpackages>", "\n"+minimal_regular, txt, count=1, flags=re.S)
    if n != 1: raise RuntimeError("regularpackages block not found")
    CFG.write_text(txt,encoding="utf-8")
    # A directly launched local test client has no Steam login context.
    # Disable account authentication only for this loopback-only G6 run,
    # and restore the exact original serversettings bytes in finally.
    settings=settings_bytes.decode("utf-8-sig")
    settings,n=re.subn(r'RequireAuthentication="[^"]*"', 'RequireAuthentication="False"', settings, count=1, flags=re.I)
    if n != 1: raise RuntimeError("RequireAuthentication attribute not found")
    settings=re.sub(r'IsPublic="[^"]*"', 'IsPublic="False"', settings, count=1, flags=re.I)
    settings=re.sub(r'EnableUPnP="[^"]*"', 'EnableUPnP="False"', settings, count=1, flags=re.I)
    SETTINGS.write_text(settings,encoding="utf-8")

def run_phase(phase):
    out=OUTDIR/(phase+".json")
    env=os.environ.copy()
    env["QYZ_G6_SUB_NAME"]=SUB_NAME
    env["QYZ_G6_CAMPAIGN_SEED"]="QYZR0008G6-01"
    cp=subprocess.run(
        [str(PY),str(PROBE),str(GAME),str(GAME),str(out),phase,SAVE_NAME],
        cwd=str(PROBE.parent),env=env,text=True,capture_output=True,timeout=480)
    (OUTDIR/(phase+".stdout.txt")).write_text(cp.stdout,encoding="utf-8",errors="replace")
    (OUTDIR/(phase+".stderr.txt")).write_text(cp.stderr,encoding="utf-8",errors="replace")
    report=json.loads(out.read_text(encoding="utf-8")) if out.exists() else {
        "phase":phase,"pass":False,"probe_exit_code":cp.returncode,"probe_stdout":cp.stdout[-12000:],"probe_stderr":cp.stderr[-12000:]
    }
    report["probe_exit_code"]=cp.returncode
    return report

initial_processes=[]
try:
    # No pre-existing game/server processes should be touched by this test.
    ps=subprocess.run(
        ["powershell","-NoProfile","-Command",
         "Get-Process Barotrauma,DedicatedServer -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Id"],
        capture_output=True,text=True)
    initial_processes=[x.strip() for x in ps.stdout.splitlines() if x.strip()]
    if initial_processes:
        raise RuntimeError("Refusing G6 suite: pre-existing Barotrauma/DedicatedServer process IDs: "+",".join(initial_processes))

    removed_before=cleanup_test_saves()
    setup_mod()
    requested_phases=tuple(
        p.strip() for p in os.environ.get("QYZ_G6_PHASES","create_ab,reload_bc,reload_c").split(",")
        if p.strip()
    )
    reports=[]
    for phase in requested_phases:
        rep=run_phase(phase)
        reports.append(rep)
        if not rep.get("pass"):
            break

    summary={
        "revision":"r0008",
        "sub_name":SUB_NAME,
        "save_name":SAVE_NAME,
        "requested_phases":list(requested_phases),
        "phases":reports,
        "all_three_phases_ran":requested_phases==("create_ab","reload_bc","reload_c") and len(reports)==3,
        "pass":len(reports)==len(requested_phases) and all(r.get("pass") for r in reports),
        "created_at":time.strftime("%Y-%m-%dT%H:%M:%S"),
        "removed_stale_test_saves":removed_before,
    }
    (OUTDIR/"g6_suite.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=True,indent=2))
    rc=0 if summary["pass"] else 2
finally:
    try:CFG.write_bytes(cfg_bytes)
    except Exception as e: print("CONFIG_RESTORE_ERROR",repr(e),file=sys.stderr)
    try:SETTINGS.write_bytes(settings_bytes)
    except Exception as e: print("SERVERSETTINGS_RESTORE_ERROR",repr(e),file=sys.stderr)
    try:
        if MOD.exists():shutil.rmtree(MOD)
    except Exception as e: print("MOD_CLEANUP_ERROR",repr(e),file=sys.stderr)
    cleanup_test_saves()

sys.exit(rc)
