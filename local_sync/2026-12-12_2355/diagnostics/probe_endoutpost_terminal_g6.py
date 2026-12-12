#!/usr/bin/env python3
from __future__ import annotations
import argparse, gzip, hashlib, json, pathlib, re, struct, time, xml.etree.ElementTree as ET

from inspect_barotrauma_save import entries
from probe_station_transition_g6 import (
    Server, HARD_RE, accelerate_travel_endpoint, clean,
    ensure_live_client_character, grant_control_permission,
    inspect_save, request_campaign_selection, request_manage_round_transition,
    save_path_for, start_fake, stop_fake, wait_fake, wait_save,
)

def patch_save_to_terminal_approach(path: pathlib.Path):
    rows = list(entries(path))
    gi = next((i for i, (name, _) in enumerate(rows) if name.lower() == "gamesession.xml"), None)
    if gi is None:
        raise RuntimeError("gamesession.xml missing from campaign save")
    root = ET.fromstring(rows[gi][1])
    mode = root.find("MultiPlayerCampaign")
    if mode is None:
        mode = root.find("multiplayercampaign")
    mp = mode.find("map") if mode is not None else None
    if mp is None:
        raise RuntimeError("MultiPlayerCampaign/map missing")
    locations = {}
    for e in mp.findall("location"):
        try:
            locations[int(e.attrib["i"])] = e
        except Exception:
            pass
    adjacent = {i: [] for i in locations}
    for e in mp.findall("connection"):
        try:
            a, b = [int(x.strip()) for x in e.attrib["locations"].split(",", 1)]
        except Exception:
            continue
        if a in adjacent and b in adjacent:
            adjacent[a].append(b)
            adjacent[b].append(a)
    candidates = []
    for end, eloc in locations.items():
        if eloc.attrib.get("type", "").strip().lower() != "endlocation":
            continue
        for approach in adjacent.get(end, []):
            aloc = locations[approach]
            candidates.append({
                "end_index": end,
                "end_type": eloc.attrib.get("type", ""),
                "approach_index": approach,
                "approach_type": aloc.attrib.get("type", ""),
                "approach_name": aloc.attrib.get("name", ""),
                "neighbors": adjacent.get(end, []),
            })
    if not candidates:
        raise RuntimeError("campaign map has no connected EndLocation")
    candidates.sort(key=lambda x: (x["approach_type"].lower() != "none", len(x["neighbors"])))
    chosen = candidates[0]
    end_index = chosen["end_index"]
    approach_index = chosen["approach_index"]
    approach = locations[approach_index]
    old_current = mp.attrib.get("currentlocation", "")
    old_selected = mp.attrib.get("selectedlocation", "")
    mp.set("currentlocation", str(approach_index))
    mp.set("selectedlocation", str(end_index))
    approach.set("visited", "true")
    try:
        approach.set("TimesVisited", str(max(1, int(approach.attrib.get("TimesVisited", "0")))))
    except Exception:
        approach.set("TimesVisited", "1")
    rows[gi] = (rows[gi][0], ET.tostring(root, encoding="utf-8", xml_declaration=True))
    temp = path.with_suffix(path.suffix + ".terminal.tmp")
    with temp.open("wb") as raw_file, gzip.GzipFile(fileobj=raw_file, mode="wb", compresslevel=6, mtime=0) as out:
        for name, data in rows:
            encoded = name.encode("utf-16le")
            out.write(struct.pack("<i", len(name)))
            out.write(encoded)
            out.write(struct.pack("<i", len(data)))
            out.write(data)
    temp.replace(path)
    readback = inspect_save(path)
    if not readback or readback.get("current_index") != approach_index or readback.get("selected_index") != end_index:
        raise RuntimeError(f"terminal fixture readback mismatch: {readback}")
    return {
        "source_current_index": old_current,
        "source_selected_index": old_selected,
        "approach_index": approach_index,
        "approach_type": chosen["approach_type"],
        "approach_name": chosen["approach_name"],
        "end_location_index": end_index,
        "end_location_type": chosen["end_type"],
        "end_location_neighbor_indices": chosen["neighbors"],
        "fixture_save_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "fixture_readback": {
            "current_index": readback["current_index"],
            "selected_index": readback["selected_index"],
            "current": readback.get("current"),
            "selected": readback.get("selected"),
        },
        "method": "isolated CI fixture: move only the disposable generated campaign save to the final approach node; preserve its generated map graph and route; no user save is touched",
    }

