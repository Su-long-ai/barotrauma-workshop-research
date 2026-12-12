#!/usr/bin/env python3
import json, os, pathlib, shutil, sys, xml.etree.ElementTree as ET

server = pathlib.Path(sys.argv[1])
luacs = pathlib.Path(sys.argv[2])
base = pathlib.Path(__file__).resolve().parents[1]
evidence = base / "evidence" / "cloud" / "latest"
evidence.mkdir(parents=True, exist_ok=True)

runtime_src = base / "runtime" / "QYZ_OMEGA_R33_RUNTIME"
probe_src = base / "probes" / "QYZ_OMEGA_AI_CLOUD_PROBE"
localmods = server / "LocalMods"
localmods.mkdir(exist_ok=True)

for src, name in [
    (runtime_src, "QYZ_OMEGA_R33_RUNTIME"),
    (probe_src, "QYZ_OMEGA_AI_CLOUD_PROBE"),
    (luacs, "LuaCsForBarotrauma"),
]:
    dst = localmods / name
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)

hh = None
for p in server.rglob("filelist.xml"):
    rel = str(p.relative_to(server)).replace("\\","/")
    low = rel.lower()
    if "home" in low and ("harbor" in low or "harbour" in low):
        hh = p
        break

result = {
    "server": "SteamCMD app 1026340",
    "home_harbor_found": bool(hh),
    "home_harbor_path": str(hh.relative_to(server)).replace("\\","/") if hh else None,
    "luacs_filelist": (localmods/"LuaCsForBarotrauma"/"filelist.xml").exists(),
    "runtime_filelist": (localmods/"QYZ_OMEGA_R33_RUNTIME"/"filelist.xml").exists(),
    "probe_filelist": (localmods/"QYZ_OMEGA_AI_CLOUD_PROBE"/"filelist.xml").exists(),
}
result["dynamic_available"] = bool(result["home_harbor_found"] and result["luacs_filelist"])

if result["dynamic_available"]:
    root = ET.Element("config", {
        "version":"1.15.38.1","language":"Simplified Chinese",
        "verboselogging":"true","savedebugconsolelogs":"true","autoordermodlist":"false"
    })
    cps = ET.SubElement(root,"contentpackages")
    ET.SubElement(cps,"corepackage",{"path":"Content/ContentPackages/Vanilla.xml"})
    regs = ET.SubElement(cps,"regularpackages")
    for x in [
        result["home_harbor_path"],
        "LocalMods/LuaCsForBarotrauma/filelist.xml",
        "LocalMods/QYZ_OMEGA_R33_RUNTIME/filelist.xml",
        "LocalMods/QYZ_OMEGA_AI_CLOUD_PROBE/filelist.xml",
    ]:
        ET.SubElement(regs,"package",{"path":x,"enabled":"true"})
    tree=ET.ElementTree(root); ET.indent(tree,space="  ")
    tree.write(server/"config_player.xml",encoding="utf-8",xml_declaration=True)
    (server/"serversettings.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<serversettings ServerName="QYZ OMEGA R33 Cloud" name="QYZ OMEGA R33 Cloud" '
        'IsPublic="False" password="" port="28997" queryport="28998" enableupnp="false" '
        'RequireAuthentication="False" StartWhenClientsReady="False" AllowSpectating="True" '
        'MaxPlayers="4" AutoRestart="False" SaveServerLogs="True" TickRate="30" BotCount="0" '
        'MaxBotCount="0" GameModeIdentifier="sandbox" Language="Chinese" />\n',
        encoding="utf-8"
    )

(evidence/"PREP_RESULT.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=False,indent=2))
