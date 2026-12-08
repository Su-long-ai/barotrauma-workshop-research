#!/usr/bin/env python3
"""Probe exact candidate vessels in one isolated GitHub-hosted Linux runner.

Requires the preplay_exact_server.py dependency/materialization gate. Only the
dedicated process instantiated by this script is ever stopped. No game client
or Steam owner credentials; saves/logs are isolated and never pushed.
"""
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

ROSTER = {
    "3850067179": "Bastion F 1.06",
    "2801643929": "潜龙级-镇海",
    "3116931023": "[LRSS] D-15歼星舰",
    "3330701878": "海夜曲级洋誓歌号",
    "3744659028": "海鲨号MK1",
}
PROFILES = {"QYZ_ONE_CLICK_PREPLAY_V1.xml", "QYZ_ONE_CLICK_PREPLAY_SAFE_V1.xml"}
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


def evidence(startup, selection, in_round, expected, sustained, shared, dock_policy="review"):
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
                 marks["mod_csharp_compile_attempt"] and marks["mod_csharp_instance_created"] and marks["mod_lua_executed"])
    # Dock generation warnings are not automatically ship failures, nor silently promoted.
    status = ("FAIL" if not logic else "REVIEW_DOCKING" if dock["count"] and dock_policy == "review" else "PASS")
    return dict(status=status, exact_sub_command_confirmed=selection_ok, exact_sub_in_real_round=actual_ok,
                selection_lines=selection_matches, in_round_vessel_lines=round_subs, real_round_started=bool(start),
                sustained_round=sustained, observed_game_versions=versions,
                observed_round_seeds=SEEDS.findall(in_round),
                missing_asset_errors=assets, hard_content_errors=hard, lua_script_errors=lua_errors,
                start_or_selection_errors=rejected,
                docking_hull_warnings=dock, loader=marks)


def run_vessel(server, art, name, config, settings, shared, *, soak_seconds=20):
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
            for marker in (READY, CS_RUNNING, COMPILED, CS_ACTIVATED, LUA_RUNNING):
                if not pump(marker, 60):
                    raise RuntimeError("executing Lua/C# loader evidence missing before vessel selection")
            # Drain tail bootstrap messages before issuing a targeted action.
            # Azimuth may still appear later; do not stop on that stale marker.
            pump(None, 2)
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
            sustained = pump(None, soak_seconds)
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
    result = evidence(*(clean(s) for s in segments), name, sustained, shared)
    result["probe_error"], result["terminal_cursor_queries_answered"] = error, queries
    result["cleanup_warning"], result["cleanup_blocking"] = cleanup_warning, cleanup_blocking
    if error or cleanup_blocking:
        result["status"] = "FAIL"
    for label, raw in zip(("startup", "selection", "round"), segments):
        (art / (label + ".log")).write_text(clean(raw), "utf-8")
    return result


def scope(tmp, paths):
    for p in paths:
        if p.resolve() == tmp or not p.resolve().is_relative_to(tmp):
            raise ValueError("every runtime path must be a distinct child of GITHUB RUNNER_TEMP")


def ship_inventory(server, receipts, repo):
    # Validate that an actual declared .sub file for each observed name lives in
    # the intended materialized Workshop item. No cache-only trial qualifies.
    sys.path.insert(0, str(repo / "scripts"))
    from fleet_scan_subs import decode_sub_bytes
    seen = {}
    for row in receipts:
        wid = row["workshop_id"]
        if wid not in ROSTER:
            continue
        filelist = server / row["materialized_config_entry"]
        parent = filelist.parent.resolve()
        matches = []
        for e in ET.parse(filelist).getroot():
            attr = next((v for k, v in e.attrib.items() if k.casefold() == "file"), "")
            attr = attr.replace("\\", "/")
            if not attr.lower().endswith(".sub"):
                continue
            if attr.startswith("%ModDir%/"):
                attr = attr[len("%ModDir%/"):]
            fp = (parent / attr).resolve()
            if not fp.is_relative_to(parent) or not fp.is_file():
                # Relative capitalization can differ on Windows; never silently substitute.
                raise ValueError(f"{wid}: declared ship payload path missing or outside package: {attr}")
            raw = fp.read_bytes()
            sub, _, _ = decode_sub_bytes(raw)
            attrs = {k.lower(): v for k, v in sub.attrib.items()}
            names = {key(fp.stem), key(attrs.get("name", "")), key(attrs.get("displayname", ""))}
            if key(ROSTER[wid]) in names:
                matches.append(dict(path=fp.relative_to(parent).as_posix(), sha256=hashlib.sha256(raw).hexdigest(),
                                    names=sorted(x for x in names if x), sub_type=attrs.get("type")))
        if len(matches) != 1:
            raise ValueError(f"{wid}: expected one declared .sub source for {ROSTER[wid]}, got {len(matches)}")
        seen[wid] = matches[0] | {"filelist_sha256": row["filelist_sha256"],
                                 "declared_mod_version": row["declared_mod_version"]}
    if seen.keys() != ROSTER.keys():
        raise ValueError("some expected Workshop vessels did not materialize")
    return seen


