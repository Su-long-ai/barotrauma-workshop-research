import json,pathlib,re,sys,xml.etree.ElementTree as ET

root=pathlib.Path(__file__).resolve().parents[1]
pkg=root/"projects"/"world_exploration_2026-12-08"/"generated_support"/"QYZ_New_Wrecks_CN_Runtime_1.0"
textfile=pkg/"Texts"/"SimplifiedChinese.xml"
luafile=pkg/"Lua"/"Autorun"/"newwrecks_cn_runtime.lua"
out=root/"projects"/"world_exploration_2026-12-08"/"new_wrecks_cn_validation"
out.mkdir(parents=True,exist_ok=True)

expected_descriptions={
"Berilia_Wrecked2","Camel_Wrecked2","Mule_Wrecked",
"Orca_Wrecked1.1","Orca_Wrecked1.2","Humpback_Wrecked2",
"Luoti-S_Wrecked","R-29_Wrecked2","Herja_Wrecked3","Winterhalter_Wrecked"
}
expected_labels={
"Orca2_WreckedM":["Ballast Level"],
"Typhon2_Wrecked2":["ERROR!"],
"Berilia_Wrecked2":["error","dialogbleeding"],
"50L1-TUD3_Wrecked":["Battery","Reactor","Discharge Coil","Made By: Kaileris","follow the clown"],
"Camel_Wrecked2":["Toggle signal in",">There's been reports of a..."],
"Orca_Wrecked1.1":["ERROR"],
"Remora_WreckedM":["lights"],
"Luoti-S_Wrecked":["BLINK","EXTERIOR LIGHTS","OFF"],
"Azimuth_Wrecked2":["NOBODY IS COMING TO SAVE US","atleast they wont maul me alive..."],
"R-29_Wrecked2":["showlighting","dialogcombatretreating"],
"Structure_Wrecked":["Welcome to s---"],
"Typhon_Wrecked1.1":["ERROR!"],
"Dugong_Wrecked1.1":["HANDLE WITH CARE","EXPLOSIVES"],
"Winterhalter_Wrecked":["error"],
"Typhon_Wrecked1.2":["ERROR!"]
}

errors=[]
tree=ET.parse(textfile)
tags={str(e.tag).split("}")[-1]:("".join(e.itertext()).strip()) for e in tree.getroot()}
missing_desc=[]
for sub in sorted(expected_descriptions):
    k="Submarine.Description."+sub
    if not tags.get(k):
        missing_desc.append(k)

lua=luafile.read_text(encoding="utf-8")
missing_labels=[]
for sub,vals in expected_labels.items():
    # Require the table section and every exact source literal to exist in it.
    marker='["'+sub+'"]'
    start=lua.find(marker)
    if start<0:
        missing_labels.extend([sub+" :: "+v for v in vals]);continue
    nextpos=lua.find('\n    ["',start+len(marker))
    section=lua[start: nextpos if nextpos>=0 else lua.find("\n}",start)]
    for v in vals:
        if ('["'+v.replace("\\","\\\\").replace('"','\\"')+'"]') not in section:
            missing_labels.append(sub+" :: "+v)

# Guard against overly broad replacement.
scope_guard=('item.Submarine.Info.Name' in lua) or ('item.Submarine' in lua and 'sub.Info.Name' in lua)
if not scope_guard:
    errors.append("runtime mapping is not scoped by submarine internal name")
if 'Hook.Add("roundStart"' not in lua:
    errors.append("roundStart hook missing")
if 'Hook.Add("item.created"' not in lua:
    errors.append("item.created hook missing")
if 'Item.ItemList' not in lua:
    errors.append("Item.ItemList scan missing")
if missing_desc: errors.append("missing description keys: "+", ".join(missing_desc))
if missing_labels: errors.append("missing exact label mappings: "+", ".join(missing_labels))

report={
"expected_description_count":len(expected_descriptions),
"present_description_count":len(expected_descriptions)-len(missing_desc),
"expected_label_count":sum(len(v) for v in expected_labels.values()),
"missing_descriptions":missing_desc,
"missing_labels":missing_labels,
"scope_guard":scope_guard,
"round_start_hook":'Hook.Add("roundStart"' in lua,
"item_created_hook":'Hook.Add("item.created"' in lua,
"errors":errors,
"pass":not errors
}
(out/"NEW_WRECKS_CN_SUPPORT_STATIC_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
if errors: sys.exit(1)
