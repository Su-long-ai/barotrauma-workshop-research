from __future__ import annotations
import json, os, pathlib, shutil, subprocess, sys, time, xml.etree.ElementTree as ET

root=pathlib.Path(r"D:\qyz_r25_server_iso")
work=pathlib.Path(r"D:\cpod\qyz_omega_full_design")
out=work/"g6_r48_windows_run"
save_name="qyz-r48-g6-"+time.strftime("%H%M%S")
sub_name="乾元·极 [R48 RUNTIME]"
cfg=root/"config_player.xml"
settings=root/"serversettings.xml"
cfg_bytes=cfg.read_bytes(); settings_bytes=settings.read_bytes()
out.mkdir(parents=True,exist_ok=True)
(out/"config_player.before.xml").write_bytes(cfg_bytes)
(out/"serversettings.before.xml").write_bytes(settings_bytes)

save_dir=pathlib.Path(os.environ["LOCALAPPDATA"])/"Daedalic Entertainment GmbH"/"Barotrauma"/"Multiplayer"

def write_minimal():
    cr=ET.fromstring(cfg_bytes)
    cr.set("verboselogging","false")
    cr.set("savedebugconsolelogs","false")
    cps=cr.find("contentpackages")
    if cps is None: raise RuntimeError("contentpackages missing")
    reg=cps.find("regularpackages")
    if reg is None: reg=ET.SubElement(cps,"regularpackages")
    for ch in list(reg): reg.remove(ch)
    paths=[
      r"LocalMods/LuaCsForBarotrauma/filelist.xml",
      r"DLC/Home & Harbor/filelist.xml",
      r"LocalMods/QYZ_OMEGA_R48_RUNTIME/filelist.xml",
      r"LocalMods/QYZ_OMEGA_R38_G6_HARNESS/filelist.xml",
    ]
    for p in paths: ET.SubElement(reg,"package",{"path":p})
    cfg.write_bytes(ET.tostring(cr,encoding="utf-8",xml_declaration=True))

    sr=ET.fromstring(settings_bytes)
    sr.set("ServerName","QYZ OMEGA R48 G6")
    sr.set("IsPublic","False")
    sr.set("password","")
    sr.set("port","27015")
    sr.set("queryport","27016")
    sr.set("enableupnp","false")
    sr.set("RequireAuthentication","False")
    sr.set("MaxPlayers","4")
    sr.set("autorestart","false")
    sr.set("SelectedSubmarine",sub_name)
    sr.set("GameModeIdentifier","sandbox")
    settings.write_bytes(ET.tostring(sr,encoding="utf-8",xml_declaration=True))
    return paths

def restore():
    cfg.write_bytes(cfg_bytes)
    settings.write_bytes(settings_bytes)

meta={"save_name":save_name,"submarine":sub_name,"started":time.time()}
try:
    for p in save_dir.glob(save_name+"*.save"):
        p.unlink()
    flag=root/"qyz_g6_manage_round.flag"
    if flag.exists(): flag.unlink()
    meta["packages"]=write_minimal()
    cmd=[
      r"C:\Users\33086\AppData\Local\Programs\Python\Python311\python.exe",
      str(work/"probe_station_transition_g6_windows.py"),
      "--server",str(root),
      "--fake-client",str(work/"g6_fakeclient_bin"/"fakeclients.dll"),
      "--out",str(out/"probe"),
      "--save-name",save_name,
      "--sub",sub_name,
      "--campaign-seed","QYZG6V1-01",
      "--client-ingame-timeout","120",
    ]
    meta["command"]=cmd
    cp=subprocess.run(cmd,cwd=str(work),text=True,capture_output=True,timeout=720)
    meta["returncode"]=cp.returncode
    meta["stdout"]=cp.stdout[-120000:]
    meta["stderr"]=cp.stderr[-40000:]
except Exception as e:
    meta["exception"]=repr(e)
finally:
    restore()
    meta["finished"]=time.time()
    meta["config_restored"]=(cfg.read_bytes()==cfg_bytes)
    meta["settings_restored"]=(settings.read_bytes()==settings_bytes)
    (out/"WRAPPER_RESULT.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8")

print(json.dumps({k:v for k,v in meta.items() if k not in ("stdout","stderr","command")},ensure_ascii=True,indent=2))
if meta.get("stdout"):
    print("\n--- CHILD STDOUT TAIL ---\n"+meta["stdout"][-20000:])
if meta.get("stderr"):
    print("\n--- CHILD STDERR TAIL ---\n"+meta["stderr"][-10000:])
raise SystemExit(0 if meta.get("returncode")==0 else 2)