def payload_fingerprints(server, receipts):
    """Exact package byte identity rather than comparing mutable Workshop names."""
    def file_hash(path):
        with path.open("rb") as stream:
            h = hashlib.sha256()
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                h.update(block)
            return h.hexdigest()

    for row in receipts:
        base = (server / row["materialized_config_entry"]).parent.resolve()
        inventory = []
        for path in sorted(base.rglob("*")):
            if path.is_symlink():
                raise ValueError("unexpected symlink in materialized package")
            if path.is_file():
                inventory.append((path.relative_to(base).as_posix(), file_hash(path)))
        serialized = json.dumps(inventory, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        row["payload_file_count"] = len(inventory)
        row["materialized_payload_sha256"] = hashlib.sha256(serialized).hexdigest()
        row["lua_file_sha256"] = dict((name, h) for name, h in inventory if name.lower().endswith(".lua"))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for var in ("server", "library", "steamcmd", "artifacts"):
        ap.add_argument("--" + var, required=True, type=Path)
    ap.add_argument("--profile", choices=sorted(PROFILES), required=True)
    ap.add_argument("--sha256", required=True)
    ap.add_argument("--omit", metavar="WORKSHOP_ID", action="append", choices=sorted(ROSTER), default=[],
                    help="diagnostic subset only; summary never gives whole-fleet PASS for an omission")
    cfg = ap.parse_args()
    if os.environ.get("RUNNER_OS") != "Linux" or os.environ.get("GITHUB_ACTIONS") != "true":
        ap.error("runtime allowed only in an isolated Linux GitHub Actions runner")
    tmp = Path(os.environ["RUNNER_TEMP"]).resolve()
    server, library, steamcmd, art = [p.resolve() for p in (cfg.server, cfg.library, cfg.steamcmd, cfg.artifacts)]
    scope(tmp, (server, library, steamcmd, art))
    if len(set((server, library, steamcmd, art))) != 4:
        ap.error("runtime paths must be distinct")
    art.mkdir(parents=True, exist_ok=True)
    repo = Path.cwd()
    sys.path.insert(0, str(repo / "scripts"))
    import preplay_exact_server as shared
    rec = shared.metadata("exact-fleet-linux")
    rec.update(status="BLOCKED", results=[], fleet_expected=ROSTER, client_and_gameplay="NOT_RUN")
    try:
        if rec["checked_out_sha"] != os.environ.get("GITHUB_SHA"):
            raise ValueError("checkout commit does not match Actions SHA")
        profile_path = shared.PROFILE.parent / cfg.profile
        raw = subprocess.check_output(["git", "cat-file", "blob", "HEAD:" + profile_path.as_posix()])
        entries, ids, info = shared.profile(profile_path, raw)
        rec.update(info)
        if info["profile_file_sha256"] != cfg.sha256.lower():
            raise ValueError("committed profile hash differs from expected hash")
        if not set(ROSTER) <= set(ids) or not (server / "DedicatedServer").is_file():
            raise ValueError("exact profile does not contain selected fleet, or Linux server missing")
        shared.materialize(server, library, steamcmd, entries, rec, server_executable="DedicatedServer")
        payload_fingerprints(server, rec["normalized_load_order"])
        rec["ship_payloads"] = ship_inventory(server, rec["normalized_load_order"], repo)
        config = (server / "config_player.xml").read_bytes()
        settings_path = server / "serversettings.xml"
        settings = ET.parse(settings_path)
        settings.getroot().attrib.update(
            {"IsPublic": "False", "enableupnp": "False", "AutoRestart": "False",
             "RandomizeSeed": "False", "UseRespawnShuttle": "False", "GameModeIdentifier": "sandbox"})
        settings_raw = ET.tostring(settings.getroot(), encoding="utf-8", xml_declaration=True)
        rec["probe_settings_sha256"] = shared.digest(settings_raw)
        failures = []
        for wid, name in ROSTER.items():
            if wid in cfg.omit:
                continue
            try:
                result = run_vessel(server, art / wid, name, config, settings_raw, shared)
            except (ValueError, OSError, RuntimeError, pexpect.ExceptionPexpect) as exc:
                result = {"status": "FAIL", "probe_error": str(exc)}
            rec["results"].append({"workshop_id": wid, "requested_vessel": name, **result})
            print(json.dumps({"vessel": wid, "status": result["status"], "probe_error": result.get("probe_error"),
                              "errors": {k: result.get(k) for k in ("missing_asset_errors", "lua_script_errors",
                                                                  "hard_content_errors", "docking_hull_warnings") if result.get(k, {}).get("count")}},
                             ensure_ascii=True), flush=True)
            if result["status"] != "PASS":
                failures.append(wid)
            if result.get("cleanup_blocking"):
                # Do not let a lingering previous server affect the next case.
                rec["failure"] = "could not confirm isolated server exit"
                break
        rec["failed_or_review_vessels"] = failures
        rec["tested_count"] = len(rec["results"])
        rec["status"] = "FAIL_OR_REVIEW" if failures else "INCOMPLETE" if cfg.omit else "PASS"
    except (ValueError, OSError, RuntimeError, ET.ParseError, KeyError, TypeError,
            subprocess.SubprocessError) as exc:
        rec["failure"] = str(exc)
    shared.save(art, "FLEET_EXACT_RESULT.json", rec)
    print(json.dumps({"status": rec["status"], "profile": cfg.profile,
                      "tested": [(r["workshop_id"], r["status"]) for r in rec["results"]],
                      "failure": rec.get("failure")}, ensure_ascii=True))
    return 0 if rec["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
