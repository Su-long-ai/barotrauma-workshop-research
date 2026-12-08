"""Windows-only evidence: B0 vs a bounded SAFS protective-equipment successor.

Preset armor names are fictional game IDs. No client, user save, workshop write,
stock edits, campaign spending, or synthetic purchase. Probe-issued objects are
tagged and saved only inside the isolated GitHub Actions campaign.
"""
import json
import re
import sys
import time
from pathlib import Path

import preplay_exact_server as engine

REFERENCE = Path("release/steam-ready-v1/profiles/QYZ_ONE_CLICK_PREPLAY_EXPANDED_B0_V1.xml")
B0 = "3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad"
NEW = "3341377109"
FIX = "QYZ SAFS Hide Effect Fix 1.15.34.1"
PREFIX = "QYZ_GEAR_EVIDENCE_"
BOT = "QYZPressureSuitAudit"
MARK = "qyzgearverificationsuit20261208"
original_run = engine.run_server
original_materialize = engine.materialize
settings = {}
HIDE_UNREACHABLE = re.compile(r"\bhide\b.{0,100}\b(?:overlap|unreachable)\b|\b(?:overlap|unreachable|duplicate affliction)\b.{0,100}\bhide\b", re.I)

def materialize(server, library, steamcmd, entries, rec):
    base, _, _ = engine.profile(REFERENCE)
    addon = [("Workshop", {"name": "S.A.F.S", "id": NEW}), ("Local", {"name": FIX})]
    if engine.digest(REFERENCE.read_bytes()) != B0 or entries not in (base, base + addon, base + addon[:1]):
        raise ValueError("fixture changed outside bounded B0 add-on")
    kind = "toolbox" if entries == base else "safs"
    # Both cases actually equip a pressure suit, not a handheld tool.
    settings["expected_target"] = "divingsuit" if kind == "toolbox" else "safs"
    settings["variant"] = "B0_CONTROL" if kind == "toolbox" else "B0_SAFS"
    original_materialize(server, library, steamcmd, entries, rec)
    vol = server / "LocalMods" / NEW
    cn = [] if kind == "toolbox" else list(vol.glob("Texts/*SimplifiedChinese.xml"))
    checks = {"variant": settings["variant"], "b0_reference_sha256": B0,
              "diagnostic_uses_stock_console_only": True, "downloaded_package_bytes_changed": False}
    if kind == "safs":
        native, = [x for x in rec["normalized_load_order"] if x["workshop_id"] == NEW]
        if len(cn) != 1 or native["declared_mod_version"] != "1.0.61":
            raise ValueError("current SAFS package version or its exact Simplified Chinese file differs")
        fields = {x.tag.casefold(): (x.text or "") for x in engine.ET.parse(cn[0]).getroot().iter()}
        def norm_name(text):
            return re.sub(r"[^a-z0-9]", "", text.casefold())
        prefab = next((y for f in sorted(vol.glob("*.xml"))
                       for y in engine.ET.parse(f).getroot().iter()
                       if y.tag.casefold()=="item" and y.get("identifier","").casefold()=="safs"), None)
        aliases = {"safs", *(norm_name(prefab.get(a,"")) for a in ("nameidentifier","descriptionidentifier"))} if prefab is not None else {"safs"}
        aliases.discard("")
        name_fields = {k: v for k, v in fields.items()
                       if ("name" in k and any(norm_name(k.split(".")[-1]) == a for a in aliases))}
        description_fields = {k: v for k,v in fields.items()
                              if ("description" in k and any(norm_name(k.split(".")[-1]) == a for a in aliases))}
        # A branded item name "SAFS" is supported in a Chinese build, but an
        # English-only description is not. Read actual parsed keys/structure.
        localized = {"name": any(re.search(r"[\u3400-\u9fff]", v) or norm_name(v)=="safs" for v in name_fields.values()),
                     "description": any(re.search(r"[\u3400-\u9fff]", v) for v in description_fields.values())}
        checks.update({"safs_registered_version": native["declared_mod_version"], "zh_xml_keys": localized,
                       "actual_name_keys":sorted(name_fields),"actual_description_keys":sorted(description_fields),
                       "related_key_shapes": sorted(k for k in fields if "safs" in k)[:40],
                       "localized_file_sha256": engine.digest(cn[0].read_bytes())})
    rec["gear_static_receipt"] = checks

def ask(send, poll, snapshot, key, lua, seconds=9):
    # Independent split output; ConPTY echo of the submitted Lua is not a marker.
    at = len(snapshot())
    send("lua local ok,r=pcall(function() " + lua + """ end); print([[QYZ_GEAR_]]..[[EVIDENCE_]]..[[{key}=]]..tostring(ok)..[[|]]..tostring(r))""".format(key=key))
    p = re.compile(re.escape(PREFIX + key + "=") + r"(true|false)\|([^\r\n]*)")
    if not poll(lambda t: bool(p.search(t[at:])), seconds):
        raise ValueError(f"no independent engine output for {key}")
    match = p.findall(snapshot()[at:])[-1]
    if match[0] != "true":
        raise ValueError(f"native API receipt {key} failed: {match[1][:420]}")
    return match[1].strip()

