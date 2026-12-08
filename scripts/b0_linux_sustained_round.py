#!/usr/bin/env python3
"""Probe exact candidate vessels in one isolated GitHub-hosted Linux runner.

Requires the preplay_exact_server.py dependency/materialization gate. Only the
dedicated process instantiated by this script is ever stopped. No game client
or Steam owner credentials; saves/logs are isolated and never pushed.
"""
import math
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
import unicodedata
from xml.etree import ElementTree as ET

import pexpect

ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b[=>]")
CURSOR = re.compile(r"\x1b\[6n")
STARTUP = re.compile(r"^\s*Server started\s*$", re.M | re.I)
SELECTED = re.compile(r"^\s*Selected sub(?:marine)?:\s*(.*?)\s*$", re.M | re.I)
ROUND_SUB = re.compile(r"^\s*Submarine:\s*(.*?)\s*$", re.M | re.I)
ROUND = re.compile(r"^\s*Round started[.!]?\s*$", re.M | re.I)
SEEDS = re.compile(r"^\s*Level seed:\s*(\S+)\s*$", re.M | re.I)
READY = re.compile(r"\bLuaCsForBarotrauma loaded\b", re.I)
CS_RUNNING = re.compile(r"\bLuaCs running state entered\b[^\n]*CSharp is enabled", re.I)
COMPILED = re.compile(r"\bCompiling assembly for \S+.* in ContentPackage\b", re.I)
CS_ACTIVATED = re.compile(r"\[SV\]\s*-\s*Instantiating\s+\S+Plugin\b", re.I)
LUA_RUNNING = re.compile(r"\[SV\]\s+\[Lua\]\s+- Run [^\r\n]+\.lua\b", re.I)
START_REJECTED = re.compile(
    r"failed to start (?:a new |the )?round|no submarine selected|failed to select (?:a |the )?submarine|"
    r"could not find (?:a |the )?submarine|sub(?:marine)? [^\r\n]{1,190} not found", re.I)
ASSET_HARD = re.compile(
    r"\bError loading (?:an? )?(?:item|structure|entity)[^\r\n]*|"
    r"\b(?:item|structure|entity|character|matching) prefab\b[^\r\n]*(?:not found|does not exist|missing)|"
    r"(?:could not find|failed to find) (?:the )?(?:item |structure |character )?prefab\b|"
    r"failed to load (?:CircuitBoxWire|[^\r\n]{0,60}\.sub\b)|"
    r"Circuit box error:\s*failed to find an item|"
    r"Failed to find item with ID [^\r\n]* for CircuitBox(?:Node|Wire)|"
    r"(?:Could not (?:find|load)|Failed to load) (?:sprite|texture|sound|animation|content file)\b", re.I)
LUA_SCRIPT_HARD = re.compile(
    r"\bScriptLoader (?:Exception|Error)|\bLua (?:syntax|runtime) error\b|"
    r"\b(?:Error|Failed) (?:loading|executing|to load|to run) (?:the )?Lua (?:script|file)\b|"
    r"unexpected symbol near|unfinished string near|unclosed string near|"
    r"attempt to (?:index|call|perform arithmetic on)[^\r\n]*a nil value",
    re.I,
)
DOCK_REVIEW = re.compile(r"Creating hulls between docking ports failed", re.I)
EARLY_END = re.compile(r"^\s*Round (?:ended|ending)[.!]?\s*$", re.M | re.I)


def clean(text):
    return ANSI.sub("", text).replace("\r", "").replace("\x00", "")


def key(text):
    return " ".join(unicodedata.normalize("NFKC", text).split()).casefold()


def brief(lines, regex, n=28):
    found = [line.strip() for line in lines if regex.search(line)]
    return dict(count=len(found), examples=list(dict.fromkeys(found))[:n])


