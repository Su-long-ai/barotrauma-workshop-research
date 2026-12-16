"""Disposable Windows DedicatedServer acceptance; never launches a game client."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import secrets
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import xml.etree.ElementTree as ET

REPO_ROUTE = Path(__file__).resolve().parents[1]
PROBES = REPO_ROUTE / "probes"
MANIFEST = [
    {
        "name": "QYZ_OMEGA_R68_MOBILITY",
        "bots": 0,
        "wait": 110,
        "token": "PASS=",
        "files": [
            "Lua/Autorun/probe.lua"
        ],
        "probeBlob": "b2b49ce65b20a50807c2c851f46f922f7fd59501",
        "blob": "e8e00e328400a46f2b6d5b67f4fdbfdded6ddec0"
    },
    {
        "name": "QYZ_OMEGA_R68_SHOULDER_AI",
        "bots": 0,
        "wait": 80,
        "token": "PASS=",
        "files": [
            "Lua/Autorun/probe.lua"
        ],
        "blob": "21713c5a11f769c0cb56cde7a5c13f055246dd8b",
        "probeBlob": "65c23396b29946bbcf6c0ce347416e488f4aef14"
    },
    {
        "name": "QYZ_OMEGA_R68_WEAPON16",
        "bots": 1,
        "wait": 275,
        "token": "PASS=",
        "files": [
            "Lua/Autorun/probe.lua"
        ],
        "blob": "da2d1435334d13f3324e892fea81d9701dd9bb02",
        "probeBlob": "dfb33af381b5196f68490eb8f0fe928112d14c6f"
    },
    {
        "name": "QYZ_OMEGA_R38_NATIVE_AI_PROBE",
        "bots": 6,
        "wait": 70,
        "token": "PASS=",
        "files": [
            "Lua/Autorun/r38_native_ai.lua"
        ],
        "blob": "c35f2e9d84e2acc5b9d42c9d23c2c10a1dd03038",
        "probeBlob": "77f2d5418b455198137390403d0252b5bcd1f256"
    },
    {
        "name": "QYZ_OMEGA_R40_COMPOUND_CLEAN_PROBE",
        "bots": 6,
        "wait": 145,
        "token": "PASS=",
        "files": [
            "Lua/Autorun/r40_compound_clean.lua"
        ],
        "blob": "44506273828a863f00efe2e765f270e19aeaa7f7",
        "probeBlob": "a8875acedc39901a689836df7cba0c7b91d7bb11"
    },
    {
        "name": "QYZ_OMEGA_R41_SEVERE_BREACH_AI_PROBE",
        "bots": 6,
        "wait": 80,
        "token": "PASS=",
        "files": [
            "Lua/Autorun/r41_severe_breach_ai.lua"
        ],
        "blob": "98f31374c833fbd0980772995541f016eb9440e3",
        "probeBlob": "847140a0c171f81c6b18543db8d88a613825b83c"
    },
    {
        "name": "QYZ_OMEGA_R68_D5_PUMPS8",
        "bots": 0,
        "wait": 150,
        "token": "DONE=true",
        "files": [
            "Lua/Autorun/probe.lua"
        ],
        "blob": "aa823b088bff6848bb7cab0f9ac661cdf7c7a5fb",
        "probeBlob": "4c1fdfb5ac9bb96345f244e816434732e790585f"
    },
    {
        "name": "QYZ_OMEGA_R68_COOLING90",
        "bots": 0,
        "wait": 105,
        "token": "DONE=true",
        "files": [
            "Lua/Autorun/probe.lua"
        ],
        "blob": "8bc73c688374605ef2b87c9ce66c78c1e596baee",
        "probeBlob": "b286ed569d75b50590e8e17925c9d3e7ba303268"
    },
    {
        "name": "QYZ_OMEGA_R68_DRAINAGE90",
        "bots": 0,
        "wait": 112,
        "token": "DONE=true",
        "files": [
            "Lua/Autorun/probe.lua"
        ],
        "blob": "790eeb481ba02777fc87f88459ec6573acbdce93",
        "probeBlob": "fe26805653d2d36e23c9eec296a83380375038f3"
    },
    {
        "name": "QYZ_OMEGA_R68_POWER_STORAGE_REPAIR",
        "bots": 0,
        "wait": 95,
        "token": "DONE=true",
        "files": [
            "Lua/Autorun/probe.lua"
        ],
        "blob": "a75f3dd4e0523a21cf2e2313e8e8740c21da0ad8",
        "probeBlob": "3937a158227714450e9f565e5e56d15450be414c"
    }
]
SHA = "18b471ebfb3c0439cdb6062fe89af08a4ffdfba6a43fd8f9d4973f7ee7e44ca4"
REF = "9e52c432684b37cb970ab933c44ff94153146983"
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
HARD = re.compile(r"crash report|Unhandled Exception|unhandled exception|because it is being used by another process|Failed to load the submarine|not found in any content package", re.I)


def digest(p: Path, algo: str = "sha256") -> str:
    return hashlib.new(algo, p.read_bytes()).hexdigest()


def xml(p: Path, element: ET.Element) -> None:
    ET.indent(element)
    ET.ElementTree(element).write(p, encoding="utf-8", xml_declaration=True)


def copy_runtime(dst: Path, install: Path, luacs_root: Path, ship: Path) -> str:
    if digest(ship) != SHA:
        raise RuntimeError("Candidate SHA mismatch")
    exe = install / "DedicatedServer.exe"
    if not exe.is_file() or not (install / "DLC" / "Home & Harbor" / "filelist.xml").is_file():
        raise RuntimeError("Installed DedicatedServer and existing Home & Harbor DLC are required")
    # Deliberately ignore local proxy DLLs, extra launchers, mutable caches, and game config.
    blocked = re.compile(r"^(version|winmm|winhttp|dinput8|dxgi|d3d9|cryptbase)(?:_\d+)?\.dll$|^juij|^barotrauma\.exe$", re.I)
    exact = {"DedicatedServer.exe", "DedicatedServer.deps.json", "DedicatedServer.runtimeconfig.json",
             "steam_appid.txt", "Barotrauma.deps.json", "Barotrauma.runtimeconfig.json"}
    for p in install.iterdir():
        if p.is_file() and not blocked.search(p.name) and (p.name in exact or p.suffix.lower() == ".dll"):
            shutil.copy2(p, dst / p.name)
    for name in ("Content", "Submarines", "x64"):
        if (install / name).is_dir():
            shutil.copytree(install / name, dst / name)
    (dst / "DLC").mkdir()
    shutil.copytree(install / "DLC" / "Home & Harbor", dst / "DLC" / "Home & Harbor")
    mods = dst / "LocalMods"
    mods.mkdir()
    shutil.copytree(luacs_root, mods / "LuaCsForBarotrauma")
    candidate = mods / "QYZ_OMEGA_R68_RUNTIME"
    candidate.mkdir()
    shutil.copy2(ship, candidate / ship.name)
    p = ET.Element("contentpackage", name="QYZ OMEGA R68 Runtime", corepackage="false",
                   modversion="R68", gameversion="1.15.38.1")
    ET.SubElement(p, "Submarine", file="%ModDir%/" + ship.name)
    xml(candidate / "filelist.xml", p)
    data = dst / "Data"
    data.mkdir()
    for name in ("campaignsettings.xml", "dlc_catalog.xml", "forbiddenwordlist.txt", "karmasettings.xml",
                 "languageoptions.xml", "permissionpresets.xml", "permissionpresets_player.xml", "PublicKey.dat"):
        p = install / "Data" / name
        if p.is_file():
            shutil.copy2(p, data / name)
    approved = ET.Element("ApprovedAssemblies")
    luacs = mods / "LuaCsForBarotrauma/Windows/Server/LuaCsForBarotraumaPluginServer.dll"
    ET.SubElement(approved, "ApprovedAssembly", filePath=luacs.as_posix(), hash=digest(luacs, "md5").upper())
    xml(data / "approvedassemblies.xml", approved)
    return digest(dst / "DedicatedServer.exe")


def free_ports() -> tuple[int, int]:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as a, socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as b:
        a.bind(("0.0.0.0", 0))
        b.bind(("0.0.0.0", 0))
        return int(a.getsockname()[1]), int(b.getsockname()[1])




PASS_LINE = re.compile(r"(?m)^PASS=(true|false)\s*$")
SELECTED = "乾元·极 [R68 SHOULDER MAINT]"
DRIVER = r'''
if not Game.IsDedicated then return end
local root = "LocalMods/__PROBE__/"
local result = root.."RESULT.txt"
local status = {"isolated_driver=true"}
local startSeen = false
local resultSeen = false
local function note(key, value)
    status[#status+1]=key.."="..tostring(value)
    File.Write(root.."DRIVER.txt",table.concat(status,"\n").."\n")
end
local function run(step, fn)
    local ok,value = pcall(fn)
    note(step, ok and (value or "ok") or ("ERROR: "..tostring(value)))
    return ok
end
local function quit() Game.ExecuteCommand("exit") end
Hook.Add("roundStart","qyz.test.matrix.start",function()
    startSeen = true
    local sub = Submarine.MainSub
    note("loaded_sub", sub and sub.Info.Name or "none")
end)
Hook.Add("roundEnd","qyz.test.matrix.end",function()
    note("round_end_hook", true)
    if not resultSeen then note("round_end_before_result", true) end
    Timer.Wait(quit,3500)
end)
local function monitor(i)
    if startSeen and File.Exists(result) then
        local body = File.Read(result)
        local pass = string.match(body, "\nPASS=(%a+)")
        if pass and (__NEEDS_DONE__ == false or string.find(body, "\nDONE=true", 1, true)) then
            resultSeen = true
            note("probe_output",pass)
            run("endgame", function() Game.EndGame() end)
            Timer.Wait(quit,8000)
            return
        end
    end
    if i < __WAIT__ then Timer.Wait(function() monitor(i+1) end,1000)
    else
        note("result_timeout", true)
        if Game.RoundStarted then Game.EndGame(); Timer.Wait(quit,5000) else quit() end
    end
end
Timer.Wait(function()
    if run("sub", function() Game.ExecuteCommand('sub "乾元·极 [R68 SHOULDER MAINT]"') end)
       and run("mode", function() Game.ExecuteCommand("gamemode 0") end)
       and run("botcount", function() Game.ExecuteCommand("botcount __BOTS__") end) then
        run("start", function() Game.StartGame() end)
        monitor(0)
    else Timer.Wait(quit,2000) end
end,6000)
'''


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def exact_text(path: Path, expected_blob: str) -> bytes:
    # A Windows checkout can convert LF to CRLF even though the Git object is
    # unchanged. Accept normalization only when it reproduces the pinned blob.
    data = path.read_bytes()
    for candidate in (data, data.replace(b"\r\n", b"\n")):
        if git_blob(candidate) == expected_blob:
            return candidate
    raise ValueError(f"Pinned probe does not match: {path.name}")


def stage_probe_manifest(folder: Path, original: bytes, autorun: str) -> bool:
    manifest = ET.fromstring(original)
    entries = [node for node in manifest if node.get("file") == "%ModDir%/" + autorun]
    if len(entries) != 1 or entries[0].tag not in ("Other", "Lua"):
        raise ValueError("Expected exactly one stock-inert or legacy Lua autorun registration.")
    if entries[0].tag == "Lua":
        # The native content loader initializes before LuaCs has registered
        # plugin types. LuaCs discovers Lua/Autorun independently of this tag.
        # Normalize only the private package's metadata; leave the probe bytes,
        # dependencies and .sub unchanged.
        entries[0].tag = "Other"
        xml(folder / "filelist.xml", manifest)
        return True
    (folder / "filelist.xml").write_bytes(original)
    return False


def receipt_verdict(rep: dict, token: str) -> str:
    """Distinguish a native assertion from a host or probe that did not run."""
    if rep.get("timeout_owned_process"):
        return "HOST_TIMEOUT"
    if not rep.get("licensed_DLC_loaded"):
        return "LICENSED_RUNTIME_NOT_CONFIRMED"
    if not rep.get("canonical_ship_loaded") or not rep.get("round_started"):
        return "ROUND_NOT_VERIFIED"
    result = rep.get("result", "")
    driver = set(rep.get("driver", "").splitlines())
    if "round_end_before_result=true" in driver:
        if rep.get("server_ended_no_players"):
            return "EMPTY_CREW_ROUND_ENDED"
        return "EARLY_ROUND_END"
    if rep.get("server_exit") != 0 or not rep.get("round_ended") or rep.get("hard_errors"):
        return "NATIVE_RUNTIME_ERROR"
    # Lower-level probe setup fails without exercising any native repair action.
    # Older shoulder probes, for instance, used serialized IDs that were remapped.
    if re.search(r"(?m)^case\d+_error=setup[ \t]*$", result):
        return "PROBE_SETUP_FAILURE"
    lines = set(result.splitlines())
    observed = [line for line in lines if line in ("PASS=true", "PASS=false")]
    if len(observed) != 1 or (token == "DONE=true" and "DONE=true" not in lines):
        return "PROBE_RESULT_INCOMPLETE"
    pass_text = observed[0].split("=")[1]
    if "probe_output=" + pass_text not in driver:
        return "PROBE_RESULT_INCOMPLETE"
    return "PASS" if pass_text == "true" else "NATIVE_ASSERTION_FAILED"


def run_case(dst: Path, case: dict) -> dict:
    name = case["name"]
    if not re.fullmatch(r"QYZ_OMEGA_R[A-Z0-9_]+", name):
        raise RuntimeError("Unsafe case name")
    paths = case["files"]
    if len(paths) != 1 or not re.fullmatch(r"Lua/Autorun/[a-zA-Z0-9_]+\.lua", paths[0]):
        raise RuntimeError("Unexpected fixture format")
    folder = dst / "LocalMods" / name
    filelist = exact_text(PROBES / name / "filelist.xml", case["blob"])
    probe = exact_text(PROBES / name / paths[0], case["probeBlob"])
    rep = {"name":name, "candidate_sha256": SHA, "ref": REF, "probe_blob": case["probeBlob"], "PASS": False}
    lua = folder / paths[0]
    lua.parent.mkdir(parents=True)
    rep["manifest_lua_tag_normalized"] = stage_probe_manifest(folder, filelist, paths[0])
    rep["manifest_source_blob"] = case["blob"]
    control = (DRIVER.replace("__PROBE__", name).replace("__NEEDS_DONE__", "true" if case["token"]=="DONE=true" else "false")
               .replace("__WAIT__", str(case["wait"]+75)).replace("__BOTS__", str(case["bots"])))
    lua.write_bytes(probe + b"\n\n-- Disposable private test harness (original above is byte exact)\n\n" + control.encode("utf-8"))
    save = dst / "test-saves" / name
    (save / "Multiplayer").mkdir(parents=True)
    cfg = ET.Element("config", version="1.15.38.1", language="English", verboselogging="false",
                     savedebugconsolelogs="false", autoordermodlist="false", savepath=save.as_posix())
    content = ET.SubElement(cfg, "contentpackages")
    ET.SubElement(content,"corepackage",path="Content/ContentPackages/Vanilla.xml")
    packages = ET.SubElement(content,"regularpackages")
    for path in ("DLC/Home & Harbor/filelist.xml","LocalMods/LuaCsForBarotrauma/filelist.xml",
                 "LocalMods/QYZ_OMEGA_R68_RUNTIME/filelist.xml",f"LocalMods/{name}/filelist.xml"):
        ET.SubElement(packages,"package",path=path,enabled="true")
    xml(dst / "config_player.xml",cfg)
    port, query = free_ports()
    password = secrets.token_urlsafe(24)
    settings=ET.Element("ServerSettings",ServerName="QYZ R68 isolated test",IsPublic="false",
                       EnableUPnP="false",Port=str(port),QueryPort=str(query),RequireAuthentication="true",MaxPlayers="1")
    xml(dst/"serversettings.xml",settings)
    exe = dst/"DedicatedServer.exe"
    args=[str(exe),"-ownerkey","0","-name","QYZ R68 isolated test","-port",str(port),"-queryport",str(query),
          "-public","false","-upnp","false","-password",password,"-simpleio"]
    log=folder/"stdout-dedicated.log"
    with log.open("wb") as out:
        p=subprocess.Popen(args,cwd=dst,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
        try:
            rep["server_exit"]=p.wait(timeout=case["wait"]+170)
        except subprocess.TimeoutExpired:
            rep["timeout_owned_process"]=True
            p.terminate()
            rep["server_exit"]=p.wait(timeout=15)
    raw=log.read_bytes().decode("utf-8",errors="replace").replace(password,"<private>")
    log.write_text(raw,encoding="utf-8")
    result=folder/"RESULT.txt"
    signal=folder/"DRIVER.txt"
    rep["result"]=result.read_text(encoding="utf-8",errors="replace") if result.is_file() else ""
    rep["driver"]=signal.read_text(encoding="utf-8",errors="replace") if signal.is_file() else ""
    rep["canonical_ship_loaded"]="loaded_sub="+SELECTED in rep["driver"]
    rep["licensed_DLC_loaded"]=bool(re.search(r"HomeAndHarborServer.*DLC loaded",raw))
    rep["round_started"]="Round started." in raw and (folder/"roundstart.txt").is_file()
    rep["round_ended"]="round_end_hook=true" in rep["driver"]
    also_hard=re.compile(r"InvalidOperationException|Failed to load content|Could not find .*prefab|Invalid content type|LuaRuntimeError|LuaScriptRuntimeException",re.I)
    rep["hard_errors"]=[line for line in raw.splitlines() if HARD.search(line) or also_hard.search(line)][:25]
    m=PASS_LINE.search(rep["result"])
    rep["probe_status"]=m.group(1) if m else "not_completed"
    rep["server_ended_no_players"] = bool(re.search(r"Ending round \(no players left standing", raw, re.I))
    rep["verdict"] = receipt_verdict(rep, case["token"])
    rep["PASS"] = rep["verdict"] == "PASS"
    return rep


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--install-root", type=Path, required=True, help="Licensed Windows Barotrauma installation; read-only source.")
    parser.add_argument("--luacs-root", type=Path, required=True, help="Existing trusted LuaCsForBarotrauma package; read-only source.")
    parser.add_argument("--ship", type=Path, required=True, help="Canonical byte-exact R68 .sub.")
    parser.add_argument("--workspace", type=Path, required=True, help="Parent for a fresh disposable test root, outside the game installation.")
    parser.add_argument("--preflight", action="store_true", help="Check the ship and selected probe hashes without launching or making files.")
    parser.add_argument("cases", nargs="*", default=["MOBILITY"])
    ns=parser.parse_args()
    paths=[getattr(ns,key).resolve(strict=True) for key in ("install_root","luacs_root","ship","workspace")]
    install,luacs,ship,work=paths
    if not work.is_dir() or work.is_relative_to(install) or work.is_relative_to(luacs):
        raise ValueError("Choose an existing workspace outside the game installation and LuaCs package.")
    if digest(ship)!=SHA:
        raise ValueError("The ship does not match canonical R68.")
    if not (install/"DedicatedServer.exe").is_file() or not (install/"DLC"/"Home & Harbor"/"filelist.xml").is_file() or not (luacs/"filelist.xml").is_file():
        raise ValueError("Windows DedicatedServer, installed Home & Harbor and the trusted LuaCs fixture are required.")
    chosen=[]
    for key in ns.cases:
        hits=[n for n in MANIFEST if n["name"].endswith("_"+key) or n["name"]==key]
        if len(hits)!=1: raise ValueError(key)
        if hits[0] in chosen: raise ValueError("Duplicate case")
        chosen.append(hits[0])
    for case in chosen:
        folder=PROBES / case["name"]
        exact_text(folder/"filelist.xml", case["blob"])
        exact_text(folder/case["files"][0], case["probeBlob"])
    if ns.preflight:
        print(json.dumps({"candidate_sha256":SHA,"baseline_probe_ref":REF,"cases":[c["name"] for c in chosen]},indent=2))
        return 0
    if not hasattr(subprocess,"CREATE_NO_WINDOW"):
        raise RuntimeError("This licensed acceptance path requires Windows.")
    root=Path(tempfile.mkdtemp(prefix="r68-matrix-",dir=work))
    summary={"sha256":SHA,"ref":REF,"planned":[k["name"] for k in chosen],"results":[]}
    (root/"MATRIX.json").write_text(json.dumps(summary,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
    print(str(root),flush=True)
    summary["server_sha256"]=copy_runtime(root,install,luacs,ship)
    for case in chosen:
        try:
            rep=run_case(root,case)
        except Exception as exc:
            rep={"name":case["name"],"PASS":False,"verdict":"HARNESS_ERROR","error":repr(exc)}
        summary["results"].append({k:v for k,v in rep.items() if k not in ("result","driver")})
        (root/f"{case['name']}.json").write_text(json.dumps(rep,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
        (root/"MATRIX.json").write_text(json.dumps(summary,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
        print(json.dumps(summary["results"][-1],ensure_ascii=True),flush=True)
    return 0 if all(row["PASS"] for row in summary["results"]) else 1


if __name__=="__main__":
    raise SystemExit(main())
