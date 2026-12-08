"""B0 and B0+AA authored hostile mission diagnostic; no staged third-party assets."""
import os
import re
import sys
import time
from pathlib import Path

import preplay_exact_server as engine

P = Path("release/steam-ready-v1/profiles")
BASE = P / "QYZ_ONE_CLICK_PREPLAY_EXPANDED_B0_V1.xml"
PLUS = P / "QYZ_ONE_CLICK_PREPLAY_B0_AA_ENCOUNTER_V1.xml"
BASE_SHA = "3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad"
PLUS_SHA = "89f3bcb306a27be12ce0c8f46ee6725e4dbe07455a78b4f8fb0090fa840f8dc7"
AA_ID = "3169653196"
V = os.environ.get("PREPLAY_ENCOUNTER", "B0")
if V != "B0":
    raise ValueError("this controlled run is restricted to stock B0")
if V not in {"B0", "B0+AA"}:
    raise ValueError("unknown frozen encounter profile")
IS_PLUS = V == "B0+AA"
MISSION = "scp_killpsimosses" if IS_PLUS else "tsmmission_origin4"
SPECIES = "scp_aapsionicmoss" if IS_PLUS else "cyborgworm"
EXPECTED = PLUS_SHA if IS_PLUS else BASE_SHA
PREFIX = "QYZ_THREAT_"
MROW = re.compile(PREFIX+r"MISSION=([A-Za-z0-9_]+):([^:\n]+):(-?\d+):(true|false)")
ENEMY = re.compile(PREFIX+r"ENEMY=(\d+):([a-z0-9_.-]+):(-?[0-9.]+)")
DAMAGE = re.compile(PREFIX+r"DAMAGE=(enemy_to_crew|crew_to_enemy):(\d+)")
ORIGINAL = engine.run_server
MATERIALIZE = engine.materialize


def materialize(server, library, steamcmd, entries, rec):
    assert engine.digest(BASE.read_bytes()) == BASE_SHA, "B0 source bytes changed"
    assert engine.digest(PLUS.read_bytes()) == PLUS_SHA, "AA diagnostic bytes changed"
    base, _, _ = engine.profile(BASE)
    xtra = [("Workshop", {"name": "Anomalous Artefacts", "id": AA_ID})]
    assert entries == (base + xtra if IS_PLUS else base), "not the exact B0/one-item delta"
    MATERIALIZE(server, library, steamcmd, entries, rec)
    root = server/"LocalMods"/(AA_ID if IS_PLUS else "2852411866")
    manifest = engine.ET.parse(root/"filelist.xml").getroot()
    assert not IS_PLUS or manifest.get("modversion") == "1.0.53", "AA version drift"
    seen = []
    for e in manifest:
        if e.tag.casefold() not in {"mission", "missions"}:
            continue
        rel = (e.get("file") or "").replace("\\", "/").removeprefix("%ModDir%/")
        path = root/rel
        if not path.resolve().is_relative_to(root.resolve()) or not path.is_file():
            continue
        xml = engine.ET.parse(path).getroot()
        for m in xml.iter():
            if m.get("identifier") == MISSION and m.tag.casefold() == "monstermission":
                names = {str(v).casefold() for node in m.iter() for k, v in node.attrib.items()
                         if k.casefold() in {"character", "monsterfile", "speciesname"}}
                seen.append({"id": MISSION, "relative_mission_file": rel,
                             "sha256": engine.digest(path.read_bytes()),
                             "explicit_species_references": sorted(names)})
    if len(seen) != 1:
        raise ValueError("stock-filelist-linked hostile mission identity not unambiguous")
    if not IS_PLUS and SPECIES not in seen[0]["explicit_species_references"]:
        raise ValueError("TSM authoritative mission species changed")
    rec["encounter_stock_asset_seal"] = {"mod_version":manifest.get("modversion"), **seen[0],
                 "frozen_base_sha256": BASE_SHA, "tested_input_profile_sha256": EXPECTED,
                 "mutation": "no package file edited; only stock console campaign controls during disposable run"}