def evidence(startup, selection, in_round, expected, sustained, shared, dock_policy="review", require_compiled=False):
    whole = "\n".join((startup, selection, in_round))
    versions = sorted(set(shared.VERSION.findall(whole)))
    selection_matches = SELECTED.findall(selection)
    round_subs = ROUND_SUB.findall(in_round)
    start = ROUND.search(in_round)
    before_started = in_round[:start.start()] if start else ""
    round_targets = ROUND_SUB.findall(before_started)
    assets = brief(whole.splitlines(), ASSET_HARD)
    hard = brief(whole.splitlines(), shared.HARD)
    lua_errors = brief(whole.splitlines(), LUA_SCRIPT_HARD)
    rejected = brief((selection + "\n" + in_round).splitlines(), START_REJECTED)
    dock = brief(in_round.splitlines(), DOCK_REVIEW)
    marks = dict(
        lua_cs_package_loaded=bool(READY.search(whole)),
        csharp_enabled_and_running=bool(CS_RUNNING.search(whole)),
        mod_csharp_compile_attempt=bool(COMPILED.search(whole)),
        mod_csharp_instance_created=bool(CS_ACTIVATED.search(whole)),
        mod_lua_executed=bool(LUA_RUNNING.search(whole)),
        csharp_examples=brief(whole.splitlines(), COMPILED, 5)["examples"],
        lua_examples=brief(whole.splitlines(), LUA_RUNNING, 5)["examples"],
    )
    # The lobby can still print its queued default selection after the command.
    # Accept only the last explicit selection, and independently require the
    # same submarine in the actual round (never inherit the lobby selection).
    selection_ok = bool(selection_matches) and key(selection_matches[-1]) == key(expected)
    actual_ok = bool(round_targets) and bool(round_subs) and all(key(x) == key(expected) for x in round_subs)
    logic = bool(versions == [shared.EXPECTED] and STARTUP.search(startup) and selection_ok and actual_ok and start
                 and sustained and not EARLY_END.search(in_round) and not
                 (assets["count"] or hard["count"] or lua_errors["count"] or rejected["count"]) and
                 marks["lua_cs_package_loaded"] and marks["csharp_enabled_and_running"] and
                 (not require_compiled or (marks["mod_csharp_compile_attempt"] and marks["mod_csharp_instance_created"])) and marks["mod_lua_executed"])
    # Dock generation warnings are not automatically ship failures, nor silently promoted.
    status = ("FAIL" if not logic else "REVIEW_DOCKING" if dock["count"] and dock_policy == "review" else "PASS")
    return dict(status=status, exact_sub_command_confirmed=selection_ok, exact_sub_in_real_round=actual_ok,
                selection_lines=selection_matches, in_round_vessel_lines=round_subs, real_round_started=bool(start),
                sustained_round=sustained, observed_game_versions=versions,
                observed_round_seeds=SEEDS.findall(in_round),
                missing_asset_errors=assets, hard_content_errors=hard, lua_script_errors=lua_errors,
                start_or_selection_errors=rejected,
                docking_hull_warnings=dock, loader=marks)