def target_literal():
    return "[[" + settings["expected_target"] + "]]"

def probe_round(send, poll, snapshot, rec, reload_mode):
    t = target_literal()
    mark = "[[" + MARK + "]]"
    evidence = {"variant": settings["variant"], "target": settings["expected_target"],
                "status": "BLOCKED", "route": "official engine shop stock + separately console-issued suit + native equip + exact save reload",
                "actual_purchase": "NOT_RUN", "actual_fabrication": "NOT_RUN", "autonomous_AI_equipping": "NOT_RUN",
                "graphical_client": "NOT_RUN", "player_or_live_steam_changed": False}
    rec["gear_economy_observation"] = evidence
    def call(label, body, seconds=9):
        return ask(send, poll, snapshot, label, body, seconds=seconds)
    try:
        send("enablecheats")
        mode = call("ROLE", "return tostring(SERVER)..[[|]]..tostring(Game.IsSingleplayer)..[[|]]..tostring(Submarine.MainSub~=nil)")
        evidence["standalone_context"] = mode
        if mode != "true|false|true":
            raise ValueError("invalid dedicated server runtime context")
        if reload_mode:
            after = call("RELOAD", "local n=0; local ms=Submarine.MainSub; for it in Item.ItemList do if it.Submarine==ms and it.HasTag(" + mark + ") and string.lower(tostring(it.Prefab.Identifier))==" + t + " then n=n+1 end end; return n")
            evidence["marked_suit_in_actual_reloaded_ship"] = int(after)
            if after != "1":
                raise ValueError("evidence item not uniquely present after exact save reload; no re-spawn allowed")
            evidence["status"] = "PASS_NATIVE_PERSISTENCE"
            return
        # Read the generated current location and native in-stock retail quantity;
        # do not create stock, modify prices, commit a transaction or inject an NPC.
        try:
            stock = call("STOCK", "local gm=Game.GameSession.GameMode; local loc=gm.Map.CurrentLocation; local out={}; "
                         "for s in loc.Stores do for row in s.Stock do "
                         "if string.lower(tostring(row.ItemPrefab.Identifier))==" + t + " and row.Quantity>0 then "
                         "local ok,pr=pcall(function() return s.GetAdjustedItemBuyPrice(row.ItemPrefab) end); if not ok then ok,pr=pcall(function() return s.GetAdjustedItemBuyPrice(row.ItemPrefab,nil,true) end) end; table.insert(out,tostring(s.Identifier)..[[:]]..tostring(row.Quantity)..[[:]]..tostring(ok and pr or [[NA]])) end end end; "
                         "return tostring(loc.Type.Identifier)..[[|]]..table.concat(out,[[,]])")
            kind, pairs = stock.split("|", 1)
            evidence["current_generated_location_type"] = kind
            evidence["live_native_offer"] = [{"store": row.split(":")[0], "stock": int(row.split(":")[1]), "buy_price": int(row.split(":")[2])}
                                             for row in pairs.split(",") if re.fullmatch(r"[\w.-]+:\d+:-?\d+", row)]
            if not any(x["stock"] > 0 and x["buy_price"] > 0 for x in evidence["live_native_offer"]):
                evidence["stock_gate"] = "NOT_OBSERVED_AT_THIS_FIXTURE_OUTPOST"
            else:
                evidence["stock_gate"] = "PASS_ACTUAL_STORE"
        except (ValueError, TypeError, IndexError) as stock_error:
            evidence['stock_gate'] = 'OBSERVER_UNVERIFIED'
            evidence['stock_observer_reason'] = str(stock_error)
        call("FIND", "QYZFindGearBot=function() for c in Character.CharacterList do if tostring(c.Name)==[[" + BOT + "]] then return c end end end;return [[ready]]")
        send("disablecrewai")
        send("spawncharacter mechanic inside 1 true " + BOT)
        time.sleep(4)
        bot = call("BOT", "local c=QYZFindGearBot();return tostring(c~=nil and c.IsBot and not c.IsDead and c.CurrentHull~=nil and c.Submarine==Submarine.MainSub)..[[|]]..(c and tostring(c.TeamID) or [[missing]])")
        evidence["actual_test_bot"] = bot
        if bot not in {"true|Team1", "true|1", "true|CharacterTeamType.Team1"}:
            raise ValueError("no named, living allied bot inside the actual main vessel")
        stage = call("ISSUE", "local c=QYZFindGearBot(); local p=nil; local wanted=" + t + "; "
                     "for a in ItemPrefab.Prefabs do if string.lower(tostring(a.Identifier))==wanted then p=a;break end end; "
                     "if p==nil then return [[registry_absent]] end; "
                     "Entity.Spawner.AddItemToSpawnQueue(p,c.Inventory,nil,nil,function(e) QYZIssuedSuit=e end); "
                     "return [[queued_real_prefab]]")
        evidence["runtime_registered_exact_prefab_and_issue"] = stage
        if stage != "queued_real_prefab":
            raise ValueError("target item absent from live engine prefab registry; no interchangeable substitute")
        time.sleep(3)
        delivered = call("ISSUED", "local i=QYZIssuedSuit;local c=QYZFindGearBot();"
                         "return tostring(i~=nil and i.ParentInventory==c.Inventory and string.lower(tostring(i.Prefab.Identifier))==" + t + ")")
        evidence["engine_issue_callback_with_exact_bot_inventory"] = delivered == "true"
        if delivered != "true":
            raise ValueError("native fixture delivery did not reach the selected allied bot")
        equip = call("EQUIP", "local c=QYZFindGearBot(); local inv=c.Inventory;local slot=inv.FindLimbSlot(InvSlotType.OuterClothes); local i=nil; "
                     "for v in inv.AllItems do if string.lower(tostring(v.Prefab.Identifier))==" + t + " then i=v;break end end; "
                     "if not i then return [[no_fixture_suit]] end; if inv.GetItemInLimbSlot(InvSlotType.OuterClothes)~=i then "
                     "if not inv.TryPutItem(i,slot,true,false,c,true,false) then return [[native_refusal]] end end; "
                     "if inv.GetItemInLimbSlot(InvSlotType.OuterClothes)~=i then return [[still_not_equipped]] end; "
                     "i.AddTag(" + mark + "); QYZGearFixture=i;return [[equipped]]")
        evidence["native_wear_slot"] = equip
        if equip != "equipped":
            raise ValueError("native outer-clothes slot did not accept and hold the test suit")
        aboard = call("SHIP", "local c=QYZFindGearBot();local i=QYZGearFixture; i.Drop(c,true,true);return tostring(i.ParentInventory==nil and i.CurrentHull~=nil and i.Submarine==Submarine.MainSub and i.HasTag(" + mark + "))")
        evidence["marked_fixture_stowed_as_maritime_loose_cargo"] = aboard == "true"
        if aboard != "true":
            time.sleep(1)
            aboard = call("SHIP_RECHECK", "local i=QYZGearFixture;return tostring(i.ParentInventory==nil and i.CurrentHull~=nil and i.Submarine==Submarine.MainSub and i.HasTag(" + mark + "))")
            evidence["marked_fixture_stowed_as_maritime_loose_cargo"] = aboard == "true"
        if aboard != "true":
            raise ValueError("equipped suit did not persist as a marked native item aboard the main ship after normal drop")
        sv = call("SAVE", "local g=Game.GameSession;local n=[[Barotrauma.SubmarineInfo]];if not LuaUserData.IsRegistered(n) then LuaUserData.RegisterType(n) end;local si=LuaUserData.CreateStatic(n,true);g.SubmarineInfo=si(Submarine.MainSub);local u=[[Barotrauma.SaveUtil]];if not LuaUserData.IsRegistered(u) then LuaUserData.RegisterType(u) end;local s=LuaUserData.CreateStatic(u);s.SaveGame(g.DataPath,false);return [[native_save_called]]", 15)
        if sv != "native_save_called":
            raise ValueError("native save method not confirmed")
        evidence["native_save_method_returned"] = True
        evidence["status"] = "PASS_EQUIP_AND_SAVE_WITH_STOCK" if evidence.get("stock_gate") == "PASS_ACTUAL_STORE" else "PARTIAL_NO_REAL_STOCK_OFFER"
    except (ValueError, KeyError, IndexError, TypeError) as error:
        evidence["reason"] = str(error)
    finally:
        if not reload_mode:
            send("enablecrewai")

def run_server(server, artifacts, sub, rec, reload_save=None, campaign_seed=None):
    mode = bool(reload_save)
    def observe(send,poll,snapshot,local):
        probe_round(send,poll,snapshot,local,mode)
    try:
        return original_run(server, artifacts, sub, rec, reload_save=reload_save,
                            campaign_seed=campaign_seed, diagnostic_round_observer=observe)
    finally:
        if "gear_economy_observation" in rec:
            engine.save(artifacts, "gear-reload.json" if mode else "gear-fresh.json",
                        {"reference_b0_sha256": B0, "target_game": engine.EXPECTED, **rec["gear_economy_observation"]})
        rec["obsolete_hide_overlap_log_lines"] = [line for line in (artifacts / ("server-reload-conpty.log" if mode else "server-conpty.log")).read_text(errors="replace").splitlines() if HIDE_UNREACHABLE.search(line)] if (artifacts / ("server-reload-conpty.log" if mode else "server-conpty.log")).exists() else []

if __name__ == "__main__":
    engine.materialize = materialize
    engine.run_server = run_server
    sys.exit(engine.main())