def command(send, poll, snapshot, expression, label, seconds=14):
    at=len(snapshot())
    send("lua "+expression)
    if not poll(lambda text: PREFIX+label in text[at:],seconds):
        raise ValueError("expected stock Lua marker did not follow "+label)
    return snapshot()[at:]


def acknowledge(send, poll, snapshot, expr, label):
    return command(send,poll,snapshot,expr+"; print([[QYZ_]]..[[THREAT_]]..[["+label+"]])",label)


def setup(send,poll,snapshot):
    send("enablecheats")
    time.sleep(1)
    acknowledge(send,poll,snapshot,"QYZTH={hits=0,forced=false}","READY")
    acknowledge(send,poll,snapshot,
        'QYZTH.actor=function(n) for c in Character.CharacterList do if tostring(c.Name)==n then return c end end end', "ACTORS")
    acknowledge(send,poll,snapshot,
        'QYZTH.mission=function(id) for _,m in pairs(Game.GameSession.Missions) do if tostring(m.Prefab.Identifier)==id then return m end end end',
        "MISSION_READER")
    acknowledge(send,poll,snapshot,
        'QYZTH.enemy=function(c) return c~=nil and c.WasSpawnedByMission==true and c.IsDead==false and c.DisabledByEvent~=true '
        'and string.lower(tostring(c.SpeciesName))==[['+SPECIES+']] end', "ENEMY_READER")
    acknowledge(send,poll,snapshot,
        'QYZTH.dump=function(m) if m then print([[QYZ_]]..[[THREAT_MISSION=]]..tostring(m.Prefab.Identifier)..[[:]]..tostring(m.Prefab.Type)..[[:]]..tostring(m.State)..[[:]]..tostring(m.Completed)) end; '
        'for c in Character.CharacterList do if QYZTH.enemy(c) then print([[QYZ_]]..[[THREAT_ENEMY=]]..tostring(c.ID)..[[:]]..string.lower(tostring(c.SpeciesName))..[[:]]..tostring(c.Vitality)) end end; '
        'print([[QYZ_]]..[[THREAT_SCAN_DONE]]) end', "DUMP_READER")


def read_active(send, poll, snapshot):
    raw = command(send,poll,snapshot,'QYZTH.dump(QYZTH.mission([['+MISSION+']]))',"SCAN_DONE")
    missions=[{"id":i,"engine_type":k,"state":int(st),"completed":c=="true"} for i,k,st,c in MROW.findall(raw) if i==MISSION]
    enemies=[{"id":int(i),"species":sp,"vitality":float(v)} for i,sp,v in ENEMY.findall(raw) if sp==SPECIES]
    return {"mission": missions[-1] if missions else None,
            "alive_exact_authored_enemy_objects": list({r["id"]:r for r in enemies}.values())}