def run_vessel(server, art, name, config, settings, shared, seed, require_compiled, *, soak_seconds=30):
    # The previous process never supplies state for the next vessel.
    (server / "config_player.xml").write_bytes(config)
    (server / "serversettings.xml").write_bytes(settings)
    home = art / "isolated-home"
    home.mkdir(parents=True)
    for group in (".config", ".local/share", ".steam/sdk64"):
        (home / group).mkdir(parents=True)
    sdk = server / "linux64/steamclient.so"
    if sdk.is_file():
        (home / ".steam/sdk64/steamclient.so").symlink_to(sdk)
    env = dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"),
               XDG_DATA_HOME=str(home / ".local/share"), LANG="C.UTF-8", LC_ALL="C.UTF-8", TERM="xterm")
    raw_log = art / "console.log"
    segments = ["", "", ""]
    phase = 0
    sustained = False
    queries = 0
    heartbeats = []
    probe_started = None
    error = None
    cleanup_warning = None
    cleanup_blocking = False
    with raw_log.open("w", encoding="utf-8") as transcript:
        child = pexpect.spawn(str(server / "DedicatedServer"), cwd=str(server), env=env,
                              encoding="utf-8", codec_errors="replace", echo=False)
        def pump(needle, timeout):
            nonlocal queries
            deadline = time.monotonic() + timeout
            cursor_buffer = ""
            check = needle if callable(needle) else needle.search if needle else None
            if check and check(clean(segments[phase])):
                return True
            while time.monotonic() < deadline:
                try:
                    new = child.read_nonblocking(8192, timeout=min(.5, max(.05, deadline - time.monotonic())))
                except pexpect.TIMEOUT:
                    continue
                except pexpect.EOF:
                    raise RuntimeError("Dedicated Server exited before probe completed") from None
                transcript.write(new)
                segments[phase] += new
                cursor_buffer += new
                hits = list(CURSOR.finditer(cursor_buffer))
                for _ in hits:
                    child.send("\x1b[1;1R")
                    queries += 1
                if hits:
                    cursor_buffer = cursor_buffer[hits[-1].end():]
                cursor_buffer = cursor_buffer[-3:]
                if check and check(clean(segments[phase])):
                    return True
            return needle is None and child.isalive()

        try:
            if not pump(STARTUP, 165):
                raise RuntimeError("Dedicated Server did not start")
            for marker in ((READY, CS_RUNNING, LUA_RUNNING) + ((COMPILED, CS_ACTIVATED) if require_compiled else ())):
                if not pump(marker, 60):
                    raise RuntimeError("executing Lua/C# loader evidence missing before vessel selection")
            # Drain tail bootstrap messages before issuing a targeted action.
            # Azimuth may still appear later; do not stop on that stale marker.
            pump(None, 2)
            child.sendline("seed " + seed)
            pump(None, 1)
            phase = 1
            child.sendline("sub " + name)

            def target_selected(console_text):
                matches = SELECTED.findall(console_text)
                return bool(matches) and key(matches[-1]) == key(name)

            if not pump(target_selected, 35):
                raise RuntimeError("no exact target submarine selection received after command")
            phase = 2
            child.sendline("start")
            if not pump(ROUND, 130):
                raise RuntimeError("no real Round started marker after start")
            # Poll stock server Lua, not echoed command or a watchdog timer.
            # A gameplay session and its actual primary submarine must remain reachable.
            # Resolver uses output text impossible in input, which splits the marker.
            # Bind the actual engine object only AFTER the named round started. A command
            # echo cannot produce the split token; Name is not exported directly on
            # Barotrauma.Submarine in LuaCs 1.0.122. Do not depend on optional accessors.
            at_bind=len(segments[phase])
            child.sendline('lua B0SOAK=Submarine.MainSub; print([[B0_REF_]]..[[BOUND=]]..tostring(B0SOAK~=nil)..[[|END]])')
            if not pump(lambda _: 'B0_REF_BOUND=true|END' in clean(segments[phase][at_bind:]),12):
                raise RuntimeError("cannot bind the non-nil engine main submarine after named round start")
            probe_started = time.monotonic()
            for tick in range(1,10):
                milestone=probe_started + tick * (soak_seconds / 9)
                pump(None, max(0, milestone-time.monotonic()))
                mark=f"B0_LIVE_TICK_{tick:02d}="
                at=len(segments[phase]); sent=time.monotonic()
                child.sendline('lua print([[B0_LIVE_]]..[[TICK_%02d=]]..tostring(Submarine.MainSub~=nil)..[[|]]..tostring(B0SOAK==Submarine.MainSub)..[[|END]])' % tick)
                def seen(_):
                    return mark + "true|true|END" in clean(segments[phase][at:])
                acknowledged=pump(seen,8)
                heartbeats.append({"sequence":tick,"elapsed_seconds":round(time.monotonic()-probe_started,3),
                                   "response_seconds":round(time.monotonic()-sent,3),"live_same_engine_vessel":acknowledged})
                if not acknowledged:
                    raise RuntimeError("live round heartbeat/actual submarine not confirmed")
            sustained = time.monotonic()-probe_started >= soak_seconds-.25
            if not sustained:
                raise RuntimeError("Dedicated Server did not remain alive through soak")
        except (OSError, RuntimeError, pexpect.ExceptionPexpect) as exc:
            error = str(exc)
        finally:
            # Exit only this isolated runner PID. Cleanup must not erase the
            # recorded command/round phases or mask the original probe error.
            try:
                child.close(force=True)
            except (OSError, pexpect.ExceptionPexpect) as exc:
                cleanup_warning = str(exc)
                try:
                    if child.isalive():
                        child.kill(signal.SIGKILL)
                        deadline = time.monotonic() + 8
                        while child.isalive() and time.monotonic() < deadline:
                            time.sleep(0.1)
                    cleanup_blocking = child.isalive()
                except (OSError, pexpect.ExceptionPexpect) as cleanup_exc:
                    cleanup_warning += "; " + str(cleanup_exc)
                    cleanup_blocking = True
    result = evidence(*(clean(s) for s in segments), name, sustained, shared, require_compiled=require_compiled)
    result["heartbeat_receipts"] = heartbeats
    result["soak_target_seconds"] = soak_seconds
    result["probe_error"], result["terminal_cursor_queries_answered"] = error, queries
    actual_seeds = SEEDS.findall(clean(segments[2]))
    result["target_seed"], result["observed_seeds"] = seed, actual_seeds
    if seed not in actual_seeds:
        result["status"] = "FAIL"
        result["seed_error"] = "requested seed did not appear in actual round"
    result["cleanup_warning"], result["cleanup_blocking"] = cleanup_warning, cleanup_blocking
    if error or cleanup_blocking:
        result["status"] = "FAIL"
    for label, raw in zip(("startup", "selection", "round"), segments):
        (art / (label + ".log")).write_text(clean(raw), "utf-8")
    return result