def phase_one(server_root, fake_dll, outdir, save_name, submarine, campaign_seed):
    slog = outdir / "phase1.server.txt"
    flog = outdir / "phase1.fake.txt"
    sv = Server(server_root, slog)
    fakeproc = ff = None
    result = {}
    try:
        if not sv.wait_for(r"Server started", 120):
            raise RuntimeError("server did not start")
        fakeproc, ff = start_fake(fake_dll, server_root, flog, name="EndOutpostBot")
        lobby = wait_fake(flog, lambda st: st.get("connected") == 1 and st.get("lobby") == 1, 90)
        if lobby.get("connected") != 1:
            raise RuntimeError(f"fake client did not connect: {lobby}")
        sv.send(f'sub "{submarine}"', 1)
        seed_mark = sv.mark()
        sv.send(f'seed "{campaign_seed}"', 1)
        seed_window = clean(sv.since(seed_mark))[-4000:]
        sv.send("gamemode campaign", 1)
        if not sv.wait_for(r"Do you want to start a new campaign", 20):
            raise RuntimeError("new campaign prompt missing")
        sv.send("y", 1)
        if not sv.wait_for(r"Enter a save name", 20):
            raise RuntimeError("save-name prompt missing")
        mark = sv.mark()
        sv.send(save_name, 1)
        if not sv.wait_for_new(r"Campaign started!", 120, mark):
            raise RuntimeError("campaign did not start")
        if not sv.wait_for_new(r"Round started\.", 180, mark):
            raise RuntimeError("initial campaign round did not start")
        ingame = wait_fake(flog, lambda st: st.get("ingame") == 1, 90)
        if ingame.get("ingame") != 1:
            raise RuntimeError(f"fake client did not enter campaign: {ingame}")
        initial = wait_save(save_name, lambda x: x.get("current_index", -1) >= 0, 60)
        if not initial:
            raise RuntimeError("initial campaign save missing")
        result = {
            "server_started": True,
            "submarine": submarine,
            "campaign_seed": campaign_seed,
            "client_lobby": lobby,
            "client_ingame": ingame,
            "initial_save": {
                "sha256": initial.get("sha256"),
                "current_index": initial.get("current_index"),
                "current": initial.get("current"),
                "map_seed": initial.get("map_seed"),
            },
            "seed_command_window": seed_window,
        }
    except Exception as exc:
        result["probe_error"] = repr(exc)
    finally:
        stop_fake(fakeproc, ff)
        sv.stop()
    if "probe_error" in result:
        return result
    path = save_path_for(save_name)
    if path is None:
        result["probe_error"] = "campaign save path missing after server shutdown"
        return result
    try:
        result["terminal_fixture"] = patch_save_to_terminal_approach(path)
        result["fixture_pass"] = True
    except Exception as exc:
        result["fixture_pass"] = False
        result["fixture_error"] = repr(exc)
    return result

