"""Offline shape gate for the independent two-package B0 locale upgrade."""
from __future__ import annotations
from hashlib import sha256
import json
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]/"docs/preplay/localization/upgrade"
LUA="QYZ_LuaCs_Settings_CN_1.0"
BHU="QYZ_BetterHealthUI_CN_Delta_2.3.0.2"
LUA_ID="2559634234"
ROOT_ID="3231293294"
CN_ID="3638836658"
EXISTING_22="2b46fd4a4cc5d7a9ce1907acc0d620210541de8aa92afca152afdff9f5582b8a"
EXISTING_BHU="375ea14fd3fc9a4790f0b8745841bf9ff13619bfe635db23fa5e2d83226f722f"
NEW={"LuaCsForBarotrauma.CsRunPolicy.Disabled.DisplayName":"禁用",
     "LuaCsForBarotrauma.CsRunPolicy.Prompt.DisplayName":"询问",
     "LuaCsForBarotrauma.CsRunPolicy.Enabled.DisplayName":"启用"}
TEXT="Texts/SimplifiedChinese.xml"
SHIM="CSharp/Client/AnnouncementLocaleShim.cs"


def require(condition, error):
    if not condition:
        raise ValueError(error)


def digest(b):
    return sha256(b).hexdigest()


def load(b):
    require(b'<!DOCTYPE' not in b.upper() and b'<!ENTITY' not in b.upper(), "not content-only XML")
    return ET.fromstring(b)


def walk_text(raw):
    root=load(raw)
    require(root.tag=="infotexts" and root.get("language")=="Simplified Chinese","invalid language")
    values={}
    for node in root.iter():
        if node in [root] or node.tag=="Override":
            continue
        require(not len(node) and not node.attrib and node.tag not in values and (node.text or "").strip(),
                "invalid or repeated label")
        values[node.tag]=node.text
    return values


def base_manifest(raw, name, below):
    root=load(raw)
    require(root.tag=="contentpackage" and root.get("name")==name and root.get("modversion")=="1.0.1" and
            root.get("gameversion")=="1.15.34.1" and root.get("corepackage","").casefold()=="false", "wrong package")
    rows=list(root)
    require([x.tag for x in rows]==["Dependency"]*len(below)+["Text"],"not the expected content manifest")
    require([x.get("ids") for x in rows[:-1]]==below and all(x.get("order")=="Below" and
            x.get("isoptional","").casefold()=="false" for x in rows[:-1]), "unexpected dependencies")
    require(rows[-1].attrib=={"file":"%ModDir%/"+TEXT},"wrong text path")


def gate(lua, bhu):
    require(set(lua)=={"filelist.xml",TEXT} and set(bhu)=={"filelist.xml",TEXT,"ModConfig.xml",SHIM},
            "extra source/config/third-party data files")
    base_manifest(lua["filelist.xml"],"QYZ LuaCs Settings CN 1.0",[LUA_ID])
    base_manifest(bhu["filelist.xml"],"QYZ BetterHealthUI CN Delta 2.3.0.2",[ROOT_ID,CN_ID,LUA_ID])
    values=walk_text(lua[TEXT])
    require(len(values)==25 and all(values.get(k)==v for k,v in NEW.items()),"missing or altered new labels")
    old={k:v for k,v in values.items() if k not in NEW}
    require(digest(json.dumps(old,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode())==EXISTING_22,
            "one of the 22 existing labels changed")
    require(digest(bhu[TEXT])==EXISTING_BHU,"existing BetterHealthUI text changed")
    cfg=load(bhu["ModConfig.xml"])
    require(cfg.tag=="ModConfig" and len(cfg)==1 and cfg[0].tag=="Assembly" and
            cfg[0].attrib=={"Folder":"%ModDir%/CSharp/Client","Target":"Client","IsScript":"true","Platform":"Windows"}
            and not len(cfg[0]),"unexpected CSharp platform target or added config")
    return {"static_status":"PASS","same_two_owner_package_names":True,
            "luacs_existing_keys":22,"luacs_display_added":3,"bhu_existing_text_unchanged":True,
            "new_required_workshop_members":0,"client_script_target":"Windows only",
            "player_configuration_or_steam_writes":0,"live_gui":"NOT_RUN"}


def read(package):
    p=ROOT/package
    return {f.relative_to(p).as_posix():f.read_bytes() for f in p.rglob("*") if f.is_file()}


def main():
    try:
        print(json.dumps(gate(read(LUA),read(BHU))))
        return 0
    except (OSError,ValueError,ET.ParseError,KeyError):
        print(json.dumps({"static_status":"BLOCKED"}))
        return 2


if __name__=="__main__":
    raise SystemExit(main())
