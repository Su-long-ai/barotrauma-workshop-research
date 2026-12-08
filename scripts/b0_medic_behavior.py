"""Isolated B0 behavioral probe over the existing stock server Lua console.

No observer content package, no edits to the frozen profile or downloaded Workshop
payloads. Only two disposable named bots and stock diagnostic commands.
"""
import json
import re
import sys
import time
from pathlib import Path

import preplay_exact_server as engine

B0_SHA = "3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad"
KUBEK_FILELIST = "b0572ae9f0641f5582d6d24243aa98faa97c72769524b50132d1e01fc9271473"
PLAN = Path("release/steam-ready-v1/profiles/QYZ_ONE_CLICK_PREPLAY_EXPANDED_B0_V1.xml")
MED = "QYZMedicProbe"
PAT = "QYZPatientProbe"
_PREFIX = "QYZ_MED_PROBE_"
ROW = re.compile(_PREFIX + r"ROW=([a-z0-9]+):([^\r\n]+)")
TREAT = re.compile(_PREFIX + r"TREAT=(\w+):([a-z0-9_.-]+)")
original_run = engine.run_server
original_materialize = engine.materialize


def materialize(server, library, steamcmd, entries, rec):
    original_materialize(server, library, steamcmd, entries, rec)
    assert engine.digest(PLAN.read_bytes()) == B0_SHA, "not the approved diagnostic B0 source"
    assert len(entries) == 22 and len(rec["normalized_load_order"]) == 21
    kubek, = [x for x in rec["normalized_load_order"] if x["workshop_id"] == "3822006749"]
    if kubek["declared_mod_version"] != "3.5.6" or kubek["filelist_sha256"] != KUBEK_FILELIST:
        raise ValueError("Kubek public package filelist no longer matches frozen audit scope")
    path = server / "LocalMods/3822006749/Lua/SBAI/Server/Modules/MedicRescuePass.lua"
    support, = [x for x in rec["normalized_load_order"] if x["manifest_name"] == "QYZ Kubek CN Full 3.5.6"]
    textfile = (server / support["materialized_config_entry"]).parent / "Texts/SimplifiedChinese.xml"
    textroot = engine.ET.parse(textfile).getroot()
    medic_tip = next((x.text or "" for x in textroot.iter()
                      if x.tag.casefold() == "gui.tooltips.medicrescuepass"), "")
    rec["medic_payload_static"] = {
        "original_kubek_server_module_sha256": engine.digest(path.read_bytes()),
        "original_local_cn_xml_sha256": engine.digest(textfile.read_bytes()),
        "medic_cn_key_present": bool(re.search("[\u3400-\u9fff]", medic_tip)),
        "probe_adds_no_extra_package_or_file": True,
    }


def _lua_wait(send, poll, snapshot, cmd, expected, seconds=12):
    at = len(snapshot())
    send("lua " + cmd)
    if not poll(lambda t: expected(t[at:]), seconds):
        raise ValueError("diagnostic stock Lua command produced no expected bounded readback")
    return snapshot()[at:]


def _ack(send, poll, snapshot, step, cmd):
    # The marker is deliberately split in the submitted Lua. Echoing the input
    # line cannot be mistaken for the output being checked.
    marker = _PREFIX + step
    return _lua_wait(send, poll, snapshot,
                     cmd + '; print([[QYZ_MED_]]..[[PROBE_]]..[[' + step + ']])',
                     lambda s: marker in s)


def _snapshot(send, poll, snapshot, phase):
    last = _lua_wait(send, poll, snapshot, "QYZMED.dump([[" + phase + "]])",
                     lambda s: any(x[0] == phase for x in ROW.findall(s)))
    row = [x[1].strip() for x in ROW.findall(last) if x[0] == phase][-1]
    values = row.split("|")
    if len(values) != 11:
        raise ValueError("named-bot observation row was not complete")
    result = dict(zip(("has_patient", "has_medic", "patient_bot", "medic_bot",
                       "patient_team", "medic_team", "patient_vitality", "patient_dead",
                       "patient_bleeding", "medic_objective", "therapy_callbacks"), values))
    for key in ("patient_vitality", "patient_bleeding", "therapy_callbacks"):
        try:
            result[key] = float(result[key])
        except ValueError:
            result[key] = None
    return result


