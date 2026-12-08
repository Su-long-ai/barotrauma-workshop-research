#!/usr/bin/env python3
"""Pre-play evidence: exact profile and isolated non-interactive server; not client proof."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlparse
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

RELEASE = Path("release/steam-ready-v1")
PROFILE = RELEASE / "profiles/QYZ_ONE_CLICK_PREPLAY_V1.xml"
TEMPLATE = Path("projects/latest_unrestricted_cn_2026-12-07/server_probe_v1")
EXPECTED = "1.15.34.1"
ID = re.compile(r"\d{6,12}\Z", re.ASCII)
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
VERSION = re.compile(r"^\s*Barotrauma (?:Dedicated Server\s+|v)(\d+\.\d+\.\d+\.\d+)\b", re.M)
ROUND = re.compile(r"^\s*Round started[.!]?\s*$", re.M | re.I)
HARD = re.compile(
    r"\berror\s+CS\d{4}\b|(?:assembly )?compilation failed|Package Error:|"
    r"Unhandled Exception|Fatal Error|MoonSharp.*Exception|ScriptStackOverflowException|"
    r"failed to load (?:content|package)|could not load (?:content|package)|duplicate identifier|"
    r"could not find (?:the )?(?:item |structure )?prefab|(?:item |structure )?prefab .{0,120}(?:not found|does not exist)|"
    r"failed to start (?:the )?(?:game|round)|Error while (?:loading|starting) (?:a |the )?(?:game|round)|"
    r"\blua\b[^\r\n]*(?:syntax error|runtime error)|\.lua:\(\d+[^)]*\):|"
    r"\b(?:unfinished string|attempt to index a nil value|Failed to add the prefab)\b",
    re.I,
)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def tag(e):
    return e.tag.rsplit("}", 1)[-1]


def profile(path=PROFILE, raw=None):
    if raw is None:
        raw = path.read_bytes()
    root = ET.fromstring(raw)
    entries = [(tag(e), dict(e.attrib)) for e in root]
    items = [a.get("id", "") for kind, a in entries if kind == "Workshop"]
    names = [a.get("name", "") for kind, a in entries if kind == "Local"]
    if (tag(root) != "mods" or not entries or entries[0] != ("Vanilla", {})
            or sum(kind == "Vanilla" for kind, _ in entries) != 1
            or any(kind not in {"Vanilla", "Workshop", "Local"} for kind, _ in entries)
            or (not items and not (path.name == "QYZ_ONE_CLICK_PREPLAY_VANILLA_DIAG_V1.xml"
                                  and entries == [("Vanilla", {})]))
            or len(set(items)) != len(items)
            or any(not ID.fullmatch(item) for item in items)
            or any(not n for n in names) or len(set(names)) != len(names)):
        raise ValueError("malformed profile: unknown, empty, or duplicate entries")
    payload = {"root": {"tag": tag(root), "attrs": sorted(root.attrib.items())},
               "entries": [{"tag": x, "attrs": sorted(a.items())} for x, a in entries]}
    semantic = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return entries, items, {"profile_file_sha256": digest(raw), "profile_semantic_sha256": digest(semantic),
                            "profile_entries": len(entries), "profile_path": str(path.as_posix())}


def save(out, name, data):
    out.mkdir(parents=True, exist_ok=True)
    (out / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", "utf-8")


def metadata(kind):
    return {"schema": f"qyz.preplay.{kind}.v1", "target_game_version": EXPECTED,
            "checked_out_sha": subprocess.check_output(["git", "rev-parse", "HEAD"], encoding="utf-8").strip(),
            "utc": datetime.now(timezone.utc).isoformat(), "runner": os.environ.get("RUNNER_OS", sys.platform),
            "run_id": os.environ.get("GITHUB_RUN_ID", ""), "client_and_gameplay": "NOT_RUN"}


def materialize(server, library, steamcmd, entries, rec):
    local = {}
    for filelist in sorted((RELEASE / "workshop_packages").glob("*/filelist.xml")):
        name = ET.parse(filelist).getroot().get("name")
        if not name or name in local:
            raise ValueError("invalid or duplicate local package name")
        local[name] = filelist.parent
    out = server / "LocalMods"
    out.mkdir(exist_ok=True)  # Steam ships an empty LocalMods directory; fresh fixture subfolders remain exclusive.
    template = ET.parse(TEMPLATE / "GENERATED_CONFIG_PLAYER.xml")
    root = template.getroot()
    root.set("verboselogging", "false")
    root.set("savedebugconsolelogs", "true")
    root.set("language", "English")  # Evidence parser uses the known server console strings.
    root.set("autoordermodlist", "false")
    packages = root.find("contentpackages")
    core = packages.find("corepackage")
    if core is None or core.get("path") != "Content/ContentPackages/Vanilla.xml":
        raise ValueError("unexpected Vanilla core in existing server template")
    regular = packages.find("regularpackages")
    regular.clear()
    receipts = []
    dependency_specs = []
    wanted = [a["id"] for k, a in entries if k == "Workshop"]
    candidates = [library / "steamapps/workshop/content/602960", steamcmd / "steamapps/workshop/content/602960"]
    workshop_dirs = {wid: next((c / wid for c in candidates if (c / wid / "filelist.xml").is_file()), None)
                     for wid in wanted}
    rec["missing_workshop_items"] = [wid for wid, src in workshop_dirs.items() if src is None]
    rec["missing_local_names"] = [a["name"] for k, a in entries if k == "Local" and a["name"] not in local]
    if rec["missing_workshop_items"] or rec["missing_local_names"]:
        raise ValueError("missing Workshop filelist or local support package")
    for i, (kind, args) in enumerate(entries):
        if kind == "Vanilla":
            continue
        src = workshop_dirs[args["id"]] if kind == "Workshop" else local[args["name"]]
        assert src is not None
        package_list = src / "filelist.xml"
        package_info = ET.parse(package_list).getroot()
        owner = args["id"] if kind == "Workshop" else args["name"]
        for dep in package_info.iter():
            if tag(dep).casefold() == "dependency":
                dependency_specs.append((i, owner, {k.casefold(): v for k, v in dep.attrib.items()}))
        folder = args["id"] if kind == "Workshop" else src.name
        shutil.copytree(src, out / folder)
        config_link = f"LocalMods/{folder}/filelist.xml"
        ET.SubElement(regular, "package", {"path": config_link, "enabled": "true"})
        receipts.append({"index": i, "entry_type": kind, "workshop_id": args.get("id"),
                         "profile_name": args.get("name"), "manifest_name": package_info.get("name"),
                         "manifest_altnames": package_info.get("altnames", ""),
                         "manifest_workshop_id": package_info.get("steamworkshopid", ""),
                         "declared_mod_version": package_info.get("modversion"),
                         "declared_game_version": package_info.get("gameversion"),
                         "filelist_sha256": digest(package_list.read_bytes()), "materialized_config_entry": config_link})
    dependency_checks = filelist_dependencies(receipts, dependency_specs)
    rec["filelist_dependency_checks"] = dependency_checks
    if any(not row["pass"] for row in dependency_checks):
        raise ValueError("filelist dependency absent, unverified, or not in the declared exact load order")
    config = server / "config_player.xml"
    ET.indent(template)
    template.write(config, encoding="utf-8", xml_declaration=True)
    if [x.get("path") for x in ET.parse(config).getroot().find("contentpackages/regularpackages")] != [
            row["materialized_config_entry"] for row in receipts]:
        raise ValueError("materialized package order failed readback")
    # Use the exact isolated host options of the previously good Windows world runner.
    settings = ET.Element("serversettings", {
        "name": "QYZ pre-play isolated runner", "IsPublic": "False", "password": "",
        "port": "27015", "queryport": "27016", "enableupnp": "false", "PlayStyle": "Casual",
        "MaxPlayers": "10", "autorestart": "false", "SaveServerLogs": "True",
    })
    settings_path = server / "serversettings.xml"
    ET.ElementTree(settings).write(settings_path, encoding="utf-8", xml_declaration=True)
    rec["host_settings_sha256"] = digest(settings_path.read_bytes())
    rec["normalized_load_order"] = receipts
    rec["materialized_config_sha256"] = digest(config.read_bytes())
    rec["server_exe_sha256"] = digest((server / "DedicatedServer.exe").read_bytes())


def filelist_dependencies(receipts, specs):
    rows = []
    for owner_index, name, attrs in specs:
        names = set(x.strip().casefold() for x in attrs.get("names", "").split(",") if x.strip())
        ids = set(re.findall(r"(?<!\d)\d{6,12}(?!\d)", attrs.get("ids", "")))
        apps = re.findall(r"(?<!\d)\d{3,12}(?!\d)", attrs.get("steamappids", ""))
        optional = attrs.get("isoptional", "").casefold() == "true"
        order = attrs.get("order", "none").casefold()
        matching=[]
        for row in receipts:
            if row["index"] == owner_index:
                continue
            row_names = {str(row.get("manifest_name") or "").casefold()}
            row_names.update(n.strip().casefold() for n in row["manifest_altnames"].split(",") if n.strip())
            if names & row_names or ids & {row["workshop_id"], row["manifest_workshop_id"]}:
                matching.append(row["index"])
        passed = (not matching and optional) or (len(matching)==1 and (
            order == "none" or order == "above" and owner_index < matching[0] or order == "below" and owner_index > matching[0]))
        rows.append({"owner": name, "owner_index": owner_index, "matches": matching,
                     "candidate_dependency_ids": sorted(ids), "candidate_dependency_names": sorted(names),
                     "required_steam_app_candidates": apps, "optional": optional, "declared_order": order, "pass": passed})
    return rows


def terminal_text(text):
    return ANSI.sub("", text).replace("\r\n", "\n").replace("\r", "\n")


def report_signals(text):
    text = terminal_text(text)
    return {"observed_server_versions": sorted(set(VERSION.findall(text))),
            "material_errors": [s for s in text.splitlines() if HARD.search(s)][:100],
            "server_started": bool(re.search(r"^\s*Server started\b", text, re.M | re.I)),
            "round_marker": bool(ROUND.search(text))}


def run_server(server, artifacts, sub, rec, reload_save=None, campaign_seed=None, diagnostic_round_observer=None):
    from winpty import PtyProcess

    env = {k: v for k, v in os.environ.items() if not k.startswith(("GITHUB_", "ACTIONS_"))}
    for k in ("APPDATA", "LOCALAPPDATA"):
        p = server / f"_ephemeral_{k.lower()}"
        p.mkdir(exist_ok=True)
        env[k] = str(p)

    # Proven in the world-route New Wrecks campaign probe: Windows Barotrauma
    # explicitly disables command input when its standard handles are pipes.
    rec["terminal_transport"] = "Windows ConPTY (stdout/stderr merged)"
    proc = PtyProcess.spawn(str(server / "DedicatedServer.exe"), cwd=str(server), env=env, dimensions=(65, 180))
    chunks = []
    lock = threading.Lock()
    stop = threading.Event()
    out = artifacts / ("server-reload-conpty.log" if reload_save else "server-conpty.log")

    def reader():
        with out.open("w", encoding="utf-8", errors="replace", newline="") as log:
            while not stop.is_set():
                try:
                    part = proc.read(4096)
                except (EOFError, OSError):
                    break
                if part:
                    with lock:
                        chunks.append(part)
                    log.write(part)
                    log.flush()
                elif not proc.isalive():
                    break
                else:
                    time.sleep(0.05)

    thread = threading.Thread(target=reader, daemon=True)
    thread.start()

    def snapshot():
        with lock:
            return terminal_text("".join(chunks))

    def poll(predicate, limit):
        deadline = time.monotonic() + limit
        while time.monotonic() < deadline:
            text = snapshot()
            if not proc.isalive() or report_signals(text)["material_errors"]:
                return False
            if predicate(text):
                return True
            time.sleep(0.25)
        return False

    def send(command):
        proc.write(command + "\r\n")
        rec.setdefault("controller_commands", []).append(command)

    started_at = time.time()
    try:
        # The known-good world runner sends a benign early probe. Command
        # attempts and echoes do not constitute evidence of server readiness.
        for _ in range(2):
            time.sleep(8)
            if proc.isalive() and "Server started" not in snapshot():
                try:
                    send("gameversion")
                except (EOFError, OSError) as err:
                    rec["early_probe_error"] = str(err)
        rec["startup_observed_while_alive"] = poll(lambda t: "Server started" in t, 165)
        if not rec["startup_observed_while_alive"]:
            raise ValueError("server failed exact profile startup, timed out, or printed hard errors")
        send("gameversion")
        time.sleep(2)
        send("sub " + sub)
        time.sleep(2)
        if campaign_seed and not reload_save:
            send("seed " + campaign_seed)
            rec["requested_campaign_seed"]=campaign_seed
            time.sleep(1)
        offset = len(snapshot())
        send("gamemode campaign")
        rec["new_campaign_prompt"] = poll(lambda t: "do you want to start a new campaign" in t[offset:].lower(), 35)
        if not rec["new_campaign_prompt"]:
            raise ValueError("server did not prompt for a fresh campaign; ordinary start does not count")
        if reload_save:
            send("n")
            if not poll(lambda t: "Select a save file to load" in t[offset:] and "Saved campaigns:" in t[offset:], 45):
                raise ValueError("server did not list the existing multiplayer campaigns")
            expected_path = Path(reload_save["verified_path"]).resolve()
            listed = re.findall(r"^\s*(\d+)\.\s+([^\n]+\.save)\s*$",
                                snapshot()[offset:], re.M | re.I)
            choices = [(idx, Path(raw.strip()).resolve()) for idx, raw in listed
                       if Path(raw.strip()).is_absolute() and Path(raw.strip()).resolve() == expected_path]
            if len(choices) != 1 or file_receipt(choices[0][1]) != {k: reload_save[k] for k in ("name","size","sha256")}:
                raise ValueError("the authenticated on-disk save did not have one unambiguous matching console path and index")
            rec["listed_save_index"] = int(choices[0][0])
            rec["listed_save_path_and_sha256_match"] = True
            save_offset = len(snapshot())
            send(choices[0][0])
            rec["campaign_reload_confirmed"] = poll(
                lambda t: bool(re.search(r"^\s*Campaign loaded!\s*$", t[save_offset:], re.M)), 60)
            actual_loads = re.findall(r"^\s*Loading save file:\s*([^\n]+\.save)\s*$",
                                      snapshot()[save_offset:], re.M | re.I)
            if actual_loads and any(Path(x.strip()).resolve() != expected_path for x in actual_loads):
                raise ValueError("server reported a different actual load path")
            rec["verbose_loader_path_line_observed"] = bool(actual_loads)
            if not rec["campaign_reload_confirmed"]:
                raise ValueError("the server did not confirm reloading the selected save")
            rec["round_after_reload"] = poll(lambda t: report_signals(t[save_offset:])["round_marker"], 160)
            if not rec["round_after_reload"]:
                raise ValueError("no real resumed Round started confirmation")
            status_offset = len(snapshot())
            send("campaigninfo")
            rec["loaded_campaign_status_observed"] = poll(
                lambda t: "CAMPAIGN STATUS" in t[status_offset:] and "Current location:" in t[status_offset:], 35)
            if not rec["loaded_campaign_status_observed"]:
                raise ValueError("reloaded campaign status and current location were not confirmed")
        else:
            send("y")
            rec["new_save_name_prompt"] = poll(lambda t: "enter a save name" in t[offset:].lower(), 35)
            if not rec["new_save_name_prompt"]:
                raise ValueError("server did not confirm it would create a new campaign")
            save_offset = len(snapshot())
            send("qyz-preplay-ci")
            rec["fresh_campaign_confirmed"] = poll(lambda t: "Campaign started!" in t[save_offset:], 65)
            if not rec["fresh_campaign_confirmed"]:
                raise ValueError("new campaign was not confirmed")
            rec["round_after_campaign_creation"] = poll(lambda t: report_signals(t[save_offset:])["round_marker"], 160)
            if not rec["round_after_campaign_creation"]:
                raise ValueError("no real Round started confirmation from the fresh campaign")
        if not sub.isascii():
            # ConPTY writes/readbacks may replace non-ASCII with '?'. An engine-side
            # ASCII codepoint record is exact and is not satisfied by command echo.
            send("enablecheats")
            time.sleep(2)
            query_at=len(snapshot())
            send('lua local n=tostring(Submarine.MainSub.Info.Name); local c={}; for i=1,#n do c[i]=tostring(string.unicode(n,i)) end; print([[QYZ_SUB_]]..[[NAME=]]..table.concat(c,[[,]]))')
            encoded_pattern=re.compile(r"\bQYZ_SUB_NAME=([0-9]+(?:,[0-9]+)*)")
            if not poll(lambda text: bool(encoded_pattern.search(text[query_at:])),20):
                raise ValueError("active submarine did not provide exact ASCII engine-name readback")
            values=encoded_pattern.findall(snapshot()[query_at:])
            # MoonSharp string.byte maps code units >255 to '?'. Its unicode()
            # returns original .NET UTF-16 code units, including surrogate pairs.
            u16=sub.encode("utf-16-le")
            acceptable=",".join(str(int.from_bytes(u16[k:k+2],"little")) for k in range(0,len(u16),2))
            rec["unicode_vessel_engine_readback"]={"ascii_ordinals":values,
                "matches_exact_expected":len(values)==1 and values[0]==acceptable}
            if not rec["unicode_vessel_engine_readback"]["matches_exact_expected"]:
                raise ValueError("active submarine engine name does not byte/codepoint-match")
        if diagnostic_round_observer is not None:
            diagnostic_round_observer(send, poll, snapshot, rec)
        for _ in range(20):
            time.sleep(1)
            if not proc.isalive():
                raise ValueError("server exited after entering round")
        rec["round_sustained_seconds"] = 20
        if not reload_save:
            save_locations = {Path(env["LOCALAPPDATA"]), Path(os.environ["LOCALAPPDATA"])}
            saves = [p for root in save_locations
                     for p in (root / "Daedalic Entertainment GmbH/Barotrauma/Multiplayer").glob("qyz-preplay-ci*.save")
                     if p.stat().st_size and p.stat().st_mtime >= started_at - 1]
            if len(saves) != 1:
                raise ValueError("campaign receipt does not match one newly created on-disk save")
            save_path = saves[0]

        end_offset = len(snapshot())
        send("endgame")
        rec["end_round_command_confirmed"] = poll(lambda t: "Ending the round" in t[end_offset:], 55)
        if not rec["end_round_command_confirmed"]:
            raise ValueError("active round did not confirm an orderly end")
        time.sleep(9)
        send("exit")
        exit_started = time.monotonic()
        while proc.isalive() and time.monotonic() - exit_started < 35:
            time.sleep(0.25)
        rec["console_exit_confirmed"] = not proc.isalive()
        rec["normal_exit_code"] = proc.exitstatus if not proc.isalive() else None
        if not rec["console_exit_confirmed"] or rec["normal_exit_code"] != 0:
            raise ValueError("console did not exit normally with code 0 after orderly end")
        if not reload_save:
            rec["fresh_campaign_save_receipts"] = [file_receipt(save_path)]
    finally:
        rec.update(report_signals(snapshot()))
        stop.set()
        if proc.isalive():
            try:
                rec["forced_runner_cleanup"] = bool(proc.terminate(force=True))
            except (EOFError, OSError) as err:
                rec["cleanup_note"] = str(err)
        thread.join(timeout=5)
    if rec["observed_server_versions"] != [EXPECTED] or rec["material_errors"]:
        raise ValueError("wrong or unverified server version, or material runtime errors")
    selection = re.compile(r"Selected (?:submarine|sub):\s*" + re.escape(sub) + r"(?:\s*$|\s+\()", re.I | re.M)
    rec["console_in_lobby_name_exact"] = bool(selection.search(snapshot()))
    rec["console_in_round_name_exact"] = bool(
        re.search(r"^\s*Submarine:\s*" + re.escape(sub) + r"\s*$", snapshot(), re.M | re.I))
    exact_engine_name = rec.get("unicode_vessel_engine_readback",{}).get("matches_exact_expected",False)
    # For Unicode names both fresh and reload must produce this exact in-engine record.
    # Lossy lobby text is recorded, never a substring-based match or alternative name.
    rec["requested_submarine_confirmed"] = rec["console_in_lobby_name_exact"] or exact_engine_name
    rec["actual_round_submarine_confirmed"] = rec["console_in_round_name_exact"] if sub.isascii() else exact_engine_name
    if not rec["actual_round_submarine_confirmed"]:
        raise ValueError("the actual active round did not report the intended submarine")
    if not reload_save:
        return save_path
    return None


def file_receipt(path):
    with path.open("rb") as f:
        content_sha = hashlib.file_digest(f, "sha256").hexdigest()
    return {"name": path.name, "size": path.stat().st_size, "sha256": content_sha}


def package_payloads(server, rec):
    manifests = [server / row["materialized_config_entry"] for row in rec["normalized_load_order"]]
    file_hashes = []
    fingerprints = []
    for manifest in manifests:
        package = manifest.parent
        files = sorted(p for p in package.rglob("*") if p.is_file())
        entries = [[p.relative_to(package).as_posix(), file_receipt(p)["sha256"]] for p in files]
        fingerprints.append({"folder": package.name, "file_count": len(entries),
                             "payload_sha256": digest(json.dumps(entries, ensure_ascii=False, separators=(",", ":")).encode())})
        file_hashes.extend((p, sha) for p, (_, sha) in zip(files, entries))
    return fingerprints, file_hashes


def medical_merchant_source_check(server, rec):
    # Independent, static extra gate: use the actual absolute bytes copied
    # for this runner, not an earlier Workshop summary or a lucky world seed.
    merchant_inventory_refs, prefab_definitions, matched_files = [], [], []
    for row in rec["normalized_load_order"]:
        base = (server / row["materialized_config_entry"]).parent
        for file in base.rglob("*.xml"):
            raw = file.read_bytes()
            if b"scp_357mag" not in raw.lower() and b"merchantmedical" not in raw.lower():
                continue
            path = file.relative_to(server).as_posix()
            location = {"workshop_id": row["workshop_id"], "path": path, "sha256": digest(raw),
                        "profile_index": row["index"]}
            try:
                root = ET.fromstring(raw)
            except ET.ParseError:
                matched_files.append({**location, "parse": "BLOCKED"})
                continue
            for e in root.iter():
                attrs = {k.casefold(): v.casefold() for k, v in e.attrib.items()}
                if attrs.get("identifier") == "scp_357mag" and tag(e).casefold() == "item":
                    prefab_definitions.append(location)
                if attrs.get("identifier") == "merchantmedical":
                    for d in e.iter():
                        if any("scp_357mag" in str(v).casefold() for v in d.attrib.values()):
                            merchant_inventory_refs.append(location)
    if merchant_inventory_refs and not prefab_definitions:
        state = "BLOCKED_RAW_PREFAB_ABSENT"
    elif matched_files:
        state = "UNKNOWN_UNPARSED_RELEVANT_XML"
    elif merchant_inventory_refs:
        state = "STATIC_REFERENCE_AND_DEFINITION_PRESENT_EFFECTIVE_OVERRIDE_PENDING"
    else:
        state = "NO_EXACT_RAW_REFERENCE_FOUND_RUNTIME_SPAWN_NOT_PROVEN"
    unique = lambda rs: list({r["path"]: r for r in rs}.values())
    return {"status": state, "runtime_merchant_spawn_pass": False,
            "merchant_inventory_refs": unique(merchant_inventory_refs),
            "item_prefab_definitions": unique(prefab_definitions), "unparsed_files": matched_files,
            "boundary": "Package XML supports static triage only; not proof of effective override or a healthy medical merchant."}


class RequiredPage(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.classes = []
        self.item = False
        self.description = False
        self.section = False
        self.recognized = set()
        self.heading = False

    def handle_starttag(self, t, attributes):
        if t in {"img", "br", "link", "hr", "input", "meta", "source", "wbr", "area", "base", "col", "embed", "param", "track"}:
            return
        a = dict(attributes)
        classes = set((a.get("class") or "").split())
        self.item |= "workshopItemTitle" in classes
        self.description |= "workshopItemDescription" in classes
        self.section |= "requiredItemsContainer" in classes
        self.classes.append((t, classes))
        if t == "a" and any("requiredItemsContainer" in k for _, k in self.classes):
            parsed = urlparse(a.get("href") or "")
            if parsed.netloc in {"", "steamcommunity.com"} and parsed.path.rstrip("/") in {
                    "/sharedfiles/filedetails", "/workshop/filedetails"}:
                self.recognized.update(x for x in parse_qs(parsed.query).get("id", []) if ID.fullmatch(x))

    def handle_endtag(self, t):
        for i in range(len(self.classes) - 1, -1, -1):
            if self.classes[i][0] == t:
                del self.classes[i:]
                break

    def handle_data(self, data):
        if data.strip().casefold() == "required items":
            self.heading = True


def required_one(wid):
    url = f"https://steamcommunity.com/sharedfiles/filedetails/?id={wid}&l=english"
    try:
        with urlopen(Request(url, headers={"User-Agent": "QYZ-Barotrauma pre-play public dependency audit"}),
                     timeout=20) as resp:
            dest = urlparse(resp.geturl())
            if dest.netloc != "steamcommunity.com" or parse_qs(dest.query).get("id") != [wid]:
                return {"id": wid, "status": "UNKNOWN_REDIRECT"}
            raw = resp.read(4_000_001)
        if len(raw) > 4_000_000:
            return {"id": wid, "status": "UNKNOWN_RESPONSE_TOO_LARGE"}
        page = RequiredPage()
        page.feed(raw.decode("utf-8", "replace"))
        page.close()
        if not (page.item and page.description):
            return {"id": wid, "status": "UNKNOWN_ITEM_PAGE_LAYOUT"}
        if (page.heading or page.section) and not page.recognized:
            return {"id": wid, "status": "UNKNOWN_REQUIRED_SECTION_LAYOUT", "page_sha256": digest(raw)}
        return {"id": wid, "status": "PARSED", "required_ids": sorted(page.recognized), "page_sha256": digest(raw)}
    except HTTPError as err:
        return {"id": wid, "status": f"UNKNOWN_HTTP_{err.code}"}
    except (TimeoutError, URLError, OSError, ValueError) as err:
        return {"id": wid, "status": "UNKNOWN_" + type(err).__name__}


def required_receipt(path, manifest, active):
    raw = path.read_bytes()
    evidence=json.loads(raw)
    ts=datetime.fromisoformat(evidence["generated_utc"].replace("Z","+00:00"))
    age=datetime.now(timezone.utc)-ts
    readback=evidence["collection_readback"]
    if (age < -timedelta(minutes=5) or age > timedelta(days=2)
            or evidence.get("application")!="Barotrauma App ID 602960"
            or readback.get("ownerVerified") is not True or readback.get("visibility")!="Private"
            or readback.get("missingCount")!=0 or readback.get("duplicateChildCount")!=0
            or readback.get("manifestPresentCount")!=readback.get("manifestCount")
            or readback.get("noPrivacyChanges") is not True or readback.get("applyRequested") is not False):
        raise ValueError("Steamworks receipt is stale or does not attest the private collection manifest")
    manifest_raw=manifest.read_bytes()
    selected=set(s.strip() for s in manifest_raw.decode("utf-8-sig").splitlines() if s.strip())
    if len(selected)!=readback["manifestCount"] or any(not ID.fullmatch(k) for k in selected):
        raise ValueError("public collection manifest does not match the Steamworks readback counts")
    source_rows=evidence["workshop_public_rows"]
    by_id={row["id"]:row for row in source_rows}
    if len(by_id)!=len(source_rows):
        raise ValueError("duplicate item rows in Steamworks receipt")
    visited = set()
    stack = list(active)
    checked = []
    while stack:
        wid=stack.pop()
        if wid in visited:
            continue
        visited.add(wid)
        row=by_id.get(wid)
        if not row or row.get("status")!="OK" or row.get("visibility")!="Public":
            raise ValueError("missing/unreadable public Steamworks dependency row " + wid)
        children=row["children"]
        if len(set(children))!=len(children) or len(children)!=row["declaredChildren"] or any(not ID.fullmatch(k) for k in children):
            raise ValueError("invalid child count in Steamworks dependency row " + wid)
        stack.extend(children)
        checked.append({"id":wid,"required_ids":children,"recorded_workshop_update":row.get("update")})
    return {"authority":"public rows of owner read-only Steamworks receipt","receipt_sha256":digest(raw),
            "receipt_utc":evidence["generated_utc"],"public_collection_manifest_sha256":digest(manifest_raw),
            "rows":sorted(checked,key=lambda row:row["id"]), "required_subscription_ids": sorted(visited),
            "missing_subscription_ids":sorted(visited-selected), "metadata_only_not_required_in_runtime":sorted(visited-set(active))}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("step", choices=("plan", "required", "server"))
    p.add_argument("--artifacts", required=True, type=Path)
    p.add_argument("--server", type=Path)
    p.add_argument("--library", type=Path)
    p.add_argument("--steamcmd", type=Path)
    p.add_argument("--submarine", default="Azimuth")
    p.add_argument("--campaign-seed", default=os.environ.get("PREPLAY_CAMPAIGN_SEED") or None)
    p.add_argument("--profile", default=os.environ.get("PREPLAY_PROFILE", PROFILE.name))
    p.add_argument("--expected-profile-sha256", default=os.environ.get("PREPLAY_PROFILE_SHA256", ""))
    p.add_argument("--required-receipt", type=Path,
                   default=Path("projects/preplay_2026-12-08/STEAM_REQUIRED_ITEMS_LIVE_2026-12-08.json"))
    p.add_argument("--collection-manifest", type=Path, default=RELEASE / "collection/WORKSHOP_IDS_V2.txt")
    args = p.parse_args()
    out = args.artifacts.absolute()
    rec = metadata(args.step)
    rec["status"] = "FAIL"
    report = args.step + ".json"
    try:
        if not re.fullmatch(r"[A-Za-z0-9_.-]+\.xml", args.profile):
            raise ValueError("profile must be an XML filename under the release profiles directory")
        profile_path = PROFILE.parent / args.profile
        if not profile_path.resolve().is_relative_to(PROFILE.parent.resolve()):
            raise ValueError("profile symlink escapes the release profiles directory")
        raw_profile = (subprocess.check_output(["git", "cat-file", "blob", "HEAD:" + profile_path.as_posix()])
                       if os.environ.get("GITHUB_ACTIONS") == "true" else None)
        entries, ids, info = profile(profile_path, raw_profile)
        rec.update(info)
        if args.expected_profile_sha256 and info["profile_file_sha256"] != args.expected_profile_sha256.lower():
            raise ValueError("exact profile file hash mismatch")
        if os.environ.get("GITHUB_SHA") and rec["checked_out_sha"] != os.environ["GITHUB_SHA"]:
            raise ValueError("runner checkout SHA mismatch")
        if args.step == "plan":
            out.mkdir(parents=True, exist_ok=True)
            (out / "workshop_ids.txt").write_text("".join(f"{wid}\n" for wid in ids), encoding="ascii")
            rec["workshop_ids"] = ids
        elif args.step == "required":
            rec["steamworks"] = required_receipt(args.required_receipt, args.collection_manifest, ids)
            if rec["steamworks"]["missing_subscription_ids"]:
                raise ValueError("Steam Required Items subscription closure is incomplete for the private collection manifest")
        else:
            if (not args.server or not args.library or not args.steamcmd
                    or not re.fullmatch(r"[\w .()\[\]\-]{1,100}", args.submarine)):
                raise ValueError("missing ephemeral runner locations or invalid submarine name")
            if os.environ.get("RUNNER_OS") != "Windows" or os.environ.get("GITHUB_ACTIONS") != "true":
                raise ValueError("runtime execution allowed only in an isolated Windows GitHub Actions runner")
            if args.campaign_seed and not re.fullmatch(r"[A-Za-z0-9-]{3,30}",args.campaign_seed):
                raise ValueError("invalid isolated lobby seed")
            server = args.server.resolve()
            tmp = Path(os.environ["RUNNER_TEMP"]).resolve()
            if any(not q.resolve().is_relative_to(tmp) for q in (server, args.library, args.steamcmd, out)):
                raise ValueError("runtime paths must be under the GitHub Actions temporary directory")
            rec["requested_submarine"] = args.submarine
            if not (server / "DedicatedServer.exe").is_file():
                raise ValueError("SteamCMD did not install Windows Dedicated Server")
            materialize(server, args.library.resolve(), args.steamcmd.resolve(), entries, rec)
            rec["medical_merchant_extra_gate"] = medical_merchant_source_check(server, rec)
            rec["package_payload_fingerprints"], bound_files = package_payloads(server, rec)
            fresh = {}
            rec["fresh_windows_lifecycle"] = fresh
            saved_path = run_server(server, out, args.submarine, fresh, campaign_seed=args.campaign_seed)
            fresh["status"] = "PASS"
            assert saved_path is not None
            before_reload = file_receipt(saved_path)
            if before_reload != fresh["fresh_campaign_save_receipts"][0]:
                raise ValueError("save hash changed between initial normal exit and reload")
            drift = [p.relative_to(server).as_posix() for p, sha in bound_files
                     if not p.is_file() or file_receipt(p)["sha256"] != sha]
            rec["package_payload_drift_before_reload"] = drift
            if drift:
                raise ValueError("initial runtime modified a bound package source file")
            rec["reloaded_save_input"] = before_reload
            reload = {}
            rec["reload_windows_lifecycle"] = reload
            run_server(server, out, args.submarine, reload, reload_save={**before_reload, "verified_path": str(saved_path.resolve())})
            reload["status"] = "PASS"
        rec["status"] = "PASS"
    except (ValueError, OSError, subprocess.SubprocessError, KeyError, ET.ParseError, TypeError) as err:
        rec["failure"] = str(err)
    save(out, report, rec)
    print(json.dumps({k: v for k, v in rec.items() if k not in {"normalized_load_order", "results", "filelist_dependency_checks", "package_payload_fingerprints"}},
                     ensure_ascii=True, indent=2))
    return 0 if rec["status"] == "PASS" else 2


if __name__ == "__main__":
    sys.exit(main())