def main():
    import preplay_exact_server as shared
    tmp=Path(os.environ["RUNNER_TEMP"]); art=tmp/"vessel-artifacts";work=tmp/"vessels";server=work/"server"
    path=shared.RELEASE/"profiles"/os.environ["PREPLAY_PROFILE"]
    expected="3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad"
    receipt=shared.metadata("b0_exact_linux_sustained_round_v1")
    receipt["limitations"]=["isolated Linux dedicated sandbox mode, not single-player GUI or frame rate","public Workshop source and six authored Local packages; not native private IDs","restarts are separate sandbox scenarios, not a same-session transition or save-reload test","bounded active-loop checks do not prove an entire campaign never freezes"]
    try:
        raw=subprocess.check_output(["git","cat-file","blob","HEAD:"+path.as_posix()])
        entries,ids,info=shared.profile(path,raw);receipt.update(info)
        if info["profile_file_sha256"]!=expected or len(ids)!=15 or len(entries)!=22:
            raise ValueError("B0 package shape/hash changed")
        shared.materialize(server,work/"library",work/"steamcmd",entries,receipt,server_binary="DedicatedServer")
        payloads,_=shared.package_payloads(server,receipt);receipt["payloads"]=payloads
        # Cross-OS package identity: Windows Path sorting is case-folded by components.
        ref=json.loads((Path(__file__).parent/"b0_windows_tree_lock.json").read_text("utf-8"))
        fresh_lock=json.loads((Path(__file__).parent/"b0_windows_fresh_tree_lock.json").read_text("utf-8"))
        if fresh_lock["source_profile_sha256"]!=expected or fresh_lock["unmodified_campaign_lifecycle"]!="PASS": raise ValueError("fresh Windows evidence not on passing frozen B0")
        relative=[]
        current_windows_lock=Path(__file__).parent/'b0_windows_kubek_files.json'
        file_differences={}
        if current_windows_lock.is_file():
            lock=json.loads(current_windows_lock.read_text("utf-8"))
            source_digest=shared.digest(json.dumps(lock["rows"],ensure_ascii=False,separators=(",",":")).encode())
            if source_digest!=ref["3822006749"]["payload_sha256"]:
                raise ValueError("Kubek per-file Windows reference does not reconstruct prior golden hash")
        else: lock=None
        for r in receipt["normalized_load_order"]:
            folder=(server/r["materialized_config_entry"]).parent
            files=sorted((p for p in folder.rglob("*") if p.is_file()),key=lambda p:tuple(x.lower() for x in p.relative_to(folder).parts))
            rows=[[p.relative_to(folder).as_posix(),shared.digest(p.read_bytes())] for p in files]
            h=shared.digest(json.dumps(rows,ensure_ascii=False,separators=(",",":")).encode())
            if folder.name=="3822006749":
                # Emit names, hashes and lengths, never actual third-party content.
                shared.save(art,"kubek-linux-public-file-hashes.json",{"rows":rows})
                groups={}
                for rel,sha in rows: groups.setdefault(rel.casefold(),[]).append([rel,sha])
                file_differences["linux_casefold_aliases"]=[v for v in groups.values() if len(v)>1]
                if lock is not None:
                    lin=dict(rows); win=dict(lock["rows"])
                    file_differences["only_linux"]=sorted(set(lin)-set(win))
                    file_differences["only_windows"]=sorted(set(win)-set(lin))
                    file_differences["same_path_different_bytes"]=sorted(k for k in lin.keys() & win.keys() if lin[k]!=win[k])
            historic=ref[folder.name];refrow=fresh_lock["folders"][folder.name];relative.append({"folder":folder.name,"file_count":len(rows),"sha256_on_windows_order":h,
                                                     "expected_latest_windows_sha256":refrow["payload_sha256"],"historic_release_sha256":historic["payload_sha256"],"matches_historic_release_tree":len(rows)==historic["file_count"] and h==historic["payload_sha256"],"matches":len(rows)==refrow["file_count"] and h==refrow["payload_sha256"]})
        receipt["cross_platform_files"]=relative;receipt["kubek_file_differences"]=file_differences
        config=(server/"config_player.xml").read_bytes();st=ET.parse(server/"serversettings.xml")
        st.getroot().attrib.update({"IsPublic":"False","enableupnp":"False","AutoRestart":"False","RandomizeSeed":"False","UseRespawnShuttle":"False","GameModeIdentifier":"sandbox","SaveServerLogs":"True"})
        settings=ET.tostring(st.getroot(),encoding="utf-8",xml_declaration=True);receipt["cases"]=[]
        cases=[("qyz-world-preflight-07","Azimuth"),("qyz-world-preflight-19","Bastion F 1.06")]
        for seed,ship in cases:
            case=run_vessel(server,art/seed,ship,config,settings,shared,seed,True,soak_seconds=100)
            receipt["cases"].append(case);print(ship,seed,case["status"],case.get("probe_error"),flush=True)
        receipt["raw_cross_platform_tree_equality"]="PASS" if len(relative)==21 and all(r["matches"] for r in relative) else "NOT_PASSED"
        receipt["linux_named_round_liveness"]="PASS" if len(receipt["cases"])==2 and all(r["status"]=="PASS" and len(r["heartbeat_receipts"])==9 and all(b["live_same_engine_vessel"] for b in r["heartbeat_receipts"]) for r in receipt["cases"]) else "NOT_PASSED"
        receipt["status"]="PASS" if receipt["raw_cross_platform_tree_equality"]==receipt["linux_named_round_liveness"]=="PASS" else "NOT_PASSED"
    except Exception as exc:
        receipt["status"]="FAIL";receipt["reason"]=type(exc).__name__+": "+str(exc)
    shared.save(art,"B0_LINUX_STABILITY.json",receipt)
    print(receipt["status"],receipt.get("reason"),flush=True)
    return int(receipt["status"]!="PASS")
if __name__=="__main__":
    raise SystemExit(main())