def probe_round(send, poll, snapshot, rec):
    receipt = {"status":"INCONCLUSIVE", "method":"stock server lua console; ambient AI decides whether to treat",
               "scope":"allied AI approximation in an isolated multiplayer dedicated scenario; not the player's graphical single-player campaign",
               "treatment_administered_by_probe":False, "no_kubek_code_mutation":True,
               "can_attribute_incremental_improvement_to_kubek":False, "observations":{}}
    rec["ai_medic_behavior"] = receipt
    try:
        send("enablecheats")
        time.sleep(1)
        _ack(send, poll, snapshot, "INIT", "QYZMED={phase=[[idle]],count=0}")
        part = _lua_wait(send, poll, snapshot,
            'print([[QYZ_MED_]]..[[PROBE_ENV=]]..tostring(SERVER)..[[|]]..tostring(Game.IsSingleplayer)..[[|]]..type(SBAI)..[[|]]..tostring(SBAI~=nil and SBAI.Control~=nil))',
            lambda s: _PREFIX + "ENV=" in s)
        receipt["server_context"] = re.findall(_PREFIX+r"ENV=([\w|]+)", part)[-1]
        _ack(send, poll, snapshot, "FIND",
             "QYZMED.find=function(n) for c in Character.CharacterList do if tostring(c.Name)==n then return c end end end")
        _ack(send, poll, snapshot, "SAFE",
             "QYZMED.val=function(f) local ok,v=pcall(f); if ok and v~=nil then return tostring(v) end; return [[NA]] end")
        _ack(send, poll, snapshot, "OBJ",
             "QYZMED.obj=function(c) return QYZMED.val(function() return c.AIController.ObjectiveManager.CurrentObjective:GetType().Name end) end")
        _ack(send, poll, snapshot, "BLEED",
             "QYZMED.bleed=function(c) return QYZMED.val(function() return c.CharacterHealth.GetAfflictionStrengthByIdentifier([[bleeding]], true) end) end")
        _ack(send, poll, snapshot, "DUMP",
             "QYZMED.dump=function(s) QYZMED.phase=s; local f=QYZMED.find; local v=QYZMED.val; local p=f([[QYZPatientProbe]]); local m=f([[QYZMedicProbe]]); "
             "local d={tostring(p~=nil),tostring(m~=nil),v(function()return p.IsBot end),v(function()return m.IsBot end),v(function()return p.TeamID end),v(function()return m.TeamID end),"
             "v(function()return p.CharacterHealth.Vitality end),v(function()return p.IsDead end),QYZMED.bleed(p),QYZMED.obj(m),tostring(QYZMED.count)}; "
             "print([[QYZ_MED_]]..[[PROBE_ROW=]]..s..[[:]]..table.concat(d,[[|]])) end")
        _ack(send, poll, snapshot, "OBSERVER",
             'QYZMED.cb=function(it,p) local a=p[[user]];local t=p[[character]];'
             'if a~=nil and t~=nil and tostring(a.Name)==[[QYZMedicProbe]] and tostring(t.Name)==[[QYZPatientProbe]] then '
             'QYZMED.count=QYZMED.count+1; print([[QYZ_MED_]]..[[PROBE_TREAT=]]..QYZMED.phase..[[:]]..string.lower(tostring(it.Prefab.Identifier))) end end')
        part = _lua_wait(send, poll, snapshot,
             'local ok,err=pcall(function() Hook.Patch([[QYZ.Medic.Observe]], [[Barotrauma.Item]], [[ApplyTreatment]], '
             '{[[Barotrauma.Character]], [[Barotrauma.Character]], [[Barotrauma.Limb]]}, QYZMED.cb, Hook.HookMethodType.Before) end); '
             'print([[QYZ_MED_]]..[[PROBE_HOOK=]]..tostring(ok)); if not ok then print(tostring(err)) end',
             lambda s: _PREFIX + "HOOK=" in s)
        receipt["item_treatment_observer_installed"] = _PREFIX + "HOOK=true" in part
        send("disablecrewai")
        send("spawncharacter medicaldoctor inside 1 true " + MED)
        send("spawncharacter mechanic inside 1 true " + PAT)
        time.sleep(4)
        before = _snapshot(send, poll, snapshot, "healthy")
        receipt["observations"]["healthy"] = before
        if not (before["patient_bot"] == before["medic_bot"] == "true"
                and before["medic_team"] == before["patient_team"]
                and before["medic_team"] in {"Team1","1","CharacterTeamType.Team1"}
                and before["patient_dead"] == "false" and before["patient_vitality"] is not None):
            receipt["reason"] = "two distinct live allied named bots were not verified"
            return
        send("spawnitem bandage " + MED + " 3")
        time.sleep(2)
        send("giveaffliction bleeding 35 " + PAT + " Torso false")
        time.sleep(2)
        wounded = _snapshot(send, poll, snapshot, "wounded")
        receipt["observations"]["wounded_ai_disabled"] = wounded
        time.sleep(4)
        control = _snapshot(send, poll, snapshot, "control")
        receipt["observations"]["control_ai_disabled"] = control
        receipt["wound_independently_observed"] = (
            wounded["patient_vitality"] is not None
            and (wounded["patient_vitality"] < before["patient_vitality"] - 1
                 or wounded["patient_bleeding"] is not None and before["patient_bleeding"] is not None
                 and wounded["patient_bleeding"] > before["patient_bleeding"] + 1))
        if not receipt["wound_independently_observed"]:
            receipt["reason"] = "native injury action has no observed vitality/bleeding change"
            return
        if control["therapy_callbacks"] != 0:
            receipt["reason"] = "treatment happened with AI disabled or observer phase invalid"
            return
        at = len(snapshot())
        send("enablecrewai")
        for n in range(1, 13):
            time.sleep(4)
            phase="active"+str(n)
            after = _snapshot(send, poll, snapshot, phase)
            receipt["observations"][phase] = after
            events = TREAT.findall(snapshot()[at:])
            receipt["observed_named_medic_item_uses"] = [{"phase":p,"item":i} for p,i in events]
            if after["patient_dead"] != "false":
                break
            if (receipt["item_treatment_observer_installed"] and events and
                    (after["patient_vitality"] is not None and control["patient_vitality"] is not None
                     and after["patient_vitality"] > control["patient_vitality"] + 0.5
                     or after["patient_bleeding"] is not None and control["patient_bleeding"] is not None
                     and after["patient_bleeding"] + 0.5 < control["patient_bleeding"])):
                receipt["status"] = "PASS_SERVER_ALLIED_BOT_TREATED_PATIENT"
                break
        if receipt["status"] == "INCONCLUSIVE":
            receipt["reason"] = ("no named medic callback and objective health improvement were paired; "
                                 "do not infer failure of single-player AI")
    except (ValueError, IndexError, TypeError) as e:
        receipt["reason"] = str(e)
    finally:
        send("enablecrewai")


def run_server(server, artifacts, sub, rec, reload_save=None, campaign_seed=None):
    hook = None if reload_save else probe_round
    try:
        return original_run(server, artifacts, sub, rec, reload_save=reload_save,
                            campaign_seed=campaign_seed, diagnostic_round_observer=hook)
    finally:
        if not reload_save and "ai_medic_behavior" in rec:
            engine.save(artifacts, "b0-medic-behavior.json", {
                "profile_file_sha256": B0_SHA, "target_game": engine.EXPECTED, **rec["ai_medic_behavior"]})


if __name__ == "__main__":
    engine.materialize = materialize
    engine.run_server = run_server
    sys.exit(engine.main())