def encounter_round(send,poll,snapshot,result):
    rec = {"status":"NOT_PROVEN","variant":V,"profile_sha256":EXPECTED,
           "exact_stock_mission":MISSION,"expected_species":SPECIES,
           "controlled_elimination_is_not_player_combat":True,
           "user_client_or_real_gui_played":False,"actor_spawn_is_not_enemy_spawn_proof":True}
    result["authored_encounter"] = rec
    try:
        setup(send,poll,snapshot)
        rec["before_departure"]=read_active(send,poll,snapshot)
        send("unlockmission "+MISSION)
        time.sleep(2)
        part = command(send,poll,snapshot,
            'local cam=Game.GameSession.Campaign;local mp=cam.Map;local here=mp.CurrentLocation;local m=nil;'
            'for _,v in pairs(here.AvailableMissions) do if tostring(v.Prefab.Identifier)==[['+MISSION+']] then m=v end end;'
            'local ok=false;local isroute=false;if m then for _,l in pairs(m.Locations) do if l~=here then mp.SelectLocation(l);isroute=true;break end end;'
            'if isroute then here.SelectMission(m); for _,v in pairs(here.SelectedMissions) do if tostring(v.Prefab.Identifier)==[['+MISSION+']] then ok=true end end end end;'
            'print([[QYZ_]]..[[THREAT_SELECTED=]]..tostring(ok)..[[|]]..tostring(isroute))',
            "SELECTED=")
        rec["unlocked_and_selected_exact_authored_mission"] = bool(re.search(PREFIX+r"SELECTED=true\|true",part))
        if not rec["unlocked_and_selected_exact_authored_mission"]:
            rec["failure"]="exact authored mission did not become available/selectable on an adjacent route under this campaign seed"
            return
        part=command(send,poll,snapshot,
                     'local ok,rr=pcall(function() return Game.GameSession.Campaign.GetAvailableTransition() end);'
                     'print([[QYZ_]]..[[THREAT_TRANSITION=]]..tostring(ok)..[[|]]..tostring(rr))',"TRANSITION=")
        rec["native_transition_readback"] = re.findall(PREFIX+r"TRANSITION=([A-Za-z0-9_|]+)",part)
        rec["method"] = "controlled GameSession.StartRound with the selected authored mission and stock adjacent LevelData"
        rec["native_player_campaign_departure_tested_here"] = False
        # The previous no-client native transition correctly followed the
        # rollback path. Here we exercise the lower level GameSession API as a
        # diagnostic, without fabricating a connected client or claiming transit.
        part = command(send,poll,snapshot,
            'local ss=Game.GameSession;local cam=ss.Campaign;local mp=cam.Map;local here=mp.CurrentLocation;'
            'local dest=mp.SelectedLocation;local edge=mp.SelectedConnection;local selected=nil;'
            'for _,m in pairs(here.SelectedMissions) do if tostring(m.Prefab.Identifier)==[['+MISSION+']] then selected=m end end;'
            'if not selected or not dest or not edge then print([[QYZ_]]..[[THREAT_CONTROLLED=missing_inputs]]) else '
            'local lvl=edge.LevelData;local ok,err=pcall(function() ss.EndRound([[QYZ controlled mission fixture]],0,nil,false,false);'
            'mp.SelectLocation(dest);here.SelectMission(selected);ss.StartRound(lvl,false) end);'
            'local live=Level.Loaded and Level.Loaded.LevelData;local match=live~=nil and (live==lvl or (live.Seed==lvl.Seed and live.Type==lvl.Type));'
            'print([[QYZ_]]..[[THREAT_CONTROLLED=]]..tostring(ok)..[[|]]..tostring(ss.IsRunning)..[[|]]..tostring(Level.Loaded and Level.Loaded.Type)..[[|]]..tostring(match));'
            'if not ok then print([[QYZ controlled round note: ]]..tostring(err)) end end',
            "CONTROLLED=",135)
        rec["controlled_session_round_readback"] = re.findall(PREFIX+r"CONTROLLED=([A-Za-z0-9_|]+)",part)
        rec["real_controlled_route_round_started"] = bool(re.search(PREFIX+r"CONTROLLED=true\|true\|[A-Za-z0-9_]+\|true",part))
        if not rec["real_controlled_route_round_started"]:
            rec["failure"]="stock GameSession did not report an active connection-level round in the controlled mission harness"
            return

        first=None
        for _ in range(7):
            first=read_active(send,poll,snapshot)
            if first["mission"] and first["alive_exact_authored_enemy_objects"]:
                break
            time.sleep(4)
        rec["authored_expedition_readback"]=first
        if not (first and first["mission"] and first["alive_exact_authored_enemy_objects"] and not rec["before_departure"]["alive_exact_authored_enemy_objects"]):
            rec["failure"]="no paired instantiated exact mission and live WasSpawnedByMission target of expected species"
            return
        rec["status"]="AUTHORED_ENCOUNTER_PROVEN"
        orig_state=first["mission"]["state"]
        actor_ids={x["id"] for x in first["alive_exact_authored_enemy_objects"]}
        acknowledge(send,poll,snapshot,
            'Hook.Add([[character.damageLimb]],[[QyzThreatDamageObserved]],function(victim,wp,limb,aff,stun,sound,impulse,atk) '
            'if not QYZTH.forced and victim~=nil and atk~=nil then '
            'if tostring(victim.Name)==[[QYZEncounterCrew]] and QYZTH.enemy(atk) then '
            'print([[QYZ_]]..[[THREAT_DAMAGE=enemy_to_crew:]]..tostring(atk.ID)) '
            'elseif tostring(atk.Name)==[[QYZEncounterCrew]] and QYZTH.enemy(victim) then '
            'print([[QYZ_]]..[[THREAT_DAMAGE=crew_to_enemy:]]..tostring(victim.ID)) end end end)',
            "DAMAGE_OBSERVER")
        send("spawncharacter securityofficer inside 1 true QYZEncounterCrew")
        time.sleep(3)
        pos=len(snapshot())
        # Directly placing the test character close to an existing enemy is a
        # controlled contact harness, not an organically navigated player path.
        part=command(send,poll,snapshot,
            'local v=QYZTH.actor([[QYZEncounterCrew]]);local x=nil;for c in Character.CharacterList do if QYZTH.enemy(c) then x=c break end end;'
            'local ok=pcall(function() v.TeleportTo(x.WorldPosition) end);'
            'print([[QYZ_]]..[[THREAT_CONTACT=]]..tostring(ok and v~=nil and v.IsBot==true and x~=nil))',"CONTACT=")
        rec["controlled_crew_contact"] = PREFIX+"CONTACT=true" in part
        if rec["controlled_crew_contact"]:
            poll(lambda s: bool(DAMAGE.search(s[pos:])),25)
        rec["actual_damaging_engine_contacts"]=[
            {"direction":d,"mission_enemy_id":int(i)} for d,i in DAMAGE.findall(snapshot()[pos:])
            if int(i) in actor_ids
        ]
        before_control=read_active(send,poll,snapshot)
        rec["before_any_forced_objective_change"]=before_control
        if before_control["mission"] and before_control["mission"]["state"]>orig_state:
            rec["objective_advanced_before_forced_elimination"]=True
            return
        # Force only the exact active mission-authored species entities, after
        # the observer window. This independently exercises the objective
        # completion state without pretending that the probe fought them.
        for _ in range(3):
            part=command(send,poll,snapshot,
                'QYZTH.forced=true;local n=0;for c in Character.CharacterList do if QYZTH.enemy(c) and n<32 then '
                'local ok=pcall(function()c.Kill(0,nil,false,false)end);if ok then n=n+1 end end end;'
                'print([[QYZ_]]..[[THREAT_OBJECTIVE_STIMULUS=]]..tostring(n))',"OBJECTIVE_STIMULUS=")
            num=re.findall(PREFIX+r"OBJECTIVE_STIMULUS=(\d+)",part)
            rec.setdefault("forced_target_elimination_counts",[]).append(int(num[-1]) if num else 0)
            time.sleep(4)
            post=read_active(send,poll,snapshot)
            rec["after_forced_objective_change"]=post
            if post["mission"] and post["mission"]["state"]>orig_state:
                rec["objective_advanced_after_forced_elimination"]=True
                return
        rec["objective_advanced_after_forced_elimination"]=False
    except (OSError, TypeError, ValueError, IndexError) as err:
        rec["failure"]=str(err)


def reload_observer(send,poll,snapshot,rec):
    # The original runner already verifies the same physical file and SHA.
    # This additionally reports whether the named encounter is active on reload,
    # without issuing unlock/spawn/kill commands or conflating save identity with
    # persisting a mid-round combat result.
    try:
        setup(send,poll,snapshot)
        rec["encounter_read_only_after_save_reload"]=read_active(send,poll,snapshot)
    except (OSError,TypeError,ValueError) as e:
        rec["encounter_after_reload_observation_error"]=str(e)


def run_server(server,artifacts,sub,rec,reload_save=None,campaign_seed=None):
    try:
        return ORIGINAL(server,artifacts,sub,rec,reload_save=reload_save,campaign_seed=campaign_seed,
           diagnostic_round_observer=reload_observer if reload_save else encounter_round)
    finally:
        if not reload_save and "authored_encounter" in rec:
            engine.save(artifacts,"b0-authored-hostile-encounter.json",rec["authored_encounter"])


if __name__=="__main__":
    engine.materialize=materialize
    engine.run_server=run_server
    sys.exit(engine.main())