def phase_two(server_root, fake_dll, outdir, save_name, fixture):
    slog = outdir / "phase2.server.txt"
    flog = outdir / "phase2.fake.txt"
    sv = Server(server_root, slog)
    fakeproc = ff = None
    result = {}
    try:
        if not sv.wait_for(r"Server started", 120):
            raise RuntimeError("server did not restart")
        fakeproc, ff = start_fake(fake_dll, server_root, flog, name="EndOutpostBot")
        lobby = wait_fake(flog, lambda st: st.get("connected") == 1 and st.get("lobby") == 1, 90)
        if lobby.get("connected") != 1:
            raise RuntimeError(f"reload client did not connect: {lobby}")
        sv.send("gamemode campaign", 1)
        if not sv.wait_for(r"Do you want to start a new campaign", 20):
            raise RuntimeError("reload campaign prompt missing")
        sv.send("n", 1)
        if not sv.wait_for(r"Saved campaigns:", 20):
            raise RuntimeError("saved campaigns list missing")
        load_mark = sv.mark()
        sv.send("0", 1)
        if not sv.wait_for_new(r"Campaign loaded!", 120, load_mark):
            raise RuntimeError("terminal fixture campaign did not load")
        if not sv.wait_for_new(r"Round started\.", 180, load_mark):
            raise RuntimeError("terminal approach round did not start")
        ingame = wait_fake(flog, lambda st: st.get("ingame") == 1, 90)
        if ingame.get("ingame") != 1:
            raise RuntimeError(f"reload client not in terminal approach round: {ingame}")
        approach = fixture["approach_index"]
        end_index = fixture["end_location_index"]
        loaded = wait_save(save_name, lambda x: x.get("current_index") == approach, 60)
        if not loaded:
            raise RuntimeError(f"terminal approach save not loaded at {approach}")
        if loaded.get("selected_index") != end_index:
            raise RuntimeError(f"EndLocation selection drift: {loaded.get('selected_index')} != {end_index}")
        info_before = sv.info(4)
        character = ensure_live_client_character(sv, flog, "EndOutpostBot", "EndOutpostWitnessA")
        client_name = character["client_name"]
        selection_permission = grant_control_permission(sv, client_name, "ManageMap", "select EndLocation")
        selection = request_campaign_selection(
            server_root, flog, approach, end_index, "approach->EndLocation"
        )
        info_selected = sv.info(3)
        leave = request_manage_round_transition(
            sv, server_root, client_name, "approach->EndLocation", flog
        )
        if not sv.wait_for_new(r"Transitioning to ", 60, leave["mark"]):
            raise RuntimeError("approach did not enter production transition toward EndLocation")
        if not sv.wait_for_new(r"Round started\.", 180, leave["mark"]):
            raise RuntimeError("EndLocation approach travel round did not start")
        travel_client = wait_fake(flog, lambda st: st.get("ingame") == 1, 90)
        if travel_client.get("ingame") != 1:
            raise RuntimeError(f"fake client not in EndLocation approach travel: {travel_client}")
        travel_character = ensure_live_client_character(
            sv, flog, "EndOutpostBot", "EndOutpostWitnessTravel"
        )
        acceleration = accelerate_travel_endpoint(sv, "approach->EndLocation")
        transition_seen = sv.wait_for_new(
            r"Transitioning to ", 120, acceleration["mark"]
        )
        final_save = wait_save(
            save_name,
            lambda x: x.get("current_index") == end_index,
            120,
        )
        final_info = sv.info(4)
        final_round_started = sv.wait_for_new(
            r"Round started\.", 120, acceleration["mark"]
        )
        hard_errors = [
            line for line in clean(sv.text()).splitlines()
            if HARD_RE.search(line)
        ][-100:]
        endoutpost_output = acceleration.get("endoutpost_receipt", {}).get("output", "")
        result = {
            "server_started": True,
            "client_lobby": lobby,
            "client_ingame_at_approach": ingame,
            "loaded_approach_save": {
                "current_index": loaded.get("current_index"),
                "selected_index": loaded.get("selected_index"),
                "current": loaded.get("current"),
                "selected": loaded.get("selected"),
            },
            "campaigninfo_before_selection": info_before,
            "selection_permission": selection_permission,
            "manage_campaign_selection": selection,
            "campaigninfo_after_selection": info_selected,
            "client_character": character,
            "manage_round_leave": leave,
            "approach_travel_round_started": True,
            "client_ingame_at_travel": travel_client,
            "travel_character": travel_character,
            "endoutpost_acceleration": acceleration,
            "endoutpost_command_output": endoutpost_output[-8000:],
            "production_transition_seen": transition_seen,
            "final_location_save": {
                "current_index": (final_save or {}).get("current_index"),
                "selected_index": (final_save or {}).get("selected_index"),
                "current": (final_save or {}).get("current"),
                "sha256": (final_save or {}).get("sha256"),
            } if final_save else None,
            "final_campaigninfo": final_info,
            "final_round_started": final_round_started,
            "hard_errors": hard_errors,
        }
    except Exception as exc:
        result["probe_error"] = repr(exc)
        result["server_tail"] = clean(sv.text())[-16000:]
        result["fake_tail"] = flog.read_text(encoding="utf-8", errors="replace")[-8000:] if flog.exists() else ""
    finally:
        stop_fake(fakeproc, ff)
        sv.stop()
    end_index = fixture["end_location_index"]
    final = result.get("final_location_save") or {}
    acceleration = result.get("endoutpost_acceleration") or {}
    mode = acceleration.get("mode")
    output = str(result.get("endoutpost_command_output") or "")
    result["pass"] = bool(
        result.get("server_started") is True
        and result.get("approach_travel_round_started") is True
        and (result.get("manage_campaign_selection") or {}).get("flag_consumed") is True
        and (result.get("manage_campaign_selection") or {}).get("send_marker_seen") is True
        and (result.get("manage_round_leave") or {}).get("flag_consumed") is True
        and (result.get("manage_round_leave") or {}).get("send_marker_seen") is True
        and result.get("client_character", {}).get("pass") is True
        and result.get("travel_character", {}).get("pass") is True
        and mode == "teleportsub endoutpost"
        and not re.search(r"no outpost at the end|Can't teleport|no level loaded", output, re.I)
        and result.get("production_transition_seen") is True
        and final.get("current_index") == end_index
        and not result.get("hard_errors")
        and "probe_error" not in result
    )
    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True, type=pathlib.Path)
    ap.add_argument("--fake-client", required=True, type=pathlib.Path)
    ap.add_argument("--out", required=True, type=pathlib.Path)
    ap.add_argument("--save-name", required=True)
    ap.add_argument("--sub", required=True)
    ap.add_argument("--campaign-seed", default="QYZG6V1-01")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    phase1 = phase_one(
        args.server, args.fake_client, args.out, args.save_name, args.sub, args.campaign_seed
    )
    fixture = phase1.get("terminal_fixture")
    phase2 = phase_two(
        args.server, args.fake_client, args.out, args.save_name, fixture
    ) if phase1.get("fixture_pass") else {"pass": False, "skipped": "fixture preparation failed"}
    result = {
        "schema": "qyz.g6.endoutpost-terminal.v1",
        "game_version": "1.15.38.1",
        "submarine": args.sub,
        "campaign_seed": args.campaign_seed,
        "phase1": phase1,
        "phase2": phase2,
        "pass": bool(phase1.get("fixture_pass") and phase2.get("pass")),
        "acceptance_scope": (
            "real dedicated server campaign; isolated disposable save repositioned to the generated "
            "final approach node; production ManageCampaign and ManageRound packets; actual "
            "teleportsub endoutpost docking; production campaign transition into EndLocation; "
            "no user save or live client state modified"
        ),
    }
    (args.out / "RESULT.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["pass"] else 2)

if __name__ == "__main__":
    main()
