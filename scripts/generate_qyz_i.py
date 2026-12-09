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
CELL_H = 160
SHELL = 32
GAP_LONG = 96
GAP_SHORT = 32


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

        # A simple sealed engineering shell. Internal partitions come in the
        # next iteration after load/round-start proves the base serialization.
        self.add_structure(st["outer_horizontal"], (left, top, total_w, SHELL))
        self.add_structure(st["outer_horizontal"], (left, top - total_h + SHELL, total_w, SHELL))
        self.add_structure(st["outer_vertical"], (left, top, SHELL, total_h))
        self.add_structure(st["outer_vertical"], (left + total_w - SHELL, top, SHELL, total_h))

        for room in self.bp["rooms"]:
            self.add_hull(room)

        # Gaps only between logical rooms that share a boundary.
        rooms = list(self.bp["rooms"])
        for i, a in enumerate(rooms):
            ax, ay, aw, ah = self.xy_rect(a)
            ar = ax + aw
            ab = ay - ah
            for b in rooms[i + 1:]:
                bx, by, bw, bh = self.xy_rect(b)
                br = bx + bw
                bb = by - bh
                if ar == bx or br == ax:
                    y_hi = min(ay, by)
                    y_lo = max(ab, bb)
                    if y_hi - y_lo >= GAP_LONG:
                        x = ar if ar == bx else br
                        cy = (y_hi + y_lo) // 2
                        self.add_gap((x - GAP_SHORT // 2, cy + GAP_LONG // 2, GAP_SHORT, GAP_LONG), True)
                if ab == by or bb == ay:
                    x_lo = max(ax, bx)
                    x_hi = min(ar, br)
                    if x_hi - x_lo >= GAP_LONG:
                        y = ab if ab == by else bb
                        cx = (x_lo + x_hi) // 2
                        self.add_gap((cx - GAP_LONG // 2, y + GAP_SHORT // 2, GAP_LONG, GAP_SHORT), False)

        # One path waypoint per room, plus a human spawn in the bridge.
        wp_elements: dict[str, ET.Element] = {}
        for rid in self.rooms:
            x, y = self.room_center(rid)
            wid, wel = self.add_waypoint(x, y, "Path")
            self.room_waypoints[rid] = wid
            wp_elements[rid] = wel
        bx, by = self.room_center("bridge", 32, 0)
        human_id, human = self.add_waypoint(bx, by, "Human")
        human.attrib["linkedto0"] = str(self.room_waypoints["bridge"])
        cx, cy = self.room_center("cargo", 0, 0)
        cargo_id, cargo = self.add_waypoint(cx, cy, "Cargo")
        cargo.attrib["linkedto0"] = str(self.room_waypoints["cargo"])

        # Link room-center waypoints when logical rectangles touch.
        for rid, room in self.rooms.items():
            ax, ay, aw, ah = self.xy_rect(room)
            ar, ab = ax + aw, ay - ah
            neighbours = []
            for oid, other in self.rooms.items():
                if oid == rid:
                    continue
                bx, by, bw, bh = self.xy_rect(other)
                br, bb = bx + bw, by - bh
                horizontal_touch = (ar == bx or br == ax) and min(ay, by) > max(ab, bb)
                vertical_touch = (ab == by or bb == ay) and min(ar, br) > max(ax, bx)
                if horizontal_touch or vertical_touch:
                    neighbours.append(self.room_waypoints[oid])
            for idx, dest in enumerate(sorted(set(neighbours))):
                wp_elements[rid].attrib[f"linkedto{idx}"] = str(dest)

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

        engine_a = item("engine_standard", "engine_room", 48, 24)
        engine_b = item("engine_standard", "engine_room", 48, -24)
        oxygen = item("oxygen_generator", "crew_supplies", 72)
        fab = item("fabricator", "fabrication", -64)
        decon = item("deconstructor", "fabrication", 64)
        medfab = item("medical_fabricator", "medical", 48)

        ballast_pumps = []
        for rid in ("ballast_fore", "ballast_mid", "ballast_aft"):
            ballast_pumps.append(item("pump", rid, components=[("Pump", {"IsOn": "True", "FlowPercentage": "0"})]))

        sump_rooms = ("bridge", "medical", "fabrication", "reactor_battery")
        sump_pairs = []
        for rid in sump_rooms:
            detector = item("water_detector", rid, -52, -36)
            pump = item("pump_small", rid, 52, -36, components=[("Pump", {"IsOn": "True", "FlowPercentage": "-100"})])
            sump_pairs.append((detector, pump))

        # LIFE / PROP / utility power. Separate buses share only the reactor
        # source in v0; battery ties are explicit rather than hidden logic.
        self.connect((reactor, "power_out", "output"), (life_j, "power", "output"))
        self.connect((reactor, "power_out", "output"), (prop_j, "power", "output"))
        self.connect((reactor, "power_out", "output"), (utility_j, "power", "output"))
        self.connect((life_j, "power", "output"), (nav, "power_in", "input"))
        self.connect((life_j, "power", "output"), (oxygen, "power_in", "input"))
        self.connect((prop_j, "power", "output"), (engine_a, "power_in", "input"))
        self.connect((prop_j, "power", "output"), (engine_b, "power_in", "input"))
        self.connect((utility_j, "power", "output"), (fab, "power_in", "input"))
        self.connect((utility_j, "power", "output"), (decon, "power_in", "input"))
        self.connect((life_j, "power", "output"), (medfab, "power_in", "input"))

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
