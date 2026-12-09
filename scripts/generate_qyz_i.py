#!/usr/bin/env python3
"""Generate the QYZ-I engineering prototype as a real Barotrauma .sub file.

This is intentionally a from-scratch generator. It consumes our logical
blueprint and an extracted prefab contract; it does not copy an official or
Workshop submarine layout.
"""
from __future__ import annotations

import argparse
import gzip
import json
import pathlib
import xml.etree.ElementTree as ET


CELL_W = 256
CELL_H = 256
SHELL = 32
DOOR_GAP_W = 34
DOOR_GAP_H = 208
HATCH_GAP_W = 128
HATCH_GAP_H = 59
LADDER_W = 11


class Builder:
    def __init__(self, blueprint: dict, contract: dict, game_version: str):
        self.bp = blueprint
        self.contract = contract
        self.game_version = game_version
        self.next_id = 1
        self.root = ET.Element("Submarine")
        self.items: dict[int, ET.Element] = {}
        self.item_ports: dict[int, dict[str, tuple[str, list[tuple[int, int]]]]] = {}
        self.rooms: dict[str, dict] = {}
        self.room_hull_ids: dict[str, int] = {}
        self.room_waypoints: dict[str, int] = {}
        self.external_interfaces: dict[str, dict[str, int]] = {}
        self.wire_ids: list[int] = []

    def alloc(self) -> int:
        out = self.next_id
        self.next_id += 1
        return out

    def xy_rect(self, room: dict) -> tuple[int, int, int, int]:
        cols = self.bp["coordinate_model"]["columns"]
        rows = self.bp["coordinate_model"]["rows"]
        total_w = cols * CELL_W
        total_h = rows * CELL_H
        left = -total_w // 2
        top = total_h // 2
        x = left + room["x"] * CELL_W
        y = top - room["y"] * CELL_H
        w = room["w"] * CELL_W
        h = room["h"] * CELL_H
        return x, y, w, h

    @staticmethod
    def rect_str(rect: tuple[int, int, int, int]) -> str:
        return ",".join(str(int(v)) for v in rect)

    def setup_root(self) -> None:
        v = self.bp["vessel"]
        cols = self.bp["coordinate_model"]["columns"]
        rows = self.bp["coordinate_model"]["rows"]
        self.root.attrib.update({
            "name": v["name"],
            "description": "QYZ-I engineering prototype: strong singleplayer+AI Tier 1 attack/expedition submarine.",
            "checkval": "0",
            "price": "9000",
            "tier": str(v["tier"]),
            "initialsuppliesspawned": "false",
            "noitems": "false",
            "lowfuel": "true",
            "type": "Player",
            "ismanuallyoutfitted": "true",
            "class": v["class"],
            "tags": "0",
            "outposttags": "",
            "triggeroutpostmissionevents": "",
            "gameversion": self.game_version,
            "dimensions": f"{cols * CELL_W},{rows * CELL_H}",
            "cargocapacity": "24",
            "recommendedcrewsizemin": str(v["crew"]["min"]),
            "recommendedcrewsizemax": str(v["crew"]["max"]),
            "recommendedcrewexperience": "CrewExperienceLow",
            "requiredcontentpackages": "Vanilla",
        })

    def add_structure(self, identifier: str, rect: tuple[int, int, int, int]) -> int:
        eid = self.alloc()
        ET.SubElement(self.root, "Structure", {
            "name": "",
            "identifier": identifier,
            "ID": str(eid),
            "rect": self.rect_str(rect),
        })
        return eid

    def add_hull(self, room: dict) -> int:
        eid = self.alloc()
        rect = self.xy_rect(room)
        ET.SubElement(self.root, "Hull", {
            "ID": str(eid),
            "rect": self.rect_str(rect),
            "water": "0",
            "RoomName": room["id"],
        })
        self.room_hull_ids[room["id"]] = eid
        return eid

    def add_gap(self, rect: tuple[int, int, int, int], horizontal: bool) -> int:
        eid = self.alloc()
        ET.SubElement(self.root, "Gap", {
            "ID": str(eid),
            "horizontal": "true" if horizontal else "false",
            "HiddenInGame": "False",
            "IsDisabled": "False",
            "Layer": "",
            "rect": self.rect_str(rect),
        })
        return eid

    def add_waypoint(self, x: int, y: int, spawn: str = "Path") -> tuple[int, ET.Element]:
        eid = self.alloc()
        el = ET.SubElement(self.root, "WayPoint", {
            "ID": str(eid),
            "x": str(x),
            "y": str(y),
            "spawn": spawn,
            "IsDisabled": "False",
            "Layer": "",
        })
        return eid, el

    def add_item(self, identifier: str, x: int, y: int, *, components: list[tuple[str, dict]] | None = None, attrs: dict | None = None) -> int:
        eid = self.alloc()
        a = {
            "name": "",
            "identifier": identifier,
            "ID": str(eid),
            "rect": f"{x},{y},0,0",
            "markedfordeconstruction": "false",
        }
        if attrs:
            a.update({k: str(v) for k, v in attrs.items()})
        el = ET.SubElement(self.root, "Item", a)
        if components:
            for tag, ca in components:
                ET.SubElement(el, tag, {k: str(v) for k, v in ca.items()})
        self.items[eid] = el
        self.item_ports[eid] = {}
        return eid

    def add_port(self, item_id: int, port_name: str, direction: str) -> None:
        ports = self.item_ports[item_id]
        if port_name not in ports:
            ports[port_name] = (direction, [])

    def connect(self, a: tuple[int, str, str], b: tuple[int, str, str], *, signal: bool = False) -> int:
        aid, aport, adir = a
        bid, bport, bdir = b
        self.add_port(aid, aport, adir)
        self.add_port(bid, bport, bdir)
        wid = self.alloc()
        wa = self.items[aid].attrib["rect"].split(",")
        wb = self.items[bid].attrib["rect"].split(",")
        ax, ay = int(wa[0]), int(wa[1])
        bx, by = int(wb[0]), int(wb[1])
        wire_ident = self.contract["prefabs"]["wire_signal" if signal else "wire_power"]["identifier"]
        wel = ET.SubElement(self.root, "Item", {
            "name": "",
            "identifier": wire_ident,
            "ID": str(wid),
            "rect": f"{ax},{ay},0,0",
            "markedfordeconstruction": "false",
            "HiddenInGame": "True",
        })
        ET.SubElement(wel, "Wire", {
            "nodes": f"{ax};{ay};{bx};{by}",
            "Width": "0.3",
            "NoAutoLock": "False",
            "UseSpriteDepth": "False",
        })
        self.item_ports[aid][aport][1].append((wid, 0))
        self.item_ports[bid][bport][1].append((wid, 1))
        self.wire_ids.append(wid)
        return wid

    def finalize_connection_panels(self) -> None:
        for iid, ports in self.item_ports.items():
            if not ports:
                continue
            panel = ET.SubElement(self.items[iid], "ConnectionPanel")
            for name, (direction, links) in ports.items():
                c = ET.SubElement(panel, direction, {"name": name})
                for wid, end in links:
                    ET.SubElement(c, "link", {"w": str(wid), "i": str(end)})

    def room_center(self, room_id: str, dx: int = 0, dy: int = 0) -> tuple[int, int]:
        r = self.rooms[room_id]
        x, y, w, h = self.xy_rect(r)
        return x + w // 2 + dx, y - h // 2 + dy

    def build_geometry(self) -> None:
        self.rooms = {r["id"]: r for r in self.bp["rooms"]}
        cols = self.bp["coordinate_model"]["columns"]
        rows = self.bp["coordinate_model"]["rows"]
        total_w = cols * CELL_W
        total_h = rows * CELL_H
        left = -total_w // 2
        top = total_h // 2
        st = self.contract["structures"]
        p = self.contract["prefabs"]

        # External pressure shell with two deliberate service openings:
        # one top docking hatch and one independent bottom EVA/repair hatch.
        bottom = top - total_h
        top_dock_x = self.room_center("upper_aft_airlock")[0] if self.rooms else left + total_w * 3 // 4
        bottom_exit_x = self.room_center("lower_airlock")[0] if self.rooms else left + total_w // 2
        opening_half = HATCH_GAP_W // 2 + SHELL // 2

        for cx, shell_y in ((top_dock_x, top), (bottom_exit_x, bottom + SHELL)):
            seg_left_end = cx - opening_half
            seg_right_start = cx + opening_half
            if seg_left_end > left:
                self.add_structure(st["outer_horizontal"], (left, shell_y, seg_left_end - left, SHELL))
            if seg_right_start < left + total_w:
                self.add_structure(st["outer_horizontal"], (seg_right_start, shell_y, left + total_w - seg_right_start, SHELL))

        self.add_structure(st["outer_vertical"], (left, top, SHELL, total_h))
        self.add_structure(st["outer_vertical"], (left + total_w - SHELL, top, SHELL, total_h))

        for room in self.bp["rooms"]:
            self.add_hull(room)

        # AI path graph is explicit: room centers never connect through a
        # physical partition unless a real door/hatch/ladder is generated.
        wp_elements: dict[int, ET.Element] = {}
        wp_links: dict[int, set[int]] = {}

        def new_wp(x: int, y: int, spawn: str = "Path", *, gap: int | None = None, ladder: int | None = None) -> int:
            wid, wel = self.add_waypoint(x, y, spawn)
            if gap is not None:
                wel.attrib["gap"] = str(gap)
            if ladder is not None:
                wel.attrib["ladders"] = str(ladder)
            wp_elements[wid] = wel
            wp_links[wid] = set()
            return wid

        def link_wp(a: int, b: int) -> None:
            wp_links[a].add(b)
            wp_links[b].add(a)

        for rid in self.rooms:
            x, y = self.room_center(rid)
            wid = new_wp(x, y)
            self.room_waypoints[rid] = wid

        # Human/cargo spawnpoints attach to stable room-center waypoints.
        bx, by = self.room_center("bridge", 32, 0)
        human = new_wp(bx, by, "Human")
        link_wp(human, self.room_waypoints["bridge"])
        cx, cy = self.room_center("cargo")
        cargo = new_wp(cx, cy, "Cargo")
        link_wp(cargo, self.room_waypoints["cargo"])

        vertical_access = {
            frozenset((edge["upper"], edge["lower"])): edge
            for edge in self.bp.get("access", {}).get("vertical_edges", [])
        }

        def add_vertical_wall_with_door(a: dict, b: dict, boundary_x: int, y_hi: int, y_lo: int) -> None:
            cy = (y_hi + y_lo) // 2
            opening_top = cy + DOOR_GAP_H // 2
            opening_bottom = cy - DOOR_GAP_H // 2
            wall_x = boundary_x - SHELL // 2
            upper_h = max(0, y_hi - opening_top)
            lower_h = max(0, opening_bottom - y_lo)
            if upper_h:
                self.add_structure(st["inner_vertical"], (wall_x, y_hi, SHELL, upper_h))
            if lower_h:
                self.add_structure(st["inner_vertical"], (wall_x, opening_bottom, SHELL, lower_h))

            gap_id = self.add_gap(
                (boundary_x - DOOR_GAP_W // 2, opening_top, DOOR_GAP_W, DOOR_GAP_H),
                True,
            )
            door_id = self.add_item(
                p["door"]["identifier"],
                boundary_x,
                cy,
                attrs={"linked": str(gap_id)},
            )
            door_wp = new_wp(boundary_x, cy, gap=gap_id)
            link_wp(self.room_waypoints[a["id"]], door_wp)
            link_wp(door_wp, self.room_waypoints[b["id"]])

        def add_horizontal_wall(
            a: dict,
            b: dict,
            boundary_y: int,
            x_lo: int,
            x_hi: int,
            edge: dict | None,
        ) -> None:
            wall_y = boundary_y + SHELL // 2
            if edge is None:
                self.add_structure(st["inner_horizontal"], (x_lo, wall_y, x_hi - x_lo, SHELL))
                return

            fraction = float(edge.get("x_fraction", 0.5))
            cx = int(x_lo + (x_hi - x_lo) * fraction)
            min_cx = x_lo + HATCH_GAP_W // 2 + SHELL
            max_cx = x_hi - HATCH_GAP_W // 2 - SHELL
            cx = max(min_cx, min(max_cx, cx))
            opening_left = cx - HATCH_GAP_W // 2
            opening_right = cx + HATCH_GAP_W // 2
            if opening_left > x_lo:
                self.add_structure(st["inner_horizontal"], (x_lo, wall_y, opening_left - x_lo, SHELL))
            if opening_right < x_hi:
                self.add_structure(st["inner_horizontal"], (opening_right, wall_y, x_hi - opening_right, SHELL))

            gap_id = self.add_gap(
                (opening_left, boundary_y + HATCH_GAP_H // 2, HATCH_GAP_W, HATCH_GAP_H),
                False,
            )
            hatch_id = self.add_item(
                p["hatch"]["identifier"],
                cx,
                boundary_y,
                attrs={"linked": str(gap_id)},
            )

            upper = a if self.room_center(a["id"])[1] > self.room_center(b["id"])[1] else b
            lower = b if upper is a else a
            upper_center_y = self.room_center(upper["id"])[1]
            lower_center_y = self.room_center(lower["id"])[1]
            ladder_top = upper_center_y + CELL_H // 3
            ladder_bottom = lower_center_y - CELL_H // 3
            ladder_h = max(CELL_H, ladder_top - ladder_bottom)
            ladder_id = self.add_item(
                p["ladder"]["identifier"],
                cx,
                boundary_y,
                components=[("Ladder", {})],
                attrs={"rect": f"{cx},{ladder_top},{LADDER_W},{ladder_h}"},
            )

            upper_wp = new_wp(cx, boundary_y + CELL_H // 4, ladder=ladder_id)
            hatch_wp = new_wp(cx, boundary_y, gap=gap_id, ladder=ladder_id)
            lower_wp = new_wp(cx, boundary_y - CELL_H // 4, ladder=ladder_id)
            link_wp(self.room_waypoints[upper["id"]], upper_wp)
            link_wp(upper_wp, hatch_wp)
            link_wp(hatch_wp, lower_wp)
            link_wp(lower_wp, self.room_waypoints[lower["id"]])

        # Every shared boundary receives a physical partition. Same-deck
        # side-by-side rooms get a door. Vertical deck transitions are sealed
        # unless they are explicitly listed in blueprint.access.vertical_edges.
        rooms = list(self.bp["rooms"])
        for i, a in enumerate(rooms):
            ax, ay, aw, ah = self.xy_rect(a)
            ar, ab = ax + aw, ay - ah
            for b in rooms[i + 1:]:
                bx, by, bw, bh = self.xy_rect(b)
                br, bb = bx + bw, by - bh

                if ar == bx or br == ax:
                    y_hi = min(ay, by)
                    y_lo = max(ab, bb)
                    if y_hi > y_lo:
                        boundary_x = ar if ar == bx else br
                        add_vertical_wall_with_door(a, b, boundary_x, y_hi, y_lo)

                if ab == by or bb == ay:
                    x_lo = max(ax, bx)
                    x_hi = min(ar, br)
                    if x_hi > x_lo:
                        boundary_y = ab if ab == by else bb
                        edge = vertical_access.get(frozenset((a["id"], b["id"])))
                        add_horizontal_wall(a, b, boundary_y, x_lo, x_hi, edge)

        # Top primary docking interface. This follows the current official
        # nav -> dockinghatch -> seal-hatch topology, while leaving the room
        # itself a normal floodable airlock.
        top_dock_x = self.room_center("upper_aft_airlock")[0]
        top_gap = self.add_gap(
            (top_dock_x - HATCH_GAP_W // 2, top + HATCH_GAP_H // 2, HATCH_GAP_W, HATCH_GAP_H),
            False,
        )
        top_seal = self.add_item(
            p["docking_seal_hatch"]["identifier"],
            top_dock_x,
            top,
            attrs={"linked": str(top_gap)},
        )
        top_dock = self.add_item(p["docking_hatch"]["identifier"], top_dock_x, top + 32)
        top_ladder = self.add_item(
            p["ladder"]["identifier"],
            top_dock_x,
            top,
            components=[("Ladder", {})],
            attrs={"rect": f"{top_dock_x},{top + 96},{LADDER_W},{CELL_H + 96}"},
        )
        top_inside_wp = new_wp(top_dock_x, top - 64, ladder=top_ladder)
        top_hatch_wp = new_wp(top_dock_x, top, gap=top_gap, ladder=top_ladder)
        top_outside_wp = new_wp(top_dock_x, top + 72, ladder=top_ladder)
        link_wp(self.room_waypoints["upper_aft_airlock"], top_inside_wp)
        link_wp(top_inside_wp, top_hatch_wp)
        link_wp(top_hatch_wp, top_outside_wp)
        self.external_interfaces["top_dock"] = {
            "docking": top_dock,
            "seal": top_seal,
            "gap": top_gap,
            "ladder": top_ladder,
        }

        # Independent bottom repair/EVA exit. It deliberately does not depend
        # on the docking control circuit, so a docking-system failure cannot
        # trap the crew inside the ship.
        bottom = top - total_h
        bottom_exit_x = self.room_center("lower_airlock")[0]
        bottom_gap = self.add_gap(
            (bottom_exit_x - HATCH_GAP_W // 2, bottom + HATCH_GAP_H // 2, HATCH_GAP_W, HATCH_GAP_H),
            False,
        )
        bottom_hatch = self.add_item(
            p["hatch"]["identifier"],
            bottom_exit_x,
            bottom,
            attrs={"linked": str(bottom_gap)},
        )
        bottom_ladder = self.add_item(
            p["ladder"]["identifier"],
            bottom_exit_x,
            bottom,
            components=[("Ladder", {})],
            attrs={"rect": f"{bottom_exit_x},{bottom + CELL_H - 64},{LADDER_W},{CELL_H + 128}"},
        )
        bottom_inside_wp = new_wp(bottom_exit_x, bottom + 64, ladder=bottom_ladder)
        bottom_hatch_wp = new_wp(bottom_exit_x, bottom, gap=bottom_gap, ladder=bottom_ladder)
        bottom_outside_wp = new_wp(bottom_exit_x, bottom - 72, ladder=bottom_ladder)
        link_wp(self.room_waypoints["lower_airlock"], bottom_inside_wp)
        link_wp(bottom_inside_wp, bottom_hatch_wp)
        link_wp(bottom_hatch_wp, bottom_outside_wp)
        self.external_interfaces["bottom_exit"] = {
            "hatch": bottom_hatch,
            "gap": bottom_gap,
            "ladder": bottom_ladder,
        }

        # Serialize reciprocal waypoint links only after all physical access
        # nodes exist, so there are no "teleport" path edges through walls.
        for wid, dests in wp_links.items():
            for idx, dest in enumerate(sorted(dests)):
                wp_elements[wid].attrib[f"linkedto{idx}"] = str(dest)

    def build_systems(self) -> None:
        p = self.contract["prefabs"]
        positions = {}

        def item(role: str, room: str, dx: int = 0, dy: int = 0, *, components=None, attrs=None) -> int:
            x, y = self.room_center(room, dx, dy)
            iid = self.add_item(p[role]["identifier"], x, y, components=components, attrs=attrs)
            positions[role + f"_{iid}"] = iid
            return iid

        nav = item("navigation", "bridge")
        reactor = item("reactor", "reactor_battery", -64)
        battery_a = item("battery", "reactor_battery", 48, 24)
        battery_b = item("battery", "reactor_battery", 96, -24)
        life_j = item("junction", "engineering_control", -64)
        prop_j = item("junction", "engineering_control", 0)
        utility_j = item("junction", "engineering_control", 64)
        weapon_j = item("junction", "fore_armory", 64)

        engine_a = item("engine_standard", "engine_room", 48, 24)
        engine_b = item("engine_standard", "engine_room", 48, -24)
        oxygen = item("oxygen_generator", "crew_supplies", 72)
        oxygen_outlet_ids = []
        for rid, room_spec in self.rooms.items():
            role = room_spec.get("role", "")
            if role == "ballast" or "airlock" in role:
                continue
            vx, vy = self.room_center(rid, 0, 72)
            outlet_role = "loose_vent" if rid == "crew_supplies" else "vent"
            outlet_attrs = {"tags": "hidden"} if outlet_role == "loose_vent" else None
            oxygen_outlet_ids.append(self.add_item(p[outlet_role]["identifier"], vx, vy, attrs=outlet_attrs))
        self.items[oxygen].attrib["linked"] = ",".join(str(v) for v in oxygen_outlet_ids)

        fab = item("fabricator", "fabrication", -64)
        decon = item("deconstructor", "fabrication", 64)
        medfab = item("medical_fabricator", "medical", 48)

        ballast_pumps = []
        for rid in ("ballast_fore", "ballast_mid", "ballast_aft"):
            ballast_pumps.append(item("pump", rid, components=[("Pump", {"IsOn": "True", "FlowPercentage": "0"})]))

        sump_rooms = ("bridge", "medical", "fabrication", "reactor_battery", "upper_aft_airlock", "lower_airlock")
        sump_pairs = []
        for rid in sump_rooms:
            detector = item("water_detector", rid, -52, -36)
            pump = item("pump_small", rid, 52, -36, components=[("Pump", {"IsOn": "True", "FlowPercentage": "-100"})])
            sump_pairs.append((detector, pump))

        # Practical storage/EVA layer. Standard AutoFill-capable official
        # containers let campaign starts populate useful gear without custom
        # infinite-resource logic. Two separated EVA points reduce repair runs.
        powered_eva = [
            item("diving_suit_locker", "fore_access", -72, 8),
            item("diving_suit_locker", "fore_access", 72, 8),
            item("oxygen_tank_shelf", "fore_access", 0, -56),
            item("diving_suit_locker", "lower_airlock", -72, 8),
            item("diving_suit_locker", "lower_airlock", 72, 8),
            item("oxygen_tank_shelf", "lower_airlock", 0, -56),
        ]
        for dx in (-72, 72):
            item("medical_cabinet", "medical", dx, -16)
        for dx in (-72, 72):
            item("supplies_cabinet", "crew_supplies", dx, -24)
            item("medium_steel_cabinet", "fabrication", dx, -24)
        item("supplies_cabinet", "fabrication", 0, -72)
        item("medium_steel_cabinet", "cargo", -72, -24)
        item("medium_steel_cabinet", "cargo", 72, -24)
        for dx in (-72, 0, 72):
            item("coilgun_ammo_shelf", "fore_armory", dx, -72)
            item("coilgun_ammo_shelf", "aft_weapon", dx, -72)

        # LIFE / PROP / utility power. Separate buses share only the reactor
        # source in v0; battery ties are explicit rather than hidden logic.
        self.connect((reactor, "power_out", "output"), (life_j, "power", "output"))
        self.connect((reactor, "power_out", "output"), (prop_j, "power", "output"))
        self.connect((reactor, "power_out", "output"), (utility_j, "power", "output"))
        self.connect((reactor, "power_out", "output"), (weapon_j, "power", "output"))
        self.connect((life_j, "power", "output"), (nav, "power_in", "input"))
        self.connect((life_j, "power", "output"), (oxygen, "power_in", "input"))
        self.connect((prop_j, "power", "output"), (engine_a, "power_in", "input"))
        self.connect((prop_j, "power", "output"), (engine_b, "power_in", "input"))
        self.connect((utility_j, "power", "output"), (fab, "power_in", "input"))
        self.connect((utility_j, "power", "output"), (decon, "power_in", "input"))
        self.connect((life_j, "power", "output"), (medfab, "power_in", "input"))
        for eva in powered_eva:
            self.connect((life_j, "power", "output"), (eva, "power_in", "input"))

        top_dock = self.external_interfaces["top_dock"]
        self.connect((nav, "toggle_docking", "output"), (top_dock["docking"], "toggle", "input"), signal=True)
        self.connect((life_j, "power", "output"), (top_dock["docking"], "power", "output"))
        self.connect((top_dock["docking"], "state_out", "output"), (top_dock["seal"], "set_state", "input"), signal=True)

        # Battery emergency tie: charge from LIFE, discharge into LIFE.
        for bat in (battery_a, battery_b):
            self.connect((life_j, "power", "output"), (bat, "power_in", "input"))
            self.connect((bat, "power_out", "output"), (life_j, "power", "output"))

        # Steering controls both engines and the three ballast pumps.
        self.connect((nav, "velocity_x_out", "output"), (engine_a, "set_force", "input"), signal=True)
        self.connect((nav, "velocity_x_out", "output"), (engine_b, "set_force", "input"), signal=True)
        for pump in ballast_pumps:
            self.connect((life_j, "power", "output"), (pump, "power_in", "input"))
            self.connect((nav, "velocity_y_out", "output"), (pump, "set_targetlevel", "input"), signal=True)

        # Local flood-control loops: water detector directly toggles its sump.
        for detector, pump in sump_pairs:
            self.connect((life_j, "power", "output"), (pump, "power_in", "input"))
            self.connect((detector, "signal_out", "output"), (pump, "set_active", "input"), signal=True)

        # Six practical Tier-1 weapon stations. Every turret gets its own
        # periscope and loader; two turrets share one supercapacitor. This
        # keeps the weapon pulse load off LIFE/PROP and uses common coilgun
        # ammunition instead of making T1 depend on rare late-game ammo.
        rows = self.bp["coordinate_model"]["rows"]
        ship_top = rows * CELL_H // 2
        ship_bottom = -ship_top
        weapon_specs = [
            ("top_fore", "upper_fore_weapon", self.room_center("upper_fore_weapon")[0], ship_top + 48, False, -64),
            ("top_mid", "upper_fore_weapon", self.room_center("medical")[0], ship_top + 48, False, 64),
            ("top_aft", "aft_weapon", self.room_center("aft_weapon")[0], ship_top + 48, False, 0),
            ("bottom_fore", "fore_armory", self.room_center("ballast_fore")[0], ship_bottom - 48, True, -64),
            ("bottom_mid", "lower_weapon", self.room_center("ballast_mid")[0], ship_bottom - 48, True, 0),
            ("bottom_aft", "aft_weapon", self.room_center("ballast_aft")[0], ship_bottom - 48, True, 64),
        ]

        supercaps = [
            item("supercapacitor", "fore_armory", -64, 32),
            item("supercapacitor", "lower_weapon", 0, 32),
            item("supercapacitor", "aft_weapon", 0, 32),
        ]
        for cap in supercaps:
            self.connect((weapon_j, "power", "output"), (cap, "power_in", "input"))

        for idx, (zone, control_room, turret_x, turret_y, flipped, control_dx) in enumerate(weapon_specs):
            loader = item("coilgun_loader", control_room, control_dx, -40)
            loader_x, loader_y = self.room_center(control_room, control_dx, -40)
            ammo = self.add_item(
                p["coilgun_ammo_box"]["identifier"],
                loader_x,
                loader_y,
                attrs={
                    "Scale": "0.5",
                    "OnInsertedEffectsApplied": "True",
                },
            )
            ET.SubElement(self.items[loader], "ItemContainer", {
                "ContainableRestrictions": "",
                "AutoFill": "True",
                "PickingTime": "0",
                "CanBePicked": "False",
                "LockGuiFramePosition": "False",
                "GuiFrameOffset": "0,0",
                "AllowInGameEditing": "True",
                "Msg": "ItemMsgInteractSelect",
                "contained": str(ammo),
                "ExtraStackSize": "0",
            })
            periscope = item("periscope", control_room, control_dx, 48)
            turret_attrs = {
                "linked": str(loader),
                "Scale": "0.5",
                "Tags": "smallturret,light,turret",
            }
            if flipped:
                turret_attrs["flippedy"] = "true"
            turret = self.add_item(
                p["coilgun"]["identifier"],
                turret_x,
                turret_y,
                attrs=turret_attrs,
            )
            cap = supercaps[idx // 2]
            self.connect((cap, "power_out", "output"), (turret, "power_in", "input"))
            self.connect((periscope, "position_out", "output"), (turret, "position_in", "input"), signal=True)
            self.connect((periscope, "trigger_out", "output"), (turret, "trigger_in", "input"), signal=True)

        self.finalize_connection_panels()

    def build(self) -> ET.Element:
        self.setup_root()
        self.build_geometry()
        self.build_systems()
        return self.root


def indent(elem: ET.Element, level: int = 0) -> None:
    pad = "\n" + "  " * level
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = pad + "  "
        for child in elem:
            indent(child, level + 1)
        if not child.tail or not child.tail.strip():
            child.tail = pad
    if level and (not elem.tail or not elem.tail.strip()):
        elem.tail = pad


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--blueprint", required=True)
    ap.add_argument("--contract", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--xml-output")
    ap.add_argument("--game-version", default="1.15.35.0")
    args = ap.parse_args()

    bp = json.loads(pathlib.Path(args.blueprint).read_text(encoding="utf-8"))
    contract = json.loads(pathlib.Path(args.contract).read_text(encoding="utf-8"))
    root = Builder(bp, contract, args.game_version).build()
    indent(root)
    xml_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)

    if args.xml_output:
        xp = pathlib.Path(args.xml_output)
        xp.parent.mkdir(parents=True, exist_ok=True)
        xp.write_bytes(xml_bytes)

    out = pathlib.Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(gzip.compress(xml_bytes, compresslevel=9, mtime=0))

    counts = {}
    for e in root.iter():
        counts[e.tag] = counts.get(e.tag, 0) + 1
    print(json.dumps({
        "output": str(out),
        "compressed_bytes": out.stat().st_size,
        "xml_bytes": len(xml_bytes),
        "counts": counts,
        "max_entity_id": max(int(e.attrib["ID"]) for e in root if "ID" in e.attrib),
        "requiredcontentpackages": root.attrib["requiredcontentpackages"],
        "gameversion": root.attrib["gameversion"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
