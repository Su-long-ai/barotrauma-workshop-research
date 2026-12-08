"""Bounded server-side attribution of original onboard device repair on frozen B0.

Writes only Windows-hosted GitHub runner scratch. No extra content package, no
third-party file patch, no call to Repairable.StartRepairing from the probe.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import time
import types
from pathlib import Path

B0_SHA = "3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad"
HELPER_SHA = "60890d66644d370dc6e7962201cbc01f460b893e"
PROFILE = Path("release/steam-ready-v1/profiles/QYZ_ONE_CLICK_PREPLAY_EXPANDED_B0_V1.xml")
SHIPS = (("bastion", "Bastion F 1.06", "3850067179"), ("d15", "[LRSS] D-15歼星舰", "3116931023"))
KEY = "QYZ_CREW_REPAIR_"
FIELDS = ("device_id", "identifier", "same_main", "device_hull", "condition_raw",
          "condition_pct", "threshold", "bot_id", "is_bot", "team",
          "bot_hull", "is_off", "fixer_id", "fixer_action", "selected_id",
          "objective", "item_full", "device_removed", "bot_dead", "order")
INTS = {"device_id", "device_hull", "bot_id", "bot_hull", "fixer_id", "selected_id"}
NUMS = {"condition_raw", "condition_pct", "threshold"}
BOOL = {"same_main", "is_bot", "is_off", "item_full", "device_removed", "bot_dead"}
DEVICE = re.compile(r"^[a-z0-9_][a-z0-9_.-]{0,95}$")
KNOWN_DEVICE = {"junctionbox", "heavyjunctionbox", "mediumjunctionbox", "smalljunctionbox",
                "smallpump", "pump", "largepump"}


def parse_row(body):
    parts = body.split("|")
    if len(parts) != len(FIELDS):
        raise ValueError("short or malformed independently printed repair row")
    out = {}
    for name, value in zip(FIELDS, parts):
        if name in INTS:
            out[name] = int(value) if re.fullmatch(r"[0-9]+", value) else None
        elif name in NUMS:
            try:
                n = float(value)
                out[name] = n if math.isfinite(n) else None
            except ValueError:
                out[name] = None
        elif name in BOOL:
            out[name] = {"true": True, "false": False}.get(value)
        else:
            out[name] = value
    return out


def evaluate(pristine, damaged, control, active, mode):
    base = (pristine, damaged, control)
    entity = pristine["device_id"]
    bot = pristine["bot_id"]
    def bound(row):
        return (entity is not None and entity > 0 and row["device_id"] == entity
                and row["identifier"] == pristine["identifier"] and row["same_main"] is True
                and row["device_hull"] == pristine["device_hull"] and row["device_hull"] not in {None, 0}
                and row["device_removed"] is False and bot is not None and bot > 0 and row["bot_id"] == bot
                and row["is_bot"] is True and row["bot_dead"] is False and row["team"] in {"Team1", "1"}
                and row["condition_pct"] is not None and row["condition_raw"] is not None
                and row["threshold"] == pristine["threshold"] and row["threshold"] is not None)
    if not all(bound(r) for r in (*base, *active)):
        return {"status": "INCONCLUSIVE_IDENTITY", "reason": "same extant main-sub device and allied named bot not jointly observed"}
    if (not all(r["is_off"] is True and r["fixer_id"] == 0 and r["order"] == "none" for r in base)
            or damaged["condition_pct"] >= pristine["condition_pct"] - 30
            or damaged["condition_raw"] >= pristine["condition_raw"]
            or abs(control["condition_pct"] - damaged["condition_pct"]) > 2
            or control["condition_pct"] >= damaged["threshold"]):
        return {"status": "INCONCLUSIVE_CONTROL", "reason": "injected decline and quiet below-threshold AI-off negative control not both established"}
    expected_order = "none" if mode == "autonomous" else "repairsystems"
    def attributed(row):
        return (row["is_off"] is False and row["order"] == expected_order and row["fixer_id"] == bot
                and row["selected_id"] == entity and row["fixer_action"] in {"Repair", "1", "FixActions.Repair"})

    hits = sum(attributed(row) for row in active)
    pairs = [(p, q) for p, q in zip(active, active[1:]) if attributed(p) and attributed(q)
             and q["condition_pct"] > p["condition_pct"] + 1 and q["condition_raw"] > p["condition_raw"] + .1]
    # Require both live attribution during a climb and recovery to a useful
    # threshold, not merely a selected item, tool use, or a log statement.
    if pairs and active and active[-1]["order"] == expected_order and (
            active[-1]["condition_pct"] >= control["condition_pct"] + 25
            and active[-1]["condition_pct"] >= min(85, damaged["threshold"])):
        final = active[-1]
        first, second = pairs[0]
        return {"status": "PASS_SERVER_AUTONOMOUS_REPAIR" if mode == "autonomous" else "PASS_SERVER_ORDERED_REPAIR",
                "attributed_samples": hits, "during_repair_pct": [first["condition_pct"], second["condition_pct"]],
                "before_damage_pct": pristine["condition_pct"], "damage_control_pct": control["condition_pct"],
                "recovered_pct": final["condition_pct"]}
    return {"status": "INCONCLUSIVE_NO_ATTRIBUTED_RECOVERY", "attributed_samples": hits,
            "reason": "no paired same-bot Repair and equipment condition recovery through threshold"}


class Wire:
    def __init__(self, send, poll, snapshot):
        self.send, self.poll, self.snapshot = send, poll, snapshot

    def lua(self, key, code, result="tostring(ok)", seconds=12):
        if not re.fullmatch(r"[A-Z0-9]+", key):
            raise ValueError("unsafe phase marker")
        offset = len(self.snapshot())
        marker = KEY + key + "="
        pattern = re.compile(re.escape(marker) + r"([^\r\n]*?)\|END")
        # Command echo cannot emit the joined marker.
        self.send("lua " + code + "; print([[QYZ_CREW_]]..[[REPAIR_" + key
                  + "=]]..(" + result + ")..[[|END]])")
        if not self.poll(lambda text: bool(pattern.search(text[offset:])), seconds):
            raise ValueError("no live readback for " + key)
        return pattern.findall(self.snapshot()[offset:])[-1]

    def crew_toggle(self, off):
        offset = len(self.snapshot())
        expected = "Crew AI " + ("disabled" if off else "enabled")
        self.send("disablecrewai" if off else "enablecrewai")
        if not self.poll(lambda log: bool(re.search(r"^\s*" + expected + r"\s*$", log[offset:], re.M)), 12):
            raise ValueError("the actual debug console did not acknowledge " + expected)
        return expected

    def install(self, key, statement):
        out = self.lua(key, "local ok,err=pcall(function() " + statement + " end)",
                       "tostring(ok)..[[|]]..(ok and [[ok]] or string.sub(tostring(err),1,200))")
        if not out.startswith("true|"):
            raise ValueError(key + " install failed: " + out)


def probe(send, poll, snapshot, rec):
    audit = {"status": "INCONCLUSIVE", "negative_control_s": 4,
             "damage_action": "single scripted downward Condition assignment to 24% once",
             "script_writes_no_health_recovery": True, "script_calls_no_repair_method": True,
             "stock_job_loadout_only": True, "created_items": 0, "diagnostic_actor_verified": False,
             "diagnostic_damage_injected": False,
             "scope": "single named allied diagnostic NPC, short-distance native AI, Windows dedicated B0; not player single-player GUI",
             "vessel_samples": {}, "active_samples": []}
    rec["crew_device_repair"] = audit
    w = Wire(send, poll, snapshot)

    def sample(key):
        return parse_row(w.lua(key, "local data=QYZR.row()", "data"))

    try:
        send("enablecheats")
        audit["engine_ai_off_ack"] = w.crew_toggle(True)
        w.install("INIT", "QYZR={ship=Submarine.MainSub,off=true}; assert(QYZR.ship~=nil)")
        w.install("AVAIL", "local ok,t=pcall(function() return HumanAIController or "
                  "LuaUserData.CreateStatic([[Barotrauma.HumanAIController]]) end); if ok and t then QYZR.human=t end")
        audit["static_ai_flag_accessible"] = w.lua("FLAG", "local ok,v=pcall(function() "
            "return QYZR.human.DisableCrewAI end); local yes=ok and v==true; if not yes then QYZR.human=nil end",
            "tostring(yes)") == "true"
        w.install("SAFE", "QYZR.val=function(f) local ok,v=pcall(f); if ok and v~=nil then return tostring(v) end; return [[na]] end")
        w.install("ITEMS", "QYZR.items={}; for i in Item.ItemList do "
                  "if i.Submarine==QYZR.ship and i.CurrentHull~=nil and i.ParentInventory==nil then "
                  "local id=string.lower(tostring(i.Prefab.Identifier)); "
                  "if QYZR.items[id]==nil then QYZR.items[id]={} end; "
                  "table.insert(QYZR.items[id],i) end end")
        for idx, prefab in enumerate(sorted(KNOWN_DEVICE)):
            counts = w.lua(f"N{idx}", "local t=QYZR.items[ [[" + prefab + "]] ]; local n=t and #t or 0",
                           "tostring(n)")
            audit["vessel_samples"][prefab] = int(counts)
        w.install("CHOOSE", "QYZR.pick=function(id,skill) local all=QYZR.items[id] or {}; "
                  "for _,i in ipairs(all) do if i.ConditionPercentage>=80 then for r in i.Repairables do "
                  "if r.RepairThreshold>=50 then for s in r.RequiredSkills do if tostring(s.Identifier)==skill then "
                  "if QYZR.item==nil or i.ID<QYZR.item.ID then QYZR.item=i; QYZR.rep=r end end end end end end end end")
        chosen = None
        prefs = (("junctionbox", "engineer", "electrical"), ("heavyjunctionbox", "engineer", "electrical"),
                 ("mediumjunctionbox", "engineer", "electrical"), ("smalljunctionbox", "engineer", "electrical"),
                 ("smallpump", "mechanic", "mechanical"), ("pump", "mechanic", "mechanical"),
                 ("largepump", "mechanic", "mechanical"))
        for idx, (prefab, job, skill) in enumerate(prefs):
            if audit["vessel_samples"][prefab] and "true" == w.lua(
                    f"P{idx}", "QYZR.pick([[" + prefab + "]],[[" + skill + "]]); local n=QYZR.item~=nil", "tostring(n)"):
                chosen = (prefab, job, skill)
                break
        if not chosen:
            raise ValueError("no healthy native electrical junction box or mechanical pump matching test job")
        audit["target_prefab"], audit["actor_job"], audit["native_required_skill"] = chosen
        send("spawncharacter " + chosen[1] + " inside 1 true QYZCrewRepairBot")
        time.sleep(3)
        w.install("BOT", "for c in Character.CharacterList do if tostring(c.Name)==[[QYZCrewRepairBot]] then "
                  "if QYZR.bot~=nil then error([[duplicate diagnostic name]]) end; QYZR.bot=c end end; "
                  "assert(QYZR.bot~=nil and QYZR.bot.IsBot and not QYZR.bot.IsDead)")
        audit["diagnostic_actor_verified"] = True
        audit["actor_spawn_equipment"] = w.lua("GEAR", "local g={}; for i in QYZR.bot.Inventory.AllItems do "
                                               "table.insert(g,tostring(i.Prefab.Identifier)) end; table.sort(g)", "table.concat(g,[[,]])").split(",")
        # Diagnostic placement near the true item; AI itself must acquire/use
        # an actual stock tool and complete work, not solve long-haul routing here.
        if w.lua("NEAR", "QYZR.bot.TeleportTo(QYZR.item.WorldPosition); "
                 "local ok=QYZR.bot.CurrentHull==QYZR.item.CurrentHull", "tostring(ok)") != "true":
            raise ValueError("diagnostic bot and original device not in same hull")
        w.install("VALUES1", "QYZR.read=function() local b=QYZR.bot; local i=QYZR.item; local r=QYZR.rep; "
                  "local v=QYZR.val; local d={}; local function a(f) table.insert(d,v(f)) end; "
                  "a(function() return i.ID end); a(function() return i.Prefab.Identifier end); "
                  "a(function() return i.Submarine==QYZR.ship and Submarine.MainSub==QYZR.ship end); "
                  "a(function() return i.CurrentHull.ID end); a(function() return i.Condition end); "
                  "a(function() return i.ConditionPercentage end); a(function() return r.RepairThreshold end); "
                  "a(function() return b.ID end); a(function() return b.IsBot end); "
                  "a(function() return b.TeamID end); a(function() return b.CurrentHull.ID end); "
                  "a(function() if QYZR.human~=nil and QYZR.human.DisableCrewAI~=nil then "
                  "return QYZR.human.DisableCrewAI end; return QYZR.off end); return d end")
        w.install("VALUES2", "QYZR.row=function() local b=QYZR.bot; local i=QYZR.item; local r=QYZR.rep; "
                  "local v=QYZR.val; local d=QYZR.read(); local function a(f) table.insert(d,v(f)) end; "
                  "a(function() return r.CurrentFixer and r.CurrentFixer.ID or 0 end); "
                  "a(function() return r.CurrentFixerAction end); a(function() return b.SelectedItem and b.SelectedItem.ID or 0 end); "
                  "a(function() return b.AIController.ObjectiveManager.CurrentObjective.Identifier end); "
                  "a(function() return i.IsFullCondition end); a(function() return i.Removed end); "
                  "a(function() return b.IsDead end); "
                  "a(function() local o=b.AIController.ObjectiveManager.CurrentOrder; return o==nil and [[none]] or o.Identifier end); "
                  "return table.concat(d,[[|]]) end")
        pristine = sample("PRISTINE")
        audit["pristine"] = pristine
        if pristine["identifier"] != chosen[0] or any(pristine[x] is None for x in ("condition_raw", "condition_pct", "threshold")):
            raise ValueError("selected native item identity and quantitative state not verified before damage")
        if pristine["condition_pct"] < 80 or pristine["condition_pct"] > 125:
            raise ValueError("device is not at the expected healthy starting condition")
        if pristine["is_off"] is not True or pristine["fixer_id"] != 0 or pristine["order"] != "none":
            raise ValueError("AI-off/no-fixer/no-issued-order starting state not established")
        if w.lua("INJECT", "local b=QYZR.item.Condition; QYZR.item.Condition=QYZR.item.MaxCondition*0.24; "
                 "local ok=QYZR.item.Condition<b", "tostring(ok)") != "true":
            raise ValueError("single downward diagnostic condition injection did not change device")
        audit["diagnostic_damage_injected"] = True
        damaged = sample("DAMAGED")
        time.sleep(4)
        control = sample("CONTROL")
        audit["damaged"], audit["ai_off_control"] = damaged, control
        if evaluate(pristine, damaged, control, [], "autonomous")["status"] in {"INCONCLUSIVE_IDENTITY", "INCONCLUSIVE_CONTROL"}:
            raise ValueError("AI-off negative control rejected")
        audit["engine_ai_on_ack"] = w.crew_toggle(False)
        w.install("RESUME", "QYZR.off=false; " + (("assert(QYZR.human.DisableCrewAI==false)") if audit["static_ai_flag_accessible"] else "QYZR.human=nil"))
        active = audit["active_samples"]
        for n in range(72):
            row = sample(f"A{n}")
            active.append(row)
            result = evaluate(pristine, damaged, control, active, "autonomous")
            if result["status"].startswith("PASS"):
                audit.update(result)
                break
            time.sleep(.55)
        else:
            audit.update(result)
        audit["autonomous_result"] = dict(result)

        # Preserve the autonomous verdict, then test the normal single-player
        # "Repair Systems" order as a separate causal trial. Ordered success
        # must never be reported as autonomous success.
        if not result["status"].startswith("PASS"):
            audit["ordered_samples"] = []
            audit["ordered_ai_off_ack"] = w.crew_toggle(True)
            w.install("ORDERPAUSE", "QYZR.off=true; " +
                      (("assert(QYZR.human.DisableCrewAI==true)") if audit["static_ai_flag_accessible"] else "QYZR.human=nil"))
            if w.lua("ORDERINJECT", "local b=QYZR.item.Condition; QYZR.item.Condition=QYZR.item.MaxCondition*0.24; "
                     "local ok=QYZR.item.Condition<b or QYZR.item.ConditionPercentage<=25", "tostring(ok)") != "true":
                raise ValueError("ordered fallback condition injection did not establish damaged device")
            ordered_damaged = sample("ORDERDAMAGED")
            time.sleep(2)
            ordered_control = sample("ORDERCONTROL")
            audit["ordered_damaged"], audit["ordered_ai_off_control"] = ordered_damaged, ordered_control
            if evaluate(pristine, ordered_damaged, ordered_control, [], "ordered")["status"] in {
                    "INCONCLUSIVE_IDENTITY", "INCONCLUSIVE_CONTROL"}:
                raise ValueError("ordered fallback AI-off control rejected")

            audit["ordered_ai_on_ack"] = w.crew_toggle(False)
            w.install("ORDERRESUME", "QYZR.off=false; " +
                      (("assert(QYZR.human.DisableCrewAI==false)") if audit["static_ai_flag_accessible"] else "QYZR.human=nil"))
            order_ack = w.lua(
                "ORDER",
                "local p=OrderPrefab.Prefabs[[repairsystems]]; assert(p~=nil); "
                "local o=p.CreateInstance(OrderPrefab.OrderTargetType.Entity,QYZR.bot); assert(o~=nil); "
                "o=o.WithTargetEntity(QYZR.item); QYZR.bot.SetOrder(o,true,false,true); "
                "local cur=QYZR.bot.AIController.ObjectiveManager.CurrentOrder; "
                "local ok=cur~=nil and tostring(cur.Identifier)==[[repairsystems]]",
                "tostring(ok)")
            audit["ordered_order_ack"] = order_ack == "true"
            if not audit["ordered_order_ack"]:
                raise ValueError("Repair Systems order was not visible as the bot current order")

            ordered = audit["ordered_samples"]
            ordered_result = None
            for n in range(96):
                row = sample(f"O{n}")
                ordered.append(row)
                ordered_result = evaluate(pristine, ordered_damaged, ordered_control, ordered, "ordered")
                if ordered_result["status"].startswith("PASS"):
                    break
                time.sleep(.55)
            audit["ordered_result"] = dict(ordered_result or {"status": "INCONCLUSIVE_NO_ORDERED_SAMPLES"})
            if ordered_result and ordered_result["status"].startswith("PASS"):
                audit.update(ordered_result)
    except (ValueError, IndexError, TypeError, OverflowError) as exc:
        audit["reason"] = str(exc)
    finally:
        send("enablecrewai")


def load_frozen_engine():
    """Insert only the diagnostic callback into the byte-verified authored helper."""
    import hashlib

    p = Path("scripts/preplay_exact_server.py")
    raw = subprocess.check_output(["git", "cat-file", "blob", "HEAD:" + p.as_posix()])
    if hashlib.sha256(raw).hexdigest() != "3c18070ea26f8c09835b0893f72bf1f9a8dfbf8bf2d110b280fe3d64a4410edd":
        raise ValueError("the reused runner driver does not match immutable original")
    source = raw.decode("utf-8")
    edits = (
        ("campaign_seed=None):\n    from winpty import PtyProcess",
         "campaign_seed=None, diagnostic_round_observer=None):\n    from winpty import PtyProcess"),
        ("        for _ in range(20):\n            time.sleep(1)",
         "        if diagnostic_round_observer is not None:\n"
         "            diagnostic_round_observer(send, poll, snapshot, rec)\n"
         "        for _ in range(20):\n            time.sleep(1)"),
    )
    for old, new in edits:
        if source.count(old) != 1:
            raise ValueError("frozen helper hook insertion is ambiguous")
        source = source.replace(old, new, 1)
    mod = types.ModuleType("qyz_frozen_exact_server")
    mod.__file__ = str(p)
    exec(compile(source, str(p), "exec"), mod.__dict__)
    return mod


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", type=Path, required=True)
    parser.add_argument("--steamcmd", type=Path, required=True)
    parser.add_argument("--library", type=Path, required=True)
    parser.add_argument("--artifacts", type=Path, required=True)
    parser.add_argument("--lock", type=Path, required=True)
    args = parser.parse_args()
    if (os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("RUNNER_OS") != "Windows"
            or os.environ.get("GITHUB_REPOSITORY") != "Su-long-ai/barotrauma-workshop-research"
            or os.environ.get("GITHUB_REF") != "refs/heads/audit/b0-crew-repair"):
        raise SystemExit("the actual game probe is limited to the dedicated hosted Windows test branch")
    root = Path(os.environ["RUNNER_TEMP"]).resolve()
    if any(not p.resolve().is_relative_to(root) or p.resolve() == root
           for p in (args.server, args.steamcmd, args.library, args.artifacts)):
        raise SystemExit("all server processes, downloads and writable paths must be under fresh runner scratch")
    store = args.artifacts.resolve()
    server = args.server.resolve()
    engine = load_frozen_engine()
    receipt = engine.metadata("b0_crew_repair")
    receipt.update({"status": "INCONCLUSIVE", "diagnostic_source_git_sha": os.environ.get("GITHUB_SHA"),
                    "helper_source_git_sha": HELPER_SHA, "campaign_input_seed": "QYZ-FLEETPAIR-01",
                    "client_and_gameplay": "PLAYER_CLIENT_NOT_RUN", "cases": []})
    try:
        if receipt["checked_out_sha"] != HELPER_SHA:
            raise ValueError("wrong immutable runtime helper checkout")
        compiled = json.loads(args.lock.read_text("utf-8"))
        raw = subprocess.check_output(["git", "cat-file", "blob", "HEAD:" + PROFILE.as_posix()])
        entries, ids, info = engine.profile(PROFILE, raw)
        receipt.update(info)
        if info["profile_file_sha256"] != B0_SHA or len(ids) != 15 or len(entries) != 22:
            raise ValueError("B0 profile hash/shape mismatch")
        engine.materialize(server, args.library.resolve(), args.steamcmd.resolve(), entries, receipt)
        actual_payloads, bound = engine.package_payloads(server, receipt)
        receipt["package_payload_fingerprints"] = actual_payloads
        named = {r["folder"]: {k: v for k, v in r.items() if k != "folder"} for r in actual_payloads}
        historical_tree = compiled["package_payloads"]
        current_tree = {**historical_tree, **compiled["revalidated_current"]["changed_workshop_entries"]}
        receipt["diff_from_historical"] = sorted(k for k in named.keys() | historical_tree.keys()
                                                  if named.get(k) != historical_tree.get(k))
        receipt["diff_from_current"] = sorted(k for k in named.keys() | current_tree.keys()
                                               if named.get(k) != current_tree.get(k))
        if (len(named) != 21 or named != current_tree
                or receipt["server_exe_sha256"] != compiled["server_exe_sha256"]
                or receipt["materialized_config_sha256"] != compiled["materialized_config_sha256"]):
            raise ValueError("exact qualified Windows package tree, binary or config drift; no behavior claim")
        receipt["exact_qualified_windows_inputs_match"] = True
        for key, ship, package in SHIPS:
            out = store / key
            out.mkdir(parents=True, exist_ok=False)
            rr = {"ship": ship, "public_package": package}
            receipt["cases"].append(rr)
            try:
                saved = engine.run_server(server, out, ship, rr, campaign_seed=receipt["campaign_input_seed"],
                                          diagnostic_round_observer=probe)
                rr["round_status"] = "PASS_TRUE_NAMED_NEW_CAMPAIGN_NORMAL_EXIT"
                # Avoid reusing the first fresh round save on the next fresh
                # process; only use the new engine-verified runner save.
                if saved is None:
                    raise ValueError("no new named save was bound")
                archive = engine.file_receipt(saved)
                if archive != rr["fresh_campaign_save_receipts"][0]:
                    raise ValueError("pristine process output save changed before optional re-use")
                if key == "d15":
                    rr["reloaded_save_input"] = archive
                    r_reload = rr["clean_process_reload"] = {}
                    engine.run_server(server, out, ship, r_reload,
                                      reload_save={**archive, "verified_path": str(saved.resolve())})
                    rr["reload_status"] = "PASS_SAME_NEW_D15_SAVE_NORMAL_EXIT"
                saved.replace(saved.with_name("qyz-crew-scenario-" + key + ".private-runner-save"))
            except (OSError, ValueError, RuntimeError) as exc:
                if rr.get("round_status") == "PASS_TRUE_NAMED_NEW_CAMPAIGN_NORMAL_EXIT":
                    rr["reload_status"] = "INCONCLUSIVE"
                else:
                    rr["round_status"] = "INCONCLUSIVE"
                rr["reason"] = str(exc)
            finally:
                engine.save(out, "case.json", rr)
        receipt["post_probe_source_drift"] = [p.relative_to(server).as_posix() for p, sha in bound
                                             if not p.is_file() or engine.file_receipt(p)["sha256"] != sha]
        if (len(receipt["cases"]) == 2 and not receipt["post_probe_source_drift"]
                and receipt["cases"][1].get("reload_status") == "PASS_SAME_NEW_D15_SAVE_NORMAL_EXIT"
                and all(r["round_status"] == "PASS_TRUE_NAMED_NEW_CAMPAIGN_NORMAL_EXIT"
                        for r in receipt["cases"])):
            repair_statuses = [r.get("crew_device_repair",{}).get("status") for r in receipt["cases"]]
            if all(s == "PASS_SERVER_AUTONOMOUS_REPAIR" for s in repair_statuses):
                receipt["status"] = "PASS_B0_BOTH_VESSELS_BOUNDED_AUTONOMOUS_DEVICE_REPAIR"
            elif all(s in {"PASS_SERVER_AUTONOMOUS_REPAIR", "PASS_SERVER_ORDERED_REPAIR"} for s in repair_statuses):
                receipt["status"] = "PASS_B0_BOTH_VESSELS_BOUNDED_DEVICE_REPAIR_WITH_ORDERED_FALLBACK"
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        receipt["reason"] = str(exc)
    engine.save(store, "B0_CREW_DEVICE_REPAIR.json", receipt)
    for r in receipt["cases"]:
        repair = r.get("crew_device_repair", {})
        print(json.dumps({
            "ship": r.get("ship"), "round": r.get("round_status"), "reload": r.get("reload_status"),
            "repair": repair.get("status"),
            "autonomous": repair.get("autonomous_result", {}).get("status"),
            "ordered": repair.get("ordered_result", {}).get("status"),
            "ordered_order_ack": repair.get("ordered_order_ack"),
            "target_prefab": repair.get("target_prefab"),
            "actor_job": repair.get("actor_job"),
            "autonomous_samples": len(repair.get("active_samples", [])),
            "ordered_samples": len(repair.get("ordered_samples", [])),
            "reason": r.get("reason") or repair.get("reason")},
            ensure_ascii=True), flush=True)
    print(receipt["status"], receipt.get("reason", ""), flush=True)
    return int(not receipt["status"].startswith("PASS_"))


if __name__ == "__main__":
    raise SystemExit(main())
