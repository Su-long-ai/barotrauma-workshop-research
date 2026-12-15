from __future__ import annotations

import argparse
import copy
import gzip
import json
import pathlib
import random
import shutil
import tempfile
import tkinter as tk
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

import qyz_render

DEFAULT_SUB = pathlib.Path(r"C:\Users\33086\Desktop\QYZ-OMEGA_OWNER_REVIEW_R18.sub")
ALLOWED_ENTITY_TAGS = {"Item", "Structure", "Hull", "Gap", "WayPoint", "LinkedSubmarine"}


def _fmt_num(v: float) -> str:
    if abs(v - round(v)) < 1e-6:
        return str(int(round(v)))
    return f"{v:.3f}".rstrip("0").rstrip(".")


def _parse_rect(text: str) -> tuple[float, float, float, float]:
    vals = [float(x.strip()) for x in str(text).split(",")]
    while len(vals) < 4:
        vals.append(0.0)
    return tuple(vals[:4])


def _serialize_root(root: ET.Element) -> bytes:
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def _load_root(path: pathlib.Path) -> ET.Element:
    with path.open("rb") as f:
        head = f.read(2)
    if head == b"\x1f\x8b":
        with gzip.open(path, "rb") as f:
            return ET.parse(f).getroot()
    return ET.parse(path).getroot()


def _write_sub(path: pathlib.Path, root: ET.Element) -> None:
    data = _serialize_root(root)
    blob = gzip.compress(data, compresslevel=9, mtime=0)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".qyz.tmp")
    tmp.write_bytes(blob)
    tmp.replace(path)


def _next_id(root: ET.Element) -> int:
    ids = []
    for e in root.iter():
        raw = e.attrib.get("ID", "")
        if raw.isdigit():
            ids.append(int(raw))
    return max(ids, default=0) + 1


def _iter_top_entities(root: ET.Element):
    for e in list(root):
        if e.tag in ALLOWED_ENTITY_TAGS:
            yield e


def discover_required_mod_dirs(root: ET.Element) -> tuple[list[pathlib.Path], list[str]]:
    raw = root.attrib.get("requiredcontentpackages", "")
    required = [x.strip() for x in raw.split(",") if x.strip()]
    required = [x for x in required if x.lower() not in ("vanilla", "home & harbor expansion")]
    if not required or not qyz_render.WORKSHOP.exists():
        return [], required

    wanted = {x.lower(): x for x in required}
    found: dict[str, pathlib.Path] = {}
    for moddir in qyz_render.WORKSHOP.iterdir():
        if not moddir.is_dir():
            continue
        fl = moddir / "filelist.xml"
        if not fl.exists():
            continue
        try:
            cp = ET.parse(fl).getroot()
        except Exception:
            continue
        names = [cp.attrib.get("name", "")]
        names.extend(x.strip() for x in cp.attrib.get("altnames", "").split(",") if x.strip())
        for name in names:
            low = name.lower()
            if low in wanted:
                found[low] = moddir
    missing = [orig for low, orig in wanted.items() if low not in found]
    dirs = [found[x.lower()] for x in required if x.lower() in found]
    return dirs, missing


def _normalize_for_save(root: ET.Element) -> int:
    fixed = 0
    # Both MapEntity/Structure loading and Item.Load assume an explicit name
    # attribute exists, even when identifier is the actual lookup key.
    for e in root.iter("Structure"):
        if "name" not in e.attrib:
            e.set("name", e.attrib.get("identifier", ""))
            fixed += 1
    for e in root.iter("Item"):
        if "name" not in e.attrib:
            e.set("name", "")
            fixed += 1
    return fixed


def validate_root(root: ET.Element, prefab_db: qyz_render.PrefabDB | None = None) -> dict:
    errors: list[str] = []
    warnings: list[str] = []

    if root.tag != "Submarine":
        errors.append(f"root tag is {root.tag!r}, expected 'Submarine'")

    missing_structure_names = [e for e in root.iter("Structure") if "name" not in e.attrib]
    if missing_structure_names:
        errors.append(f"{len(missing_structure_names)} Structure element(s) missing required name attribute")
    missing_item_names = [e for e in root.iter("Item") if "name" not in e.attrib]
    if missing_item_names:
        errors.append(f"{len(missing_item_names)} Item element(s) missing required name attribute")

    scopes: list[tuple[str, list[ET.Element]]] = []
    main = [e for e in list(root) if e.tag != "LinkedSubmarine"]
    scopes.append(("Submarine", main))
    for linked in root.iter("LinkedSubmarine"):
        scopes.append((f"LinkedSubmarine:{linked.attrib.get('name','')}", list(linked)))

    for scope_name, elements in scopes:
        id_elems = [(int(e.attrib["ID"]), e) for e in elements if e.attrib.get("ID", "").isdigit()]
        counts = Counter(i for i, _ in id_elems)
        dup = sorted(i for i, n in counts.items() if n > 1)
        if dup:
            errors.append(f"{scope_name}: duplicate IDs {dup[:12]}")
        ids = set(counts)
        missing_refs = []
        for e in elements:
            for key in ("linked", "contained", "gap", "ladders", "linkedto"):
                for p in e.attrib.get(key, "").split(","):
                    p = p.strip()
                    if p.isdigit() and int(p) not in ids:
                        missing_refs.append((e.tag, e.attrib.get("ID"), key, p))
            for k, v in e.attrib.items():
                if k.lower().startswith("linkedto") and v.isdigit() and int(v) not in ids:
                    missing_refs.append((e.tag, e.attrib.get("ID"), k, v))
            if e.tag == "Item":
                cp = e.find("ConnectionPanel")
                if cp is not None:
                    for ce in list(cp):
                        for lk in ce.findall("link"):
                            wid = lk.attrib.get("w", "")
                            if wid.isdigit() and int(wid) not in ids:
                                missing_refs.append(("link", e.attrib.get("ID"), "w", wid))
        if missing_refs:
            errors.append(f"{scope_name}: {len(missing_refs)} missing ID reference(s), first={missing_refs[:4]}")

        # Saved inventory containment lives on child ItemContainer components,
        # not on the Item root. Validate those IDs in the same submarine scope
        # and ensure an item is not claimed by multiple containers.
        item_ids = {str(i) for i, e in id_elems if e.tag == "Item"}
        contained_owners = defaultdict(list)
        bad_contained_refs = []
        for owner in elements:
            if owner.tag != "Item":
                continue
            owner_id = owner.attrib.get("ID", "")
            for idx, ic in enumerate(owner.findall("ItemContainer")):
                # Commas separate inventory slots; semicolons separate
                # multiple item IDs stacked/grouped inside the same slot (notably
                # CircuitBox backing items).
                raw_contained = ic.attrib.get("contained", "").replace(";", ",")
                for raw_id in raw_contained.split(","):
                    cid = raw_id.strip()
                    if not cid:
                        continue
                    if cid not in item_ids:
                        bad_contained_refs.append((owner_id, idx, cid))
                    contained_owners[cid].append((owner_id, idx))
        if bad_contained_refs:
            errors.append(f"{scope_name}: ItemContainer contained ref(s) target missing/non-Item IDs, first={bad_contained_refs[:8]}")
        multi_contained = [(cid, owners) for cid, owners in contained_owners.items() if len(owners) > 1]
        if multi_contained:
            errors.append(f"{scope_name}: Item(s) contained by multiple ItemContainers, first={multi_contained[:8]}")

        # ConnectionPanel links must target Wire items in the same ID scope.
        wire_by_id = {
            str(i): e for i, e in id_elems
            if e.tag == "Item" and e.find("Wire") is not None
        }
        wire_refs = defaultdict(list)
        invalid_wire_targets = []
        overfull_connections = []
        for owner in elements:
            if owner.tag != "Item":
                continue
            cp = owner.find("ConnectionPanel")
            if cp is None:
                continue
            owner_id = owner.attrib.get("ID", "")
            prefab_limits = {}
            if prefab_db is not None:
                ident = owner.attrib.get("identifier", "")
                prefab = prefab_db.resolve(ident) if ident else None
                prefab_cp = prefab.find("ConnectionPanel") if prefab is not None else None
                if prefab_cp is not None:
                    for prefab_conn in list(prefab_cp):
                        if prefab_conn.tag not in ("input", "output"):
                            continue
                        pname = prefab_conn.attrib.get("name", "")
                        try:
                            prefab_limits[pname] = int(prefab_conn.attrib.get("maxwires", "5"))
                        except Exception:
                            prefab_limits[pname] = 5
            for conn in list(cp):
                conn_name = conn.attrib.get("name", "")
                links = conn.findall("link")
                # Barotrauma defaults connection terminals to five wires, but
                # individual prefabs can be stricter (e.g. reactor power_out=1)
                # or explicitly looser. Validate against the resolved prefab.
                max_wires = prefab_limits.get(conn_name, 5)
                if len(links) > max_wires:
                    overfull_connections.append((owner_id, conn_name, len(links), max_wires))
                for lk in links:
                    wid = lk.attrib.get("w", "")
                    if not wid:
                        continue
                    if wid not in wire_by_id:
                        if wid.isdigit() and int(wid) in ids:
                            invalid_wire_targets.append((owner_id, conn_name, wid))
                        continue
                    wire_refs[wid].append((owner_id, conn_name, lk.attrib.get("i", "")))
        if invalid_wire_targets:
            errors.append(f"{scope_name}: ConnectionPanel link(s) target non-Wire entity IDs, first={invalid_wire_targets[:8]}")
        if overfull_connections:
            errors.append(
                f"{scope_name}: ConnectionPanel terminal(s) exceed resolved in-game wire limit, "
                f"first=(item, connection, saved_links, max_wires) {overfull_connections[:8]}"
            )

        malformed_wires = []
        dangling_wires = []
        for wid, wire_item in wire_by_id.items():
            refs = wire_refs.get(wid, [])
            if len(refs) == 0:
                # A completely loose wire item can be legitimate cargo/decor.
                continue
            if len(refs) != 2:
                dangling_wires.append((wid, len(refs)))
                continue
            endpoints = {(owner, conn) for owner, conn, _ in refs}
            endpoint_indices = {idx for _, _, idx in refs}
            if len(endpoints) != 2 or endpoint_indices != {"0", "1"}:
                malformed_wires.append((wid, refs))
                continue
            wn = wire_item.find("Wire")
            raw_nodes = wn.attrib.get("nodes", "") if wn is not None else ""
            vals = [v for v in raw_nodes.split(";") if v != ""]
            if vals:
                try:
                    nums = [float(v) for v in vals]
                    nodes_ok = len(nums) >= 4 and len(nums) % 2 == 0
                except Exception:
                    nodes_ok = False
                if not nodes_ok:
                    malformed_wires.append((wid, "invalid nodes"))
        if dangling_wires:
            errors.append(f"{scope_name}: one/multi-ended Wire item(s), first={dangling_wires[:8]}")
        if malformed_wires:
            errors.append(f"{scope_name}: malformed Wire endpoint/node data, first={malformed_wires[:8]}")

        waypoint_by_id = {str(i): e for i, e in id_elems if e.tag == "WayPoint"}
        asymmetric_waypoints = []
        for wid, wp in waypoint_by_id.items():
            links = [
                v for k, v in wp.attrib.items()
                if k.lower().startswith("linkedto") and v.isdigit()
            ]
            for target_id in links:
                target = waypoint_by_id.get(target_id)
                if target is None:
                    continue
                reverse = {
                    v for k, v in target.attrib.items()
                    if k.lower().startswith("linkedto") and v.isdigit()
                }
                if wid not in reverse:
                    asymmetric_waypoints.append((wid, target_id))
        if asymmetric_waypoints:
            errors.append(f"{scope_name}: asymmetric WayPoint link(s), first={asymmetric_waypoints[:8]}")

        # Human/Cargo spawn points are intentionally isolated. Only navigation
        # WayPoints (spawn=Path) must form one connected graph per submarine scope.
        path_wp = {
            wid: wp for wid, wp in waypoint_by_id.items()
            if wp.attrib.get("spawn", "Path").lower() == "path"
        }
        if len(path_wp) > 1:
            adjacency = {wid: set() for wid in path_wp}
            for wid, wp in path_wp.items():
                for k, v in wp.attrib.items():
                    if k.lower().startswith("linkedto") and v in path_wp:
                        adjacency[wid].add(v)
                        adjacency[v].add(wid)
            seen = set()
            components = []
            for start in path_wp:
                if start in seen:
                    continue
                stack = [start]
                seen.add(start)
                comp = []
                while stack:
                    u = stack.pop()
                    comp.append(u)
                    for v in adjacency[u]:
                        if v not in seen:
                            seen.add(v)
                            stack.append(v)
                components.append(comp)
            if len(components) != 1:
                sizes = sorted((len(c) for c in components), reverse=True)
                errors.append(f"{scope_name}: Path WayPoint graph disconnected; component sizes={sizes[:12]}")

            # Very long direct path edges are usually stale splice/remap links.
            # Treat them as a review warning, not a universal hard error: large
            # submarines can intentionally have long unobstructed segments.
            long_edges = []
            seen_edges = set()
            for wid, wp in path_wp.items():
                try:
                    x1 = float(wp.attrib.get("x", 0))
                    y1 = float(wp.attrib.get("y", 0))
                except Exception:
                    continue
                for k, target_id in wp.attrib.items():
                    if not k.lower().startswith("linkedto") or target_id not in path_wp:
                        continue
                    edge = tuple(sorted((wid, target_id)))
                    if edge in seen_edges:
                        continue
                    seen_edges.add(edge)
                    target = path_wp[target_id]
                    try:
                        x2 = float(target.attrib.get("x", 0))
                        y2 = float(target.attrib.get("y", 0))
                    except Exception:
                        continue
                    d2 = (x2-x1)*(x2-x1) + (y2-y1)*(y2-y1)
                    if d2 > 2500*2500:
                        long_edges.append((wid, target_id, round(d2 ** 0.5, 1)))
            if long_edges:
                warnings.append(f"{scope_name}: suspicious Path WayPoint edge(s) >2500 units, first={long_edges[:8]}")

    # Saved starting water is gameplay state, not just editor metadata. A hull
    # containing more water than its geometric volume is always invalid; any
    # non-zero starting water is surfaced for explicit review even in wet rooms.
    overfilled_hulls = []
    initially_wet_hulls = []
    for hull in [e for e in list(root) if e.tag == "Hull"]:
        try:
            _, _, hw, hh = _parse_rect(hull.attrib.get("rect", "0,0,0,0"))
            capacity = abs(hw * hh)
            water = float(hull.attrib.get("water", "0") or 0)
        except Exception:
            continue
        if water > capacity + max(1.0, capacity * 0.001):
            overfilled_hulls.append((hull.attrib.get("ID", ""), round(water, 2), round(capacity, 2)))
        elif water > 0.001:
            initially_wet_hulls.append((hull.attrib.get("ID", ""), round(water, 2), hull.attrib.get("RoomName", "")))
    if overfilled_hulls:
        errors.append(f"Hull(s) start with water exceeding geometric volume: {overfilled_hulls[:12]}")
    if initially_wet_hulls:
        warnings.append(f"Hull(s) start with non-zero water and require explicit review: {initially_wet_hulls[:12]}")

    # Mirror Gap.FindHulls' two probe points closely enough to catch gaps
    # that resolve to no Hull or to the same Hull on both sides. One-Hull gaps are
    # valid exterior openings and are therefore allowed.
    root_hulls = [e for e in list(root) if e.tag == "Hull"]
    def _hull_bounds_for_gate(h):
        x, y, w, hh = _parse_rect(h.attrib.get("rect", "0,0,0,0"))
        return x, y-hh, x+w, y
    def _find_hull_for_gate(px, py):
        hits = []
        for h in root_hulls:
            x1, y1, x2, y2 = _hull_bounds_for_gate(h)
            if x1 <= px <= x2 and y1 <= py <= y2:
                hits.append((abs((x2-x1)*(y2-y1)), h))
        return min(hits, key=lambda z:z[0])[1] if hits else None
    zero_hull_gaps = []
    same_hull_gaps = []
    for gap in [e for e in list(root) if e.tag == "Gap"]:
        x, y, w, hh = _parse_rect(gap.attrib.get("rect", "0,0,0,0"))
        horizontal = gap.attrib.get("horizontal", "false").lower() == "true"
        if horizontal:
            probes = ((x-1, y-hh/2), (x+w+1, y-hh/2))
        else:
            probes = ((x+w/2, y+1), (x+w/2, y-hh-1))
        hs = [_find_hull_for_gate(*p) for p in probes]
        if hs[0] is None and hs[1] is None:
            zero_hull_gaps.append(gap.attrib.get("ID", ""))
        if hs[0] is not None and hs[0] is hs[1]:
            same_hull_gaps.append(gap.attrib.get("ID", ""))
    if zero_hull_gaps:
        errors.append(f"Gap(s) resolve to no Hull using Gap.FindHulls-style probes: {zero_hull_gaps[:12]}")
    if same_hull_gaps:
        errors.append(f"Gap(s) resolve to the same Hull on both sides: {same_hull_gaps[:12]}")

    # LinkedSubmarine.linkedto is a comma-separated reference into the parent
    # submarine scope rather than the nested LinkedSubmarine ID scope.
    main_ids = {
        int(e.attrib["ID"]) for e in list(root)
        if e.tag != "LinkedSubmarine" and e.attrib.get("ID", "").isdigit()
    }
    broken_linked_sub_refs = []
    for linked_sub in root.findall("LinkedSubmarine"):
        for p in linked_sub.attrib.get("linkedto", "").split(","):
            p = p.strip()
            if p.isdigit() and int(p) not in main_ids:
                broken_linked_sub_refs.append((linked_sub.attrib.get("name",""), p))
    if broken_linked_sub_refs:
        errors.append(f"LinkedSubmarine parent link reference(s) missing: {broken_linked_sub_refs[:8]}")

    if prefab_db is not None:
        unresolved = Counter()
        for e in root.iter():
            if e.tag not in ("Item", "Structure"):
                continue
            ident = e.attrib.get("identifier", "")
            if ident and prefab_db.resolve(ident) is None:
                unresolved[ident] += 1
        if unresolved:
            sample = ", ".join(f"{k}×{v}" for k, v in unresolved.most_common(8))
            errors.append(f"unresolved prefab identifiers/variant bases in active content database: {sample}")

        # Functional static audit: mirror the oxygen-generator contract rather
        # than requiring symmetric XML links. OxygenGenerator.GetVents() walks
        # only the generator item's linkedTo list. Vents with
        # LinkWithOtherVentsIdOrTag link themselves automatically at round start.
        root_items = [e for e in list(root) if e.tag == "Item"]
        item_by_id = {e.attrib.get("ID", ""): e for e in root_items if e.attrib.get("ID")}
        oxygen_generators = []
        vent_items = []
        auto_vent_ids = set()
        for item in root_items:
            ident = item.attrib.get("identifier", "")
            prefab = prefab_db.resolve(ident) if ident else None
            if prefab is None:
                continue
            prefab_nodes = list(prefab.iter())
            if any(n.tag.lower() == "oxygengenerator" for n in prefab_nodes):
                oxygen_generators.append(item)
            vent_nodes = [n for n in prefab_nodes if n.tag.lower() == "vent"]
            if vent_nodes:
                vent_items.append(item)
                for vent_node in vent_nodes:
                    auto_value = next(
                        (v for k, v in vent_node.attrib.items() if k.lower() == "linkwithotherventsidortag"),
                        ""
                    )
                    if str(auto_value).strip():
                        auto_vent_ids.add(item.attrib.get("ID", ""))
                        break

        oxygen_coverage = defaultdict(list)
        for generator in oxygen_generators:
            gid = generator.attrib.get("ID", "")
            for target_id in generator.attrib.get("linked", "").split(","):
                target_id = target_id.strip()
                if target_id in item_by_id:
                    oxygen_coverage[target_id].append(gid)

        uncovered_manual_vents = [
            (v.attrib.get("ID", ""), v.attrib.get("identifier", ""))
            for v in vent_items
            if v.attrib.get("ID", "") not in auto_vent_ids
            and not oxygen_coverage.get(v.attrib.get("ID", ""))
        ]
        multiply_covered_vents = [
            (v.attrib.get("ID", ""), oxygen_coverage.get(v.attrib.get("ID", "")))
            for v in vent_items
            if v.attrib.get("ID", "") not in auto_vent_ids
            and len(oxygen_coverage.get(v.attrib.get("ID", ""))) > 1
        ]
        if uncovered_manual_vents:
            warnings.append(f"manual Vent item(s) not covered by an OxygenGenerator link: {uncovered_manual_vents[:12]}")
        if multiply_covered_vents:
            warnings.append(f"manual Vent item(s) covered by multiple OxygenGenerators: {multiply_covered_vents[:12]}")

        # Preserve the same bidirectional saved link shape used by official/manual
        # oxygen networks. Generator-only links can work at runtime but are
        # incomplete in editor/link inspection and easy to break later.
        asymmetric_oxygen_links = []
        vent_id_set = {v.attrib.get("ID", "") for v in vent_items}
        for generator in oxygen_generators:
            gid = generator.attrib.get("ID", "")
            for target_id in generator.attrib.get("linked", "").split(","):
                target_id = target_id.strip()
                if not target_id or target_id not in vent_id_set or target_id in auto_vent_ids:
                    continue
                vent = item_by_id.get(target_id)
                if vent is None:
                    continue
                reverse = {x.strip() for x in vent.attrib.get("linked", "").split(",") if x.strip()}
                if gid not in reverse:
                    asymmetric_oxygen_links.append((gid, target_id))
        if asymmetric_oxygen_links:
            errors.append(f"manual OxygenGenerator/Vent saved link(s) are not bidirectional: {asymmetric_oxygen_links[:12]}")

        # Drive-control closure: there must be one unambiguous default primary
        # navigation terminal, and its velocity outputs must reach the actual
        # propulsion/ballast controls through currently enabled signal relays.
        def _item_tags(item):
            raw = item.attrib.get("Tags", item.attrib.get("tags", ""))
            return {x.strip().lower() for x in raw.split(",") if x.strip()}

        primary_navs = [
            item for item in root_items
            if "primarynavterminal" in _item_tags(item)
            and item.find("Steering") is not None
        ]
        if len(primary_navs) != 1:
            errors.append(
                f"default helm is ambiguous: expected exactly one primarynavterminal Steering item, got {len(primary_navs)}"
            )
        else:
            primary_nav = primary_navs[0]

            signal_endpoints = defaultdict(list)
            for item in root_items:
                cp = item.find("ConnectionPanel")
                if cp is None:
                    continue
                for conn in list(cp):
                    cname = conn.attrib.get("name", "")
                    for lk in conn.findall("link"):
                        wid = lk.attrib.get("w", "")
                        if wid:
                            signal_endpoints[wid].append((item, cname))

            def _follow_output(source_item, source_conn_name, target_component, target_conn_name):
                found = set()
                seen = set()

                def walk_output(item, conn_name):
                    key = (item.attrib.get("ID", ""), conn_name)
                    if key in seen:
                        return
                    seen.add(key)
                    cp = item.find("ConnectionPanel")
                    if cp is None:
                        return
                    conn = next((c for c in list(cp) if c.attrib.get("name") == conn_name), None)
                    if conn is None:
                        return
                    for lk in conn.findall("link"):
                        wid = lk.attrib.get("w", "")
                        for other, other_conn in signal_endpoints.get(wid, []):
                            if other is item and other_conn == conn_name:
                                continue
                            if other_conn == target_conn_name and other.find(target_component) is not None:
                                found.add(other.attrib.get("ID", ""))
                                continue
                            relay = other.find("RelayComponent")
                            if relay is not None and other_conn.startswith("signal_in"):
                                if relay.attrib.get("IsOn", "True").lower() != "true":
                                    continue
                                suffix = other_conn[len("signal_in"):]
                                out_name = "signal_out" + suffix
                                walk_output(other, out_name)
                                continue
                            if other.attrib.get("identifier", "").lower() == "circuitbox" and other_conn.startswith("signal_in"):
                                ocp = other.find("ConnectionPanel")
                                if ocp is not None:
                                    for oc in list(ocp):
                                        oname = oc.attrib.get("name", "")
                                        if oname.startswith("signal_out"):
                                            walk_output(other, oname)

                walk_output(source_item, source_conn_name)
                return found

            reachable_engines = _follow_output(primary_nav, "velocity_x_out", "Engine", "set_force")
            reachable_ballast = _follow_output(primary_nav, "velocity_y_out", "Pump", "set_targetlevel")

            expected_engines = {
                item.attrib.get("ID", "") for item in root_items
                if item.find("Engine") is not None
                and item.find("ConnectionPanel") is not None
                and any(c.attrib.get("name") == "set_force" for c in list(item.find("ConnectionPanel")))
            }
            expected_ballast = {
                item.attrib.get("ID", "") for item in root_items
                if item.find("Pump") is not None
                and "ballast" in _item_tags(item)
                and item.find("ConnectionPanel") is not None
                and any(c.attrib.get("name") == "set_targetlevel" for c in list(item.find("ConnectionPanel")))
            }

            missing_engines = sorted(expected_engines - reachable_engines)
            missing_ballast = sorted(expected_ballast - reachable_ballast)
            if missing_engines:
                errors.append(
                    f"primary helm velocity_x_out cannot reach engine set_force controls: {missing_engines[:12]}"
                )
            if missing_ballast:
                errors.append(
                    f"primary helm velocity_y_out cannot reach ballast set_targetlevel controls: {missing_ballast[:12]}"
                )

        # Only flag an empty power_in when the resolved prefab actually declares
        # positive power consumption. This intentionally ignores zero-consumption
        # signal relays that expose a power pin for optional behavior.
        unpowered_consumers = []
        for item in root_items:
            cp = item.find("ConnectionPanel")
            if cp is None:
                continue
            power_in = next((c for c in list(cp) if c.attrib.get("name", "").lower() == "power_in"), None)
            if power_in is None or power_in.findall("link"):
                continue
            ident = item.attrib.get("identifier", "")
            prefab = prefab_db.resolve(ident) if ident else None
            if prefab is None:
                continue
            consumes_power = False
            for node in prefab.iter():
                for key, value in node.attrib.items():
                    if key.lower() not in ("powerconsumption", "currpowerconsumption"):
                        continue
                    try:
                        if float(value) > 0:
                            consumes_power = True
                            break
                    except Exception:
                        continue
                if consumes_power:
                    break
            if consumes_power:
                unpowered_consumers.append((item.attrib.get("ID", ""), ident))
        if unpowered_consumers:
            warnings.append(f"powered item(s) with empty power_in: {unpowered_consumers[:12]}")

    return {
        "pass": not errors,
        "errors": errors,
        "warnings": warnings,
        "counts": {
            "items": sum(1 for _ in root.iter("Item")),
            "structures": sum(1 for _ in root.iter("Structure")),
            "hulls": sum(1 for _ in root.iter("Hull")),
            "gaps": sum(1 for _ in root.iter("Gap")),
            "waypoints": sum(1 for _ in root.iter("WayPoint")),
        },
    }


class Editor(tk.Tk):
    MARGIN = 120

    def __init__(self, initial: pathlib.Path | None = DEFAULT_SUB):
        super().__init__()
        self.title("QYZ Sub Editor")
        self.geometry("1720x980")
        self.minsize(1100, 700)

        self.extra_mod_dirs: list[pathlib.Path] = []
        self.missing_required_packages: list[str] = []
        self.db = qyz_render.PrefabDB()
        self.renderer = qyz_render.SubRenderer(self.db)

        self.path: pathlib.Path | None = None
        self.root: ET.Element | None = None
        self.dirty = False
        self.undo_stack: list[bytes] = []
        self.redo_stack: list[bytes] = []
        self.selected: ET.Element | None = None
        self.multi_selected: list[ET.Element] = []
        self.drag_start_world: tuple[float, float] | None = None
        self.drag_original: dict[str, str] | None = None
        self.wire_source: tuple[str, str] | None = None
        self.waypoint_source_id: str | None = None
        self._refreshing_entity_tree = False
        self._render_after_id = None

        self.base_image: Image.Image | None = None
        self.tkimg = None
        self.zoom = 1.0
        self.render_meta: dict | None = None
        self.pan_mode = False

        self.path_var = tk.StringVar(value="")
        self.info_var = tk.StringVar(value="Ready")
        self.filter_var = tk.StringVar(value="All")
        self.attr_name_var = tk.StringVar()
        self.attr_value_var = tk.StringVar()
        self.prefab_filter_var = tk.StringVar()
        self.entity_filter_var = tk.StringVar()
        self.wire_type_var = tk.StringVar(value="redwire")
        self.grid_var = tk.StringVar(value="8")
        self.overlay_vars = {
            "hulls": tk.BooleanVar(value=False),
            "gaps": tk.BooleanVar(value=False),
            "waypoints": tk.BooleanVar(value=False),
            "wires": tk.BooleanVar(value=False),
        }

        self._build_ui()
        self._bind_shortcuts()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        if initial and pathlib.Path(initial).exists():
            self.load_path(pathlib.Path(initial))

    def _update_title(self):
        name = self.path.name if self.path is not None else "Untitled"
        mark = " *" if self.dirty else ""
        self.title(f"QYZ Sub Editor — {name}{mark}")

    def _mark_dirty(self):
        self.dirty = True
        self._update_title()

    def on_close(self):
        if self.dirty:
            choice = messagebox.askyesnocancel("QYZ Sub Editor", "Save changes before closing?")
            if choice is None:
                return
            if choice and not self.save():
                return
        self.destroy()

    def _build_ui(self):
        top = ttk.Frame(self)
        top.pack(side="top", fill="x", padx=6, pady=6)
        for text, cmd in [
            ("Open", self.open_file),
            ("Save", self.save),
            ("Save As", self.save_as),
            ("Deploy", self.deploy_to_game),
            ("Sub Meta", self.select_submarine),
            ("Undo", self.undo),
            ("Redo", self.redo),
            ("Delete", self.delete_selected),
            ("Duplicate", self.duplicate_selected),
            ("Validate", self.show_validation),
        ]:
            ttk.Button(top, text=text, command=cmd).pack(side="left", padx=2)

        ttk.Separator(top, orient="vertical").pack(side="left", fill="y", padx=6)
        for text, cmd in [
            ("+Hull", lambda: self.create_basic_entity("Hull")),
            ("+Gap", lambda: self.create_basic_entity("Gap")),
            ("+Waypoint", lambda: self.create_basic_entity("WayPoint")),
            ("↺90", lambda: self.rotate_selected(-90)),
            ("↻90", lambda: self.rotate_selected(90)),
            ("Size-", lambda: self.resize_selected(0.9)),
            ("Size+", lambda: self.resize_selected(1.1)),
        ]:
            ttk.Button(top, text=text, command=cmd).pack(side="left", padx=1)

        ttk.Separator(top, orient="vertical").pack(side="left", fill="y", padx=6)
        ttk.Label(top, text="Grid:").pack(side="left")
        ttk.Combobox(top, textvariable=self.grid_var, values=["1", "4", "8", "16", "32", "64"], state="readonly", width=4).pack(side="left", padx=(2,6))
        ttk.Label(top, text="Select:").pack(side="left")
        ttk.Combobox(
            top,
            textvariable=self.filter_var,
            values=["All", "Item", "Structure", "Hull", "Gap", "WayPoint", "LinkedSubmarine"],
            state="readonly",
            width=11,
        ).pack(side="left", padx=(2, 6))
        for key, label in (("hulls","Hull"),("gaps","Gap"),("waypoints","AI"),("wires","Wire")):
            ttk.Checkbutton(top, text=label, variable=self.overlay_vars[key], command=lambda: self.render_current(preserve_view=True)).pack(side="left", padx=1)
        ttk.Button(top, text="Fit", command=self.fit_image).pack(side="left", padx=2)
        ttk.Button(top, text="100%", command=lambda: self.set_zoom(1.0)).pack(side="left", padx=2)
        ttk.Label(top, textvariable=self.path_var).pack(side="left", fill="x", expand=True, padx=8)

        main = ttk.Panedwindow(self, orient="horizontal")
        main.pack(fill="both", expand=True)

        left = ttk.Frame(main)
        right = ttk.Notebook(main)
        main.add(left, weight=4)
        main.add(right, weight=1)

        self.canvas = tk.Canvas(left, bg="#081c30", highlightthickness=0)
        xs = ttk.Scrollbar(left, orient="horizontal", command=self.canvas.xview)
        ys = ttk.Scrollbar(left, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=xs.set, yscrollcommand=ys.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        ys.grid(row=0, column=1, sticky="ns")
        xs.grid(row=1, column=0, sticky="ew")
        left.rowconfigure(0, weight=1)
        left.columnconfigure(0, weight=1)

        prop_tab = ttk.Frame(right)
        entities_tab = ttk.Frame(right)
        prefab_tab = ttk.Frame(right)
        conn_tab = ttk.Frame(right)
        xml_tab = ttk.Frame(right)
        gate_tab = ttk.Frame(right)
        right.add(prop_tab, text="Properties")
        right.add(entities_tab, text="Entities")
        right.add(prefab_tab, text="Prefabs")
        right.add(conn_tab, text="Connections")
        right.add(xml_tab, text="Element XML")
        right.add(gate_tab, text="Gate")

        self.selection_label = ttk.Label(prop_tab, text="No selection", wraplength=330, justify="left")
        self.selection_label.pack(fill="x", padx=8, pady=8)

        self.attr_tree = ttk.Treeview(prop_tab, columns=("value",), show="tree headings", height=24)
        self.attr_tree.heading("#0", text="Attribute")
        self.attr_tree.heading("value", text="Value")
        self.attr_tree.column("#0", width=120, stretch=False)
        self.attr_tree.column("value", width=210, stretch=True)
        self.attr_tree.pack(fill="both", expand=True, padx=8)
        self.attr_tree.bind("<<TreeviewSelect>>", self.on_attr_select)

        edit = ttk.Frame(prop_tab)
        edit.pack(fill="x", padx=8, pady=8)
        ttk.Entry(edit, textvariable=self.attr_name_var, width=14).grid(row=0, column=0, sticky="ew")
        ttk.Entry(edit, textvariable=self.attr_value_var).grid(row=0, column=1, sticky="ew", padx=4)
        ttk.Button(edit, text="Apply", command=self.apply_attribute).grid(row=0, column=2)
        edit.columnconfigure(1, weight=1)

        ent_top = ttk.Frame(entities_tab)
        ent_top.pack(fill="x", padx=8, pady=8)
        ttk.Entry(ent_top, textvariable=self.entity_filter_var).pack(fill="x", expand=True)
        self.entity_filter_var.trace_add("write", lambda *_: self.refresh_entity_list())
        self.entity_tree = ttk.Treeview(entities_tab, columns=("id","identifier"), show="tree headings")
        self.entity_tree.heading("#0", text="Type")
        self.entity_tree.heading("id", text="ID")
        self.entity_tree.heading("identifier", text="Identifier / Name")
        self.entity_tree.column("#0", width=85, stretch=False)
        self.entity_tree.column("id", width=55, stretch=False)
        self.entity_tree.column("identifier", width=210, stretch=True)
        self.entity_tree.pack(fill="both", expand=True, padx=8, pady=(0,4))
        self.entity_tree.bind("<<TreeviewSelect>>", self.on_entity_tree_select)
        self.entity_tree.bind("<Double-Button-1>", lambda e: self.center_on_selected())
        align1 = ttk.Frame(entities_tab); align1.pack(fill="x", padx=8, pady=2)
        for label, mode in (("Left","left"),("Center X","center_x"),("Right","right"),("Top","top"),("Center Y","center_y"),("Bottom","bottom")):
            ttk.Button(align1, text=label, command=lambda m=mode: self.align_selected(m)).pack(side="left", padx=1)
        align2 = ttk.Frame(entities_tab); align2.pack(fill="x", padx=8, pady=(2,8))
        ttk.Button(align2, text="Distribute X", command=lambda: self.distribute_selected("x")).pack(side="left", padx=1)
        ttk.Button(align2, text="Distribute Y", command=lambda: self.distribute_selected("y")).pack(side="left", padx=1)
        ttk.Button(align2, text="Select filtered", command=self.select_filtered_entities).pack(side="left", padx=1)

        pf_top = ttk.Frame(prefab_tab)
        pf_top.pack(fill="x", padx=8, pady=8)
        ttk.Entry(pf_top, textvariable=self.prefab_filter_var).pack(side="left", fill="x", expand=True)
        ttk.Button(pf_top, text="Search", command=self.refresh_prefabs).pack(side="left", padx=(4, 0))
        self.prefab_filter_var.trace_add("write", lambda *_: self.refresh_prefabs())
        self.prefab_list = tk.Listbox(prefab_tab, exportselection=False)
        self.prefab_list.pack(fill="both", expand=True, padx=8)
        self.prefab_info = ttk.Label(prefab_tab, text="", wraplength=330, justify="left")
        self.prefab_info.pack(fill="x", padx=8, pady=6)
        self.prefab_list.bind("<<ListboxSelect>>", self.on_prefab_select)
        ttk.Button(prefab_tab, text="Place at view center", command=self.place_prefab).pack(fill="x", padx=8, pady=(0, 8))

        self.connection_label = ttk.Label(conn_tab, text="Select an Item with a ConnectionPanel", wraplength=330, justify="left")
        self.connection_label.pack(fill="x", padx=8, pady=8)
        self.connection_tree = ttk.Treeview(conn_tab, columns=("links",), show="tree headings", height=22)
        self.connection_tree.heading("#0", text="Connection")
        self.connection_tree.heading("links", text="Wire IDs")
        self.connection_tree.column("#0", width=150, stretch=True)
        self.connection_tree.column("links", width=140, stretch=True)
        self.connection_tree.pack(fill="both", expand=True, padx=8)
        wire_bar = ttk.Frame(conn_tab)
        wire_bar.pack(fill="x", padx=8, pady=8)
        self.wire_type_combo = ttk.Combobox(wire_bar, textvariable=self.wire_type_var, values=["redwire", "bluewire"], state="readonly", width=12)
        self.wire_type_combo.pack(side="left")
        ttk.Button(wire_bar, text="Set source", command=self.set_wire_source).pack(side="left", padx=3)
        ttk.Button(wire_bar, text="Connect", command=self.connect_wire).pack(side="left", padx=3)
        ttk.Button(wire_bar, text="Route wire", command=self.route_selected_wire).pack(side="left", padx=3)
        ttk.Button(wire_bar, text="Disconnect conn", command=self.disconnect_connection).pack(side="left", padx=3)
        wp_bar = ttk.Frame(conn_tab)
        wp_bar.pack(fill="x", padx=8, pady=(0,8))
        ttk.Button(wp_bar, text="Set WP source", command=self.set_waypoint_source).pack(side="left", padx=3)
        ttk.Button(wp_bar, text="Link WP", command=self.link_waypoints).pack(side="left", padx=3)
        ttk.Button(wp_bar, text="Unlink WP", command=self.unlink_waypoints).pack(side="left", padx=3)

        self.xml_text = tk.Text(xml_tab, wrap="none", undo=False)
        self.xml_text.pack(fill="both", expand=True, padx=8, pady=8)
        ttk.Button(xml_tab, text="Apply element XML", command=self.apply_element_xml).pack(fill="x", padx=8, pady=(0,8))

        self.gate_text = tk.Text(gate_tab, wrap="word", height=30)
        self.gate_text.pack(fill="both", expand=True, padx=8, pady=8)
        self.gate_text.configure(state="disabled")
        ttk.Button(gate_tab, text="Run Gate", command=self.show_validation).pack(fill="x", padx=8, pady=(0, 8))

        ttk.Label(self, textvariable=self.info_var, anchor="w").pack(side="bottom", fill="x", padx=6, pady=4)

        self.canvas.bind("<ButtonPress-1>", self.on_canvas_press)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_canvas_release)
        self.canvas.bind("<ButtonPress-2>", self.on_pan_start)
        self.canvas.bind("<B2-Motion>", self.on_pan_move)
        self.canvas.bind("<MouseWheel>", self.on_wheel)
        self.canvas.bind("<Double-Button-1>", lambda e: self.fit_image())

        self.refresh_prefabs()
        self.refresh_entity_list()

    def _bind_shortcuts(self):
        self.bind("<Control-o>", lambda e: self.open_file())
        self.bind("<Control-s>", lambda e: self.save())
        self.bind("<Control-Shift-S>", lambda e: self.save_as())
        self.bind("<Control-z>", lambda e: self.undo())
        self.bind("<Control-y>", lambda e: self.redo())
        self.bind("<Delete>", lambda e: self.delete_selected())
        self.bind("<Control-d>", lambda e: self.duplicate_selected())
        self.bind("<F5>", lambda e: self.render_current(preserve_view=True))
        self.bind("<Left>", lambda e: self.nudge_selected(-32 if (e.state & 0x1) else -8, 0))
        self.bind("<Right>", lambda e: self.nudge_selected(32 if (e.state & 0x1) else 8, 0))
        self.bind("<Up>", lambda e: self.nudge_selected(0, 32 if (e.state & 0x1) else 8))
        self.bind("<Down>", lambda e: self.nudge_selected(0, -32 if (e.state & 0x1) else -8))

    def open_file(self):
        p = filedialog.askopenfilename(
            title="Open Barotrauma submarine",
            filetypes=[("Barotrauma submarine", "*.sub"), ("All files", "*.*")],
        )
        if p:
            self.load_path(pathlib.Path(p))

    def load_path(self, path: pathlib.Path):
        try:
            root = _load_root(path)
        except Exception as e:
            messagebox.showerror("Open failed", str(e))
            return
        self.path = path
        self.root = root
        extra_mod_dirs, missing_packages = discover_required_mod_dirs(root)
        if [str(p) for p in extra_mod_dirs] != [str(p) for p in self.extra_mod_dirs]:
            self.extra_mod_dirs = extra_mod_dirs
            self.db = qyz_render.PrefabDB(extra_mod_dirs)
            self.renderer = qyz_render.SubRenderer(self.db)
            self.refresh_prefabs()
        self.missing_required_packages = missing_packages
        self.refresh_wire_types()
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.selected = None
        self.multi_selected = []
        self.wire_source = None
        self.waypoint_source_id = None
        self.dirty = False
        self._update_title()
        self.path_var.set(str(path))
        self.refresh_properties()
        self.refresh_connections()
        self.refresh_xml_editor()
        self.refresh_entity_list()
        self.render_current()
        self.show_validation(silent=True)

    def snapshot(self):
        if self.root is None:
            return
        self.undo_stack.append(_serialize_root(self.root))
        if len(self.undo_stack) > 80:
            del self.undo_stack[0]
        self.redo_stack.clear()

    def restore_bytes(self, blob: bytes):
        self.root = ET.fromstring(blob)
        self.selected = None
        self.multi_selected = []
        self._mark_dirty()
        self.refresh_properties()
        self.refresh_connections()
        self.refresh_xml_editor()
        self.refresh_entity_list()
        self.schedule_render(80)

    def undo(self):
        if self.root is None or not self.undo_stack:
            return
        self.redo_stack.append(_serialize_root(self.root))
        self.restore_bytes(self.undo_stack.pop())

    def redo(self):
        if self.root is None or not self.redo_stack:
            return
        self.undo_stack.append(_serialize_root(self.root))
        self.restore_bytes(self.redo_stack.pop())

    def save(self):
        if self.root is None or self.path is None:
            return self.save_as()
        fixed = _normalize_for_save(self.root)
        report = validate_root(self.root, self.db)
        if self.missing_required_packages:
            report["errors"].append("required content package(s) not found locally: " + ", ".join(self.missing_required_packages))
            report["pass"] = False
        if not report["pass"]:
            self.show_validation()
            messagebox.showerror("Save blocked", "Validation gate failed. Fix errors shown in Gate tab.")
            return False
        try:
            # The stock editor emits a fresh equality check value on every save.
            self.root.set("checkval", str(random.randrange(0, 2_147_483_647)))
            backup = self.path.with_suffix(self.path.suffix + ".qyzbak")
            if self.path.exists():
                backup.write_bytes(self.path.read_bytes())
            _write_sub(self.path, self.root)
            self.dirty = False
            self._update_title()
            self.path_var.set(str(self.path))
            self.info_var.set(f"Saved {self.path.name}; normalized {fixed} required name attribute(s)")
            return True
        except Exception as e:
            messagebox.showerror("Save failed", str(e))
            return False

    def save_as(self):
        if self.root is None:
            return False
        p = filedialog.asksaveasfilename(
            title="Save Barotrauma submarine",
            defaultextension=".sub",
            filetypes=[("Barotrauma submarine", "*.sub")],
        )
        if not p:
            return False
        self.path = pathlib.Path(p)
        return self.save()

    def deploy_to_game(self):
        if self.root is None:
            return False
        if not self.save():
            return False
        assert self.path is not None
        dest = qyz_render.GAME / "Submarines" / self.path.name
        try:
            if self.path.resolve() != dest.resolve():
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(self.path, dest)
            self.info_var.set(f"Deployed to {dest}")
            return True
        except Exception as e:
            messagebox.showerror("Deploy failed", str(e))
            return False

    def select_submarine(self):
        if self.root is None:
            return
        self.selected = self.root
        self.refresh_properties()
        self.refresh_connections()
        self.draw_selection()

    def schedule_render(self, delay_ms=180):
        if self._render_after_id is not None:
            try:
                self.after_cancel(self._render_after_id)
            except Exception:
                pass
        self._render_after_id = self.after(delay_ms, lambda: self.render_current(preserve_view=True))

    def render_current(self, preserve_view=False):
        self._render_after_id = None
        if self.root is None:
            return
        oldx = self.canvas.xview()[0] if preserve_view else 0
        oldy = self.canvas.yview()[0] if preserve_view else 0
        try:
            out_sub = pathlib.Path(tempfile.gettempdir()) / "qyz_editor_work.sub"
            out_img = pathlib.Path(tempfile.gettempdir()) / "qyz_editor_render.jpg"
            _write_sub(out_sub, self.root)
            overlays = [k for k, v in self.overlay_vars.items() if v.get()]
            meta = self.renderer.render(str(out_sub), str(out_img), max_width=3000, overlays=overlays)
            self.render_meta = meta
            self.base_image = Image.open(out_img).convert("RGB")
            if not preserve_view:
                self.zoom = 1.0
            self.redraw()
            if preserve_view:
                self.canvas.xview_moveto(oldx)
                self.canvas.yview_moveto(oldy)
            else:
                self.after(20, self.fit_image)
            self.info_var.set(
                f"{len(list(_iter_top_entities(self.root)))} root entities | "
                f"{meta['drawables']} sprites | unresolved render refs {sum(meta.get('missing',{}).values())}"
            )
        except Exception as e:
            self.info_var.set("Render failed")
            messagebox.showerror("Render failed", str(e))

    def redraw(self):
        if self.base_image is None:
            return
        w = max(1, int(self.base_image.width * self.zoom))
        h = max(1, int(self.base_image.height * self.zoom))
        im = self.base_image if self.zoom == 1.0 else self.base_image.resize((w, h), Image.Resampling.LANCZOS)
        self.tkimg = ImageTk.PhotoImage(im)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.tkimg, anchor="nw", tags=("background",))
        self.canvas.configure(scrollregion=(0, 0, w, h))
        self.draw_selection()

    def fit_image(self):
        if self.base_image is None:
            return
        self.update_idletasks()
        cw = max(1, self.canvas.winfo_width() - 20)
        ch = max(1, self.canvas.winfo_height() - 20)
        self.zoom = min(cw / self.base_image.width, ch / self.base_image.height)
        self.redraw()
        self.canvas.xview_moveto(0)
        self.canvas.yview_moveto(0)

    def set_zoom(self, z):
        self.zoom = max(0.08, min(6.0, z))
        self.redraw()

    def on_wheel(self, e):
        if self.base_image is None:
            return
        old = self.zoom
        self.zoom = max(0.08, min(6.0, self.zoom * (1.15 if e.delta > 0 else 1 / 1.15)))
        if abs(old - self.zoom) > 1e-8:
            self.redraw()

    def on_pan_start(self, e):
        self.canvas.scan_mark(e.x, e.y)

    def on_pan_move(self, e):
        self.canvas.scan_dragto(e.x, e.y, gain=1)

    def world_to_canvas(self, x: float, y: float) -> tuple[float, float]:
        if not self.render_meta:
            return 0.0, 0.0
        minx, miny, maxx, maxy = self.render_meta["world_bounds"]
        scale = self.render_meta["scale"]
        px = self.MARGIN + (x - minx) * scale
        py = self.MARGIN + (maxy - y) * scale
        return px * self.zoom, py * self.zoom

    def canvas_to_world(self, cx: float, cy: float) -> tuple[float, float]:
        if not self.render_meta:
            return 0.0, 0.0
        px = self.canvas.canvasx(cx) / self.zoom
        py = self.canvas.canvasy(cy) / self.zoom
        minx, miny, maxx, maxy = self.render_meta["world_bounds"]
        scale = self.render_meta["scale"]
        x = minx + (px - self.MARGIN) / scale
        y = maxy - (py - self.MARGIN) / scale
        return x, y

    def entity_bounds(self, e: ET.Element) -> tuple[float, float, float, float] | None:
        try:
            if e.tag in ("Item", "Structure", "Hull", "Gap"):
                x, y, w, h = _parse_rect(e.attrib.get("rect", "0,0,0,0"))
                return x, y - h, x + w, y
            if e.tag == "WayPoint":
                x = float(e.attrib.get("x", 0))
                y = float(e.attrib.get("y", 0))
                return x - 18, y - 18, x + 18, y + 18
            if e.tag == "LinkedSubmarine":
                ox, oy = qyz_render.parse_vec2(e.attrib.get("pos", "0,0"), (0.0, 0.0))
                child_bounds = []
                for c in list(e):
                    if c.tag in ("Item", "Structure", "Hull", "Gap"):
                        x, y, w, h = _parse_rect(c.attrib.get("rect", "0,0,0,0"))
                        child_bounds.append((x+ox, y-h+oy, x+w+ox, y+oy))
                    elif c.tag == "WayPoint":
                        x = float(c.attrib.get("x", 0)) + ox
                        y = float(c.attrib.get("y", 0)) + oy
                        child_bounds.append((x-18, y-18, x+18, y+18))
                if child_bounds:
                    return (
                        min(b[0] for b in child_bounds),
                        min(b[1] for b in child_bounds),
                        max(b[2] for b in child_bounds),
                        max(b[3] for b in child_bounds),
                    )
                return ox-32, oy-32, ox+32, oy+32
        except Exception:
            return None
        return None

    def hit_test(self, wx: float, wy: float) -> ET.Element | None:
        if self.root is None:
            return None
        filt = self.filter_var.get()
        hits = []
        for idx, e in enumerate(_iter_top_entities(self.root)):
            if filt != "All" and e.tag != filt:
                continue
            b = self.entity_bounds(e)
            if not b:
                continue
            x1, y1, x2, y2 = b
            pad = 16 if e.tag == "WayPoint" else 4
            if x1 - pad <= wx <= x2 + pad and y1 - pad <= wy <= y2 + pad:
                area = max(1.0, abs((x2 - x1) * (y2 - y1)))
                priority = {"WayPoint": 0, "Item": 1, "Gap": 2, "Hull": 3, "Structure": 4}.get(e.tag, 5)
                hits.append((priority, area, -idx, e))
        return min(hits, default=(0, 0, 0, None))[3]

    def on_canvas_press(self, e):
        if self.root is None:
            return
        wx, wy = self.canvas_to_world(e.x, e.y)
        hit = self.hit_test(wx, wy)
        if e.state & 0x1 and hit is not None:
            if hit in self.multi_selected:
                self.multi_selected.remove(hit)
            else:
                self.multi_selected.append(hit)
            self.selected = self.multi_selected[0] if self.multi_selected else None
        else:
            self.selected = hit
            self.multi_selected = [hit] if hit is not None else []
        self.refresh_properties()
        self.refresh_connections()
        self.refresh_xml_editor()
        self.draw_selection()
        if hit is not None and len(self.multi_selected) <= 1:
            self.drag_start_world = (wx, wy)
            self.drag_original = dict(hit.attrib)

    def _snap(self, value: float) -> float:
        try:
            grid = max(1.0, float(self.grid_var.get()))
        except Exception:
            grid = 1.0
        return round(value / grid) * grid

    def on_canvas_drag(self, e):
        if self.selected is None or self.drag_start_world is None or self.drag_original is None:
            return
        wx, wy = self.canvas_to_world(e.x, e.y)
        dx = wx - self.drag_start_world[0]
        dy = wy - self.drag_start_world[1]
        tag = self.selected.tag
        if tag in ("Item", "Structure", "Hull", "Gap") and "rect" in self.drag_original:
            x, y, w, h = _parse_rect(self.drag_original["rect"])
            nx = self._snap(x + dx)
            ny = self._snap(y + dy)
            self.selected.set("rect", ",".join((_fmt_num(nx), _fmt_num(ny), _fmt_num(w), _fmt_num(h))))
        elif tag == "WayPoint":
            ox = float(self.drag_original.get("x", 0))
            oy = float(self.drag_original.get("y", 0))
            self.selected.set("x", _fmt_num(self._snap(ox + dx)))
            self.selected.set("y", _fmt_num(self._snap(oy + dy)))
        else:
            return
        self.draw_selection()

    def on_canvas_release(self, e):
        if self.selected is None or self.drag_original is None:
            self.drag_start_world = None
            self.drag_original = None
            return
        changed = dict(self.selected.attrib) != self.drag_original
        if changed:
            # Reconstruct the pre-drag state for undo without losing the current state.
            current = dict(self.selected.attrib)
            self.selected.attrib.clear()
            self.selected.attrib.update(self.drag_original)
            self.snapshot()
            self.selected.attrib.clear()
            self.selected.attrib.update(current)
            self._mark_dirty()
            self.refresh_properties()
            self.refresh_connections()
            self.schedule_render(120)
        self.drag_start_world = None
        self.drag_original = None

    def draw_selection(self):
        self.canvas.delete("selection")
        entities = self._active_selection()
        if not entities and self.selected is not None and self.selected is not self.root:
            entities = [self.selected]
        for i,e in enumerate(entities):
            b = self.entity_bounds(e)
            if not b:
                continue
            x1, y1, x2, y2 = b
            c1 = self.world_to_canvas(x1, y2)
            c2 = self.world_to_canvas(x2, y1)
            self.canvas.create_rectangle(
                c1[0], c1[1], c2[0], c2[1],
                outline="#ffe66d" if e is self.selected else "#73d5ff",
                width=3 if e is self.selected else 2,
                dash=(6, 3), tags=("selection",)
            )

    def refresh_entity_list(self):
        if not hasattr(self, "entity_tree"):
            return
        self._refreshing_entity_tree = True
        try:
            self.entity_tree.delete(*self.entity_tree.get_children())
            self.entity_rows = {}
            if self.root is None:
                return
            q = self.entity_filter_var.get().strip().lower() if hasattr(self, "entity_filter_var") else ""
            for idx, e in enumerate(_iter_top_entities(self.root)):
                ident = e.attrib.get("identifier") or e.attrib.get("name") or e.attrib.get("RoomName") or ""
                sid = e.attrib.get("ID", "")
                hay = f"{e.tag} {sid} {ident} {e.attrib.get('rect','')} {e.attrib.get('x','')} {e.attrib.get('y','')}".lower()
                if q and q not in hay:
                    continue
                iid = f"e{idx}"
                self.entity_rows[iid] = e
                self.entity_tree.insert("", "end", iid=iid, text=e.tag, values=(sid, ident))
        finally:
            self._refreshing_entity_tree = False

    def on_entity_tree_select(self, _event=None):
        if self._refreshing_entity_tree or not hasattr(self, "entity_rows"):
            return
        sel = self.entity_tree.selection()
        if not sel:
            self.multi_selected = []
            return
        entities = [self.entity_rows[iid] for iid in sel if iid in self.entity_rows]
        if not entities:
            return
        self.multi_selected = entities
        self.selected = entities[0]
        self.refresh_properties()
        self.refresh_connections()
        self.draw_selection()

    def select_filtered_entities(self):
        rows = self.entity_tree.get_children()
        if not rows:
            return
        self.entity_tree.selection_set(rows)
        self.on_entity_tree_select()

    def _active_selection(self) -> list[ET.Element]:
        if len(self.multi_selected) > 1:
            return [e for e in self.multi_selected if self.root is not None and e in list(self.root)]
        return [self.selected] if self.selected is not None and self.selected is not self.root else []

    def _selection_bounds(self, entities) -> tuple[float,float,float,float] | None:
        bounds = [self.entity_bounds(e) for e in entities]
        bounds = [b for b in bounds if b is not None]
        if not bounds:
            return None
        return (
            min(b[0] for b in bounds),
            min(b[1] for b in bounds),
            max(b[2] for b in bounds),
            max(b[3] for b in bounds),
        )

    def align_selected(self, mode: str):
        entities = self._active_selection()
        if len(entities) < 2:
            return
        rows = [(e, self.entity_bounds(e)) for e in entities]
        rows = [(e,b) for e,b in rows if b is not None]
        if len(rows) < 2:
            return
        overall = self._selection_bounds([e for e,_ in rows])
        if overall is None:
            return
        left,bottom,right,top = overall
        target_cx = (left+right)/2
        target_cy = (bottom+top)/2
        self.snapshot()
        for e,b in rows:
            x1,y1,x2,y2 = b
            if mode == "left":
                dx,dy = left-x1,0
            elif mode == "right":
                dx,dy = right-x2,0
            elif mode == "center_x":
                dx,dy = target_cx-(x1+x2)/2,0
            elif mode == "top":
                dx,dy = 0,top-y2
            elif mode == "bottom":
                dx,dy = 0,bottom-y1
            elif mode == "center_y":
                dx,dy = 0,target_cy-(y1+y2)/2
            else:
                continue
            self._offset_entity(e, dx, dy)
        self._mark_dirty()
        self.refresh_properties()
        self.draw_selection()
        self.schedule_render(120)

    def distribute_selected(self, axis: str):
        entities = self._active_selection()
        if len(entities) < 3:
            return
        rows = []
        for e in entities:
            b = self.entity_bounds(e)
            if b is None:
                continue
            center = (b[0]+b[2])/2 if axis == "x" else (b[1]+b[3])/2
            rows.append((center,e,b))
        if len(rows) < 3:
            return
        rows.sort(key=lambda z:z[0])
        lo,hi = rows[0][0],rows[-1][0]
        step = (hi-lo)/(len(rows)-1)
        self.snapshot()
        for i,(center,e,b) in enumerate(rows[1:-1], start=1):
            target = lo + step*i
            if axis == "x":
                self._offset_entity(e, target-center, 0)
            else:
                self._offset_entity(e, 0, target-center)
        self._mark_dirty()
        self.refresh_properties()
        self.draw_selection()
        self.schedule_render(120)

    def center_on_selected(self):
        if self.selected is None or self.base_image is None:
            return
        b = self.entity_bounds(self.selected)
        if not b:
            return
        x1, y1, x2, y2 = b
        cx, cy = self.world_to_canvas((x1+x2)/2, (y1+y2)/2)
        total_w = max(1.0, self.base_image.width * self.zoom)
        total_h = max(1.0, self.base_image.height * self.zoom)
        vw = max(1.0, self.canvas.winfo_width())
        vh = max(1.0, self.canvas.winfo_height())
        self.canvas.xview_moveto(max(0.0, min(1.0, (cx-vw/2)/total_w)))
        self.canvas.yview_moveto(max(0.0, min(1.0, (cy-vh/2)/total_h)))

    def refresh_properties(self):
        self.attr_tree.delete(*self.attr_tree.get_children())
        if self.selected is None:
            self.selection_label.configure(text="No selection")
            self.refresh_xml_editor()
            return
        if self.root is self.selected:
            self.selection_label.configure(text="Submarine metadata")
        else:
            ident = self.selected.attrib.get("identifier", "")
            sid = self.selected.attrib.get("ID", "")
            self.selection_label.configure(text=f"{self.selected.tag}  ID={sid}\n{ident}")
        for k in sorted(self.selected.attrib):
            self.attr_tree.insert("", "end", iid=k, text=k, values=(self.selected.attrib[k],))
        self.refresh_xml_editor()

    def on_attr_select(self, _event=None):
        sel = self.attr_tree.selection()
        if not sel or self.selected is None:
            return
        key = sel[0]
        self.attr_name_var.set(key)
        self.attr_value_var.set(self.selected.attrib.get(key, ""))

    def refresh_xml_editor(self):
        if not hasattr(self, "xml_text"):
            return
        self.xml_text.delete("1.0", tk.END)
        if self.selected is None:
            return
        if self.root is self.selected:
            # Metadata-only XML view: applying it updates attributes but preserves
            # all child entities, avoiding an accidental multi-megabyte wipe.
            meta = ET.Element(self.root.tag, dict(self.root.attrib))
            text = ET.tostring(meta, encoding="unicode")
        else:
            text = ET.tostring(self.selected, encoding="unicode")
        self.xml_text.insert("1.0", text)

    def apply_element_xml(self):
        if self.root is None or self.selected is None:
            return
        raw = self.xml_text.get("1.0", tk.END).strip()
        if not raw:
            return
        try:
            new_elem = ET.fromstring(raw)
        except Exception as e:
            messagebox.showerror("Element XML", f"XML parse failed: {e}")
            return

        if self.root is self.selected:
            if new_elem.tag != "Submarine":
                messagebox.showerror("Element XML", "Submarine metadata XML must keep the <Submarine> tag.")
                return
            self.snapshot()
            self.root.attrib.clear()
            self.root.attrib.update(new_elem.attrib)
            self.selected = self.root
        else:
            if new_elem.tag != self.selected.tag:
                messagebox.showerror("Element XML", f"Tag must remain <{self.selected.tag}>.")
                return
            try:
                idx = list(self.root).index(self.selected)
            except ValueError:
                messagebox.showerror("Element XML", "Only root-level entities are editable in XML mode.")
                return
            self.snapshot()
            self.root.remove(self.selected)
            self.root.insert(idx, new_elem)
            self.selected = new_elem

        self._mark_dirty()
        self.refresh_properties()
        self.refresh_connections()
        self.refresh_entity_list()
        self.schedule_render(120)

    def apply_attribute(self):
        if self.selected is None:
            return
        key = self.attr_name_var.get().strip()
        if not key:
            return
        self.snapshot()
        self.selected.set(key, self.attr_value_var.get())
        if self.selected.tag == "Structure" and key == "identifier" and not self.selected.attrib.get("name"):
            self.selected.set("name", self.attr_value_var.get())
        self._mark_dirty()
        self.refresh_properties()
        self.refresh_connections()
        self.refresh_entity_list()
        self.schedule_render(120)

    def _safe_remove_entities(self, entities):
        if self.root is None:
            return
        root_children = list(self.root)
        targets = [e for e in entities if e in root_children]
        if not targets:
            return

        delete_ids = {e.attrib.get("ID", "") for e in targets if e.attrib.get("ID", "").isdigit()}

        # Removing a wired device also removes wires attached to its ConnectionPanel,
        # avoiding one-ended ghost wires and stale connection references.
        attached_wire_ids = set()
        for e in targets:
            if e.tag != "Item":
                continue
            cp = e.find("ConnectionPanel")
            if cp is None:
                continue
            for conn in list(cp):
                for lk in conn.findall("link"):
                    wid = lk.attrib.get("w", "")
                    if wid.isdigit():
                        attached_wire_ids.add(wid)
        for e in root_children:
            if e.tag == "Item" and e.attrib.get("ID") in attached_wire_ids:
                if e not in targets:
                    targets.append(e)
                delete_ids.add(e.attrib.get("ID", ""))

        for e in root_children:
            if e in targets:
                continue
            for key in ("linked", "contained", "gap", "ladders", "linkedto"):
                raw = e.attrib.get(key)
                if raw is None:
                    continue
                parts = [p.strip() for p in raw.split(",") if p.strip() and p.strip() not in delete_ids]
                if parts:
                    e.set(key, ",".join(parts))
                else:
                    e.attrib.pop(key, None)

            if e.tag == "WayPoint":
                self._rewrite_waypoint_links(e, [x for x in self._waypoint_links(e) if x not in delete_ids])
            else:
                for key in list(e.attrib):
                    if key.lower().startswith("linkedto") and e.attrib.get(key) in delete_ids:
                        e.attrib.pop(key, None)

            if e.tag == "Item":
                cp = e.find("ConnectionPanel")
                if cp is not None:
                    for conn in list(cp):
                        for lk in list(conn.findall("link")):
                            if lk.attrib.get("w") in delete_ids:
                                conn.remove(lk)

        for e in targets:
            if e in list(self.root):
                self.root.remove(e)

    def delete_selected(self):
        if self.root is None or self.selected is None:
            return
        entities = self._active_selection()
        if not entities:
            return
        if any(e not in list(self.root) for e in entities):
            messagebox.showwarning("Delete", "Only root-level entities are editable in this version.")
            return
        if any(e.tag == "LinkedSubmarine" for e in entities):
            messagebox.showwarning("Delete", "LinkedSubmarine wrappers cannot be deleted as normal entities. Move or edit their metadata/XML instead.")
            return
        self.snapshot()
        self._safe_remove_entities(entities)
        self.selected = None
        self.multi_selected = []
        self._mark_dirty()
        self.refresh_properties()
        self.refresh_connections()
        self.refresh_entity_list()
        self.schedule_render(100)

    def duplicate_selected(self):
        if self.root is None or self.selected is None:
            return
        if self.selected not in list(self.root):
            messagebox.showwarning("Duplicate", "Only root-level entities are editable in this version.")
            return
        if self.selected.tag == "LinkedSubmarine":
            messagebox.showwarning("Duplicate", "LinkedSubmarine wrappers cannot be duplicated without scope-aware ID remapping.")
            return
        src = self.selected
        clone = copy.deepcopy(src)
        self.snapshot()
        clone.set("ID", str(_next_id(self.root)))

        # Safe duplication: detach graph references instead of accidentally hijacking
        # existing wires/links. Complex wired items should be re-wired explicitly.
        for key in list(clone.attrib):
            if key in ("linked", "contained", "gap", "ladders") or key.lower().startswith("linkedto"):
                clone.attrib.pop(key, None)
        if clone.tag == "Item":
            cp = clone.find("ConnectionPanel")
            if cp is not None:
                for conn in list(cp):
                    for lk in list(conn.findall("link")):
                        conn.remove(lk)
        self._offset_entity(clone, 32, -32)
        idx = list(self.root).index(src)
        self.root.insert(idx + 1, clone)
        self.selected = clone
        self._mark_dirty()
        self.refresh_properties()
        self.refresh_connections()
        self.refresh_entity_list()
        self.schedule_render(100)

    def _offset_entity(self, e: ET.Element, dx: float, dy: float):
        if e.tag in ("Item", "Structure", "Hull", "Gap") and "rect" in e.attrib:
            x, y, w, h = _parse_rect(e.attrib["rect"])
            e.set("rect", ",".join(map(_fmt_num, (x + dx, y + dy, w, h))))
        elif e.tag == "WayPoint":
            e.set("x", _fmt_num(float(e.attrib.get("x", 0)) + dx))
            e.set("y", _fmt_num(float(e.attrib.get("y", 0)) + dy))
        elif e.tag == "LinkedSubmarine":
            ox, oy = qyz_render.parse_vec2(e.attrib.get("pos", "0,0"), (0.0, 0.0))
            e.set("pos", f"{_fmt_num(ox+dx)},{_fmt_num(oy+dy)}")

    def refresh_prefabs(self):
        q = self.prefab_filter_var.get().strip().lower()
        rows = []
        for ident, (_, elem) in self.db.raw.items():
            name = elem.attrib.get("name", "")
            tag = self.db.kind.get(ident, "Item" if elem.tag.lower()=="item" else "Structure")
            hay = f"{ident} {name} {tag} {elem.tag}".lower()
            if q and q not in hay:
                continue
            rows.append((ident, tag, name))
        rows.sort(key=lambda r: (r[1], r[0]))
        self.prefab_rows = rows[:5000]
        self.prefab_list.delete(0, tk.END)
        for ident, tag, name in self.prefab_rows:
            label = f"[{tag}] {ident}"
            if name and name.lower() != ident.lower():
                label += f" — {name}"
            self.prefab_list.insert(tk.END, label)

    def on_prefab_select(self, _event=None):
        sel = self.prefab_list.curselection()
        if not sel:
            return
        ident, tag, name = self.prefab_rows[sel[0]]
        src = self.db.source_info(ident)
        self.prefab_info.configure(text=f"{tag}\nidentifier={ident}\nname={name or ident}\nsource={src[0] if src else '?'}")

    def _prefab_size(self, ident: str) -> tuple[int, int]:
        prefab = self.db.resolve(ident)
        if prefab is None:
            return 64, 64
        kind = self.db.kind.get(ident, "Item")
        if kind == "Structure":
            try:
                w = float(prefab.attrib.get("width", "0") or 0)
                h = float(prefab.attrib.get("height", "0") or 0)
                if w > 0 and h > 0:
                    return max(8, int(round(w))), max(8, int(round(h)))
            except Exception:
                pass
        try:
            prefab_scale = float(prefab.attrib.get("scale", "1") or 1)
        except Exception:
            prefab_scale = 1.0
        sprites = qyz_render.direct_sprites(prefab)
        for sp in sprites:
            x, y, w, h = qyz_render.parse_rect(sp.attrib.get("sourcerect", sp.attrib.get("sourceRect", "0,0,0,0")))
            if w > 0 and h > 0:
                if kind == "Item":
                    w *= prefab_scale
                    h *= prefab_scale
                return max(8, int(round(abs(w)))), max(8, int(round(abs(h))))
        return 64, 64

    def view_center_world(self) -> tuple[float, float]:
        cx = self.canvas.winfo_width() / 2
        cy = self.canvas.winfo_height() / 2
        return self.canvas_to_world(cx, cy)

    def place_prefab(self):
        if self.root is None:
            return
        sel = self.prefab_list.curselection()
        if not sel:
            return
        ident, tag, name = self.prefab_rows[sel[0]]
        if tag not in ("Item", "Structure"):
            return
        wx, wy = self.view_center_world()
        w, h = self._prefab_size(ident)
        e = ET.Element(tag)
        e.set("name", name or ident)
        e.set("identifier", ident)
        e.set("ID", str(_next_id(self.root)))
        e.set("rect", f"{_fmt_num(wx - w/2)},{_fmt_num(wy + h/2)},{w},{h}")
        if tag == "Item":
            e.set("markedfordeconstruction", "false")
            e.set("NonInteractable", "False")
            e.set("NonPlayerTeamInteractable", "False")
            e.set("AllowSwapping", "False")
            e.set("Rotation", "0")
        self.snapshot()
        self.root.append(e)
        self.selected = e
        self._mark_dirty()
        self.refresh_properties()
        self.refresh_connections()
        self.refresh_entity_list()
        self.schedule_render(100)

    def create_basic_entity(self, tag: str):
        if self.root is None:
            return
        wx, wy = self.view_center_world()
        eid = str(_next_id(self.root))
        if tag == "Hull":
            e = ET.Element("Hull", {
                "ID": eid,
                "rect": f"{_fmt_num(wx-128)},{_fmt_num(wy+64)},256,128",
                "water": "0",
                "backgroundsections": "",
                "RoomName": "",
                "AmbientLight": "0,0,0,0",
                "Oxygen": str(256*128),
                "IsWetRoom": "False",
                "AvoidStaying": "False",
                "DisallowedUpgrades": "",
                "SpriteDepth": "0.001",
                "Scale": "1",
                "HiddenInGame": "False",
            })
        elif tag == "Gap":
            e = ET.Element("Gap", {
                "ID": eid,
                "horizontal": "true",
                "HiddenInGame": "false",
                "IsDisabled": "false",
                "Layer": "",
                "rect": f"{_fmt_num(wx-16)},{_fmt_num(wy+64)},32,128",
            })
        elif tag == "WayPoint":
            e = ET.Element("WayPoint", {
                "ID": eid,
                "x": _fmt_num(wx),
                "y": _fmt_num(wy),
                "spawn": "Path",
                "IsDisabled": "false",
                "Layer": "",
            })
        else:
            return
        self.snapshot()
        self.root.append(e)
        self.selected = e
        self._mark_dirty()
        self.refresh_properties()
        self.refresh_connections()
        self.refresh_entity_list()
        self.schedule_render(100)

    def nudge_selected(self, dx: float, dy: float):
        entities = self._active_selection()
        if not entities:
            return
        self.snapshot()
        for e in entities:
            self._offset_entity(e, dx, dy)
        self._mark_dirty()
        self.refresh_properties()
        self.draw_selection()
        self.schedule_render(220)

    def rotate_selected(self, delta: float):
        if self.selected is None or self.selected.tag not in ("Item", "Structure"):
            return
        self.snapshot()
        cur = float(self.selected.attrib.get("Rotation", self.selected.attrib.get("rotation", "0")) or 0)
        self.selected.set("Rotation", _fmt_num((cur + delta) % 360))
        self._mark_dirty()
        self.refresh_properties()
        self.schedule_render(180)

    def resize_selected(self, factor: float):
        if self.selected is None or self.selected.tag not in ("Item", "Structure", "Hull", "Gap"):
            return
        try:
            x, y, w, h = _parse_rect(self.selected.attrib.get("rect", "0,0,0,0"))
        except Exception:
            return
        nw = max(4.0, w * factor)
        nh = max(4.0, h * factor)
        cx = x + w / 2
        cy = y - h / 2
        nx = cx - nw / 2
        ny = cy + nh / 2
        self.snapshot()
        if self.selected.tag == "Hull":
            old_area = max(1.0, abs(w*h))
            try:
                old_oxygen = float(self.selected.attrib.get("Oxygen", old_area))
            except Exception:
                old_oxygen = old_area
            oxygen_ratio = max(0.0, min(1.0, old_oxygen / old_area))
            self.selected.set("Oxygen", _fmt_num(oxygen_ratio * abs(nw*nh)))
        self.selected.set("rect", ",".join(map(_fmt_num, (nx, ny, nw, nh))))
        self._mark_dirty()
        self.refresh_properties()
        self.schedule_render(180)

    def refresh_connections(self):
        self.connection_tree.delete(*self.connection_tree.get_children())
        e = self.selected
        if e is None:
            wire_src = f" wire={self.wire_source}" if self.wire_source else ""
            wp_src = f" wp={self.waypoint_source_id}" if self.waypoint_source_id else ""
            self.connection_label.configure(text="Select an Item or WayPoint." + wire_src + wp_src)
            return
        if e.tag == "WayPoint":
            wid = e.attrib.get("ID", "")
            links = self._waypoint_links(e)
            src = f" | source={self.waypoint_source_id}" if self.waypoint_source_id else ""
            self.connection_label.configure(text=f"WayPoint {wid} spawn={e.attrib.get('spawn','')}{src}")
            for i, target in enumerate(links):
                self.connection_tree.insert("", "end", iid=f"wp{i}", text=f"linkedto{i}", values=(target,))
            return
        if e.tag != "Item":
            self.connection_label.configure(text=f"{e.tag} has no editable connections.")
            return
        cp = e.find("ConnectionPanel")
        if cp is None:
            self.connection_label.configure(text=f"Item {e.attrib.get('ID','')} has no ConnectionPanel")
            return
        src = f" | source={self.wire_source}" if self.wire_source else ""
        self.connection_label.configure(text=f"Item {e.attrib.get('ID','')} {e.attrib.get('identifier','')}{src}")
        idx = 0
        for conn in list(cp):
            name = conn.attrib.get("name")
            if not name:
                continue
            links = [lk.attrib.get("w", "") for lk in conn.findall("link") if lk.attrib.get("w")]
            iid = f"c{idx}"
            self.connection_tree.insert("", "end", iid=iid, text=f"{conn.tag}:{name}", values=(",".join(links),))
            idx += 1

    def _selected_connection_name(self) -> str | None:
        sel = self.connection_tree.selection()
        if not sel:
            return None
        textv = self.connection_tree.item(sel[0], "text")
        if ":" in textv:
            return textv.split(":", 1)[1]
        return None

    def _find_item_by_id(self, item_id: str) -> ET.Element | None:
        if self.root is None:
            return None
        # Editor operations are intentionally root-scope only. LinkedSubmarine
        # IDs are local to their nested scope and may legally collide.
        for e in list(self.root):
            if e.tag == "Item" and e.attrib.get("ID") == item_id:
                return e
        return None

    def _find_waypoint_by_id(self, waypoint_id: str) -> ET.Element | None:
        if self.root is None:
            return None
        for e in list(self.root):
            if e.tag == "WayPoint" and e.attrib.get("ID") == waypoint_id:
                return e
        return None

    def _waypoint_links(self, wp: ET.Element) -> list[str]:
        rows = []
        for k, v in wp.attrib.items():
            if k.lower().startswith("linkedto") and v.isdigit():
                suffix = k[8:]
                order = int(suffix) if suffix.isdigit() else 999999
                rows.append((order, v))
        return [v for _, v in sorted(rows)]

    def _rewrite_waypoint_links(self, wp: ET.Element, links):
        for key in list(wp.attrib):
            if key.lower().startswith("linkedto"):
                wp.attrib.pop(key, None)
        unique = []
        seen = set()
        for value in links:
            value = str(value)
            if value and value not in seen:
                unique.append(value)
                seen.add(value)
        for i, value in enumerate(unique):
            wp.set(f"linkedto{i}", value)

    def set_waypoint_source(self):
        if self.selected is None or self.selected.tag != "WayPoint":
            messagebox.showwarning("Waypoint", "Select a WayPoint first.")
            return
        wid = self.selected.attrib.get("ID", "")
        if not wid:
            return
        self.waypoint_source_id = wid
        self.overlay_vars["waypoints"].set(True)
        self.refresh_connections()
        self.schedule_render(80)

    def link_waypoints(self):
        if self.root is None or self.waypoint_source_id is None or self.selected is None or self.selected.tag != "WayPoint":
            return
        target_id = self.selected.attrib.get("ID", "")
        if not target_id or target_id == self.waypoint_source_id:
            return
        source = self._find_waypoint_by_id(self.waypoint_source_id)
        target = self._find_waypoint_by_id(target_id)
        if source is None or target is None:
            return
        source_links = self._waypoint_links(source)
        target_links = self._waypoint_links(target)
        if target_id in source_links and self.waypoint_source_id in target_links:
            return
        self.snapshot()
        if target_id not in source_links:
            source_links.append(target_id)
        if self.waypoint_source_id not in target_links:
            target_links.append(self.waypoint_source_id)
        self._rewrite_waypoint_links(source, source_links)
        self._rewrite_waypoint_links(target, target_links)
        self._mark_dirty()
        self.overlay_vars["waypoints"].set(True)
        self.refresh_connections()
        self.schedule_render(80)

    def unlink_waypoints(self):
        if self.root is None or self.selected is None or self.selected.tag != "WayPoint":
            return
        target_id = self.selected.attrib.get("ID", "")
        if not target_id:
            return
        if self.waypoint_source_id:
            source = self._find_waypoint_by_id(self.waypoint_source_id)
            target = self._find_waypoint_by_id(target_id)
            if source is None or target is None or source is target:
                return
            self.snapshot()
            self._rewrite_waypoint_links(source, [x for x in self._waypoint_links(source) if x != target_id])
            self._rewrite_waypoint_links(target, [x for x in self._waypoint_links(target) if x != self.waypoint_source_id])
        else:
            target = self._find_waypoint_by_id(target_id)
            if target is None:
                return
            old_links = self._waypoint_links(target)
            if not old_links:
                return
            self.snapshot()
            for other_id in old_links:
                other = self._find_waypoint_by_id(other_id)
                if other is not None:
                    self._rewrite_waypoint_links(other, [x for x in self._waypoint_links(other) if x != target_id])
            self._rewrite_waypoint_links(target, [])
        self._mark_dirty()
        self.overlay_vars["waypoints"].set(True)
        self.refresh_connections()
        self.schedule_render(80)

    def _find_connection(self, item: ET.Element, name: str) -> ET.Element | None:
        cp = item.find("ConnectionPanel")
        if cp is None:
            return None
        for conn in list(cp):
            if conn.attrib.get("name") == name:
                return conn
        return None

    def set_wire_source(self):
        if self.selected is None or self.selected.tag != "Item":
            return
        name = self._selected_connection_name()
        if not name:
            messagebox.showwarning("Wire", "Select a connection row first.")
            return
        iid = self.selected.attrib.get("ID", "")
        if not iid:
            return
        self.wire_source = (iid, name)
        self.refresh_connections()

    def refresh_wire_types(self):
        if not hasattr(self, "wire_type_combo"):
            return
        choices = set()
        if self.root is not None:
            for e in list(self.root):
                if e.tag == "Item" and e.find("Wire") is not None and e.attrib.get("identifier"):
                    choices.add(e.attrib["identifier"])
        for ident in self.db.raw:
            if not ident.lower().endswith("wire"):
                continue
            prefab = self.db.resolve(ident)
            if prefab is not None and any(c.tag.lower() == "wire" for c in list(prefab)):
                choices.add(ident)
        values = sorted(choices)
        self.wire_type_combo.configure(values=values)
        current = self.wire_type_var.get()
        if current not in choices:
            if "redwire" in choices:
                self.wire_type_var.set("redwire")
            elif values:
                self.wire_type_var.set(values[0])

    def _item_center(self, item: ET.Element) -> tuple[float, float]:
        x, y, w, h = _parse_rect(item.attrib.get("rect", "0,0,0,0"))
        return x + w / 2, y - h / 2

    def _orthogonal_wire_nodes(self, sx: float, sy: float, tx: float, ty: float) -> str:
        points = [(sx, sy)]
        if abs(tx - sx) >= abs(ty - sy):
            mid = self._snap((sx + tx) / 2)
            points.extend([(mid, sy), (mid, ty)])
        else:
            mid = self._snap((sy + ty) / 2)
            points.extend([(sx, mid), (tx, mid)])
        points.append((tx, ty))
        dedup = []
        for p in points:
            if not dedup or abs(p[0]-dedup[-1][0]) > 1e-6 or abs(p[1]-dedup[-1][1]) > 1e-6:
                dedup.append(p)
        vals = []
        for x, y in dedup:
            vals.extend((_fmt_num(x), _fmt_num(y)))
        return ";".join(vals)

    def _wire_endpoint_items(self, wire_id: str) -> list[ET.Element]:
        if self.root is None:
            return []
        out = []
        seen = set()
        for item in list(self.root):
            if item.tag != "Item":
                continue
            cp = item.find("ConnectionPanel")
            if cp is None:
                continue
            found = any(
                lk.attrib.get("w") == wire_id
                for conn in list(cp)
                for lk in conn.findall("link")
            )
            if found and id(item) not in seen:
                out.append(item)
                seen.add(id(item))
        return out

    def route_selected_wire(self):
        if self.root is None or self.selected is None or self.selected.tag != "Item":
            return
        wn = self.selected.find("Wire")
        wid = self.selected.attrib.get("ID", "")
        if wn is None or not wid:
            return
        endpoints = self._wire_endpoint_items(wid)
        if len(endpoints) != 2:
            messagebox.showwarning("Wire", f"Wire {wid} has {len(endpoints)} endpoint item(s); expected 2.")
            return
        sx, sy = self._item_center(endpoints[0])
        tx, ty = self._item_center(endpoints[1])
        self.snapshot()
        wn.set("nodes", self._orthogonal_wire_nodes(sx, sy, tx, ty))
        self.overlay_vars["wires"].set(True)
        self._mark_dirty()
        self.schedule_render(80)

    def connect_wire(self):
        if self.root is None or self.wire_source is None or self.selected is None or self.selected.tag != "Item":
            return
        target_name = self._selected_connection_name()
        if not target_name:
            messagebox.showwarning("Wire", "Select a target connection row first.")
            return
        source_item = self._find_item_by_id(self.wire_source[0])
        if source_item is None:
            messagebox.showerror("Wire", "Source item no longer exists.")
            self.wire_source = None
            return
        source_conn = self._find_connection(source_item, self.wire_source[1])
        target_conn = self._find_connection(self.selected, target_name)
        if source_conn is None or target_conn is None:
            messagebox.showerror("Wire", "Source or target connection no longer exists.")
            return
        source_item_id = source_item.attrib.get("ID", "")
        target_item_id = self.selected.attrib.get("ID", "")
        if source_item_id == target_item_id and self.wire_source[1] == target_name:
            messagebox.showwarning("Wire", "Cannot wire a connection to itself.")
            return
        source_wire_ids = {lk.attrib.get("w","") for lk in source_conn.findall("link") if lk.attrib.get("w")}
        target_wire_ids = {lk.attrib.get("w","") for lk in target_conn.findall("link") if lk.attrib.get("w")}
        if source_wire_ids & target_wire_ids:
            messagebox.showwarning("Wire", "These two connections are already directly linked by a wire.")
            return
        sx, sy = self._item_center(source_item)
        tx, ty = self._item_center(self.selected)
        wire_ident = self.wire_type_var.get()
        template = next((e for e in list(self.root) if e.tag == "Item" and e.attrib.get("identifier") == wire_ident and e.find("Wire") is not None), None)
        prefab = self.db.resolve(wire_ident)
        if template is None and (prefab is None or not any(c.tag.lower()=="wire" for c in list(prefab))):
            messagebox.showerror("Wire", f"{wire_ident} is not a resolvable Wire prefab.")
            return

        self.snapshot()
        wid = str(_next_id(self.root))
        if template is not None:
            wire = copy.deepcopy(template)
            wire.set("ID", wid)
        else:
            ww, wh = self._prefab_size(wire_ident)
            wire = ET.Element("Item", {
                "name": "",
                "identifier": wire_ident,
                "ID": wid,
                "rect": f"{_fmt_num(sx-ww/2)},{_fmt_num(sy+wh/2)},{ww},{wh}",
                "markedfordeconstruction": "false",
                "NonInteractable": "False",
                "NonPlayerTeamInteractable": "False",
                "AllowSwapping": "False",
                "Rotation": "0",
            })
            ET.SubElement(wire, "Wire", {"nodes": ""})
        for key in list(wire.attrib):
            if key in ("linked", "contained", "gap", "ladders") or key.lower().startswith("linkedto"):
                wire.attrib.pop(key, None)
        try:
            _, _, ww, wh = _parse_rect(wire.attrib.get("rect", "0,0,42,16"))
        except Exception:
            ww, wh = 42, 16
        wire.set("rect", ",".join(map(_fmt_num, (sx - ww/2, sy + wh/2, ww, wh))))
        wn = wire.find("Wire")
        if wn is not None:
            wn.set("nodes", self._orthogonal_wire_nodes(sx, sy, tx, ty))
        for conn, endpoint in ((source_conn, "0"), (target_conn, "1")):
            ET.SubElement(conn, "link", {"w": wid, "i": endpoint})
        self.root.append(wire)
        self.selected = self._find_item_by_id(self.selected.attrib.get("ID", ""))
        self.overlay_vars["wires"].set(True)
        self._mark_dirty()
        self.refresh_connections()
        self.refresh_entity_list()
        self.schedule_render(120)

    def disconnect_connection(self):
        if self.root is None or self.selected is None or self.selected.tag != "Item":
            return
        name = self._selected_connection_name()
        if not name:
            return
        conn = self._find_connection(self.selected, name)
        if conn is None:
            return
        wire_ids = {lk.attrib.get("w", "") for lk in conn.findall("link") if lk.attrib.get("w")}
        if not wire_ids:
            return
        self.snapshot()
        for item in self.root.iter("Item"):
            cp = item.find("ConnectionPanel")
            if cp is None:
                continue
            for c in list(cp):
                for lk in list(c.findall("link")):
                    if lk.attrib.get("w") in wire_ids:
                        c.remove(lk)
        for item in list(self.root):
            if item.tag == "Item" and item.attrib.get("ID") in wire_ids:
                self.root.remove(item)
        self._mark_dirty()
        self.refresh_connections()
        self.refresh_entity_list()
        self.schedule_render(120)

    def show_validation(self, silent=False):
        if self.root is None:
            return
        report = validate_root(self.root, self.db)
        if self.missing_required_packages:
            report["errors"].append("required content package(s) not found locally: " + ", ".join(self.missing_required_packages))
            report["pass"] = False
        report["loaded_mod_dirs"] = [str(p) for p in self.extra_mod_dirs]
        text = json.dumps(report, ensure_ascii=False, indent=2)
        self.gate_text.configure(state="normal")
        self.gate_text.delete("1.0", tk.END)
        self.gate_text.insert("1.0", text)
        self.gate_text.configure(state="disabled")
        if not silent:
            if report["pass"]:
                messagebox.showinfo("Gate", f"PASS\nWarnings: {len(report['warnings'])}")
            else:
                messagebox.showerror("Gate", f"FAIL\nErrors: {len(report['errors'])}")


def selftest(path: pathlib.Path) -> int:
    db = qyz_render.PrefabDB()
    root = _load_root(path)
    fixed = _normalize_for_save(root)
    report = validate_root(root, db)

    # Exercise a reversible geometry edit in-memory.
    movable = next((e for e in _iter_top_entities(root) if e.tag in ("Item", "Structure", "Hull", "Gap") and "rect" in e.attrib), None)
    if movable is None:
        raise RuntimeError("selftest: no movable entity")
    before = movable.attrib["rect"]
    x, y, w, h = _parse_rect(before)
    movable.set("rect", ",".join(map(_fmt_num, (x + 1, y + 1, w, h))))
    movable.set("rect", before)

    out = pathlib.Path(tempfile.gettempdir()) / "qyz_editor_selftest.sub"
    _write_sub(out, root)
    reopened = _load_root(out)
    report2 = validate_root(reopened, db)
    result = {
        "input": str(path),
        "normalized_structure_names": fixed,
        "gate_before": report,
        "gate_after_roundtrip": report2,
        "roundtrip_ok": _serialize_root(root) == _serialize_root(reopened),
        "output": str(out),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if report2["pass"] and result["roundtrip_ok"] else 2


def ui_selftest(path: pathlib.Path) -> int:
    temp_sub = pathlib.Path(tempfile.gettempdir()) / "qyz_editor_ui_selftest.sub"
    shutil.copy2(path, temp_sub)
    app = Editor(None)
    app.withdraw()
    app.load_path(temp_sub)
    app.update_idletasks()

    root = app.root
    assert root is not None
    initial_count = len(list(_iter_top_entities(root)))
    entity_rows = len(getattr(app, "entity_rows", {}))

    # Select a normal item through the same state path used by the UI.
    item = next((e for e in _iter_top_entities(root) if e.tag == "Item"), None)
    if item is None:
        raise RuntimeError("ui-selftest: no Item")
    app.selected = item
    app.refresh_properties()
    app.refresh_connections()
    xml_len = len(app.xml_text.get("1.0", tk.END).strip())

    # Exercise create -> undo without touching the real user file.
    wp_before = sum(1 for _ in root.iter("WayPoint"))
    app.create_basic_entity("WayPoint")
    wp_after_create = sum(1 for _ in app.root.iter("WayPoint"))
    app.undo()
    wp_after_undo = sum(1 for _ in app.root.iter("WayPoint"))

    # Exercise the visual wire workflow using two real ConnectionPanels.
    connectable = []
    for candidate in _iter_top_entities(app.root):
        if candidate.tag != "Item":
            continue
        cp = candidate.find("ConnectionPanel")
        if cp is None:
            continue
        names = [c.attrib.get("name") for c in list(cp) if c.attrib.get("name")]
        if names:
            connectable.append((candidate, names[0]))
        if len(connectable) >= 2:
            break
    wire_before = sum(1 for e in app.root.iter("Item") if e.attrib.get("identifier") == "redwire")
    wire_gate_pass = False
    wire_after = wire_before
    if len(connectable) >= 2:
        source, source_name = connectable[0]
        target, target_name = connectable[1]
        app.selected = source
        app.refresh_connections()
        source_rows = app.connection_tree.get_children()
        if source_rows:
            # Select the exact named connection if possible.
            row = next((r for r in source_rows if app.connection_tree.item(r, "text").endswith(":"+source_name)), source_rows[0])
            app.connection_tree.selection_set(row)
            app.set_wire_source()
        app.selected = target
        app.refresh_connections()
        target_rows = app.connection_tree.get_children()
        if target_rows:
            row = next((r for r in target_rows if app.connection_tree.item(r, "text").endswith(":"+target_name)), target_rows[0])
            app.connection_tree.selection_set(row)
            app.connect_wire()
            wire_after = sum(1 for e in app.root.iter("Item") if e.attrib.get("identifier") == "redwire")
            wire_gate_pass = validate_root(app.root, app.db)["pass"] and wire_after == wire_before + 1
            app.undo()

    # Exercise WayPoint pair linking on a pair that is not already connected.
    wp_pair = None
    path_wps = [e for e in _iter_top_entities(app.root) if e.tag == "WayPoint" and e.attrib.get("spawn") == "Path"]
    for i, a in enumerate(path_wps):
        aid = a.attrib.get("ID", "")
        alinks = set(app._waypoint_links(a))
        for b in path_wps[i+1:]:
            bid = b.attrib.get("ID", "")
            if aid and bid and bid not in alinks:
                wp_pair = (a, b)
                break
        if wp_pair:
            break
    waypoint_link_pass = False
    if wp_pair:
        a, b = wp_pair
        app.selected = a
        app.set_waypoint_source()
        app.selected = b
        app.link_waypoints()
        aid = a.attrib.get("ID", "")
        bid = b.attrib.get("ID", "")
        waypoint_link_pass = (
            bid in app._waypoint_links(a)
            and aid in app._waypoint_links(b)
            and validate_root(app.root, app.db)["pass"]
        )
        app.undo()
        app.waypoint_source_id = None

    # Exercise multi-select alignment and undo.
    align_candidates = [e for e in _iter_top_entities(app.root) if e.tag == "Structure" and app.entity_bounds(e) is not None][:3]
    align_pass = False
    if len(align_candidates) == 3:
        before_rects = [e.attrib.get("rect") for e in align_candidates]
        app.multi_selected = align_candidates[:]
        app.selected = align_candidates[0]
        app.align_selected("left")
        lefts = [app.entity_bounds(e)[0] for e in align_candidates]
        align_pass = max(lefts) - min(lefts) < 1e-6
        app.undo()
        restored = [e.attrib.get("rect") for e in list(_iter_top_entities(app.root)) if e.tag == "Structure"][:3]
        align_pass = align_pass and restored == before_rects

    # Exercise graph-safe deletion of a linked waypoint and undo.
    linked_wp = next((e for e in _iter_top_entities(app.root) if e.tag == "WayPoint" and app._waypoint_links(e)), None)
    safe_delete_pass = False
    if linked_wp is not None:
        wp_count_before_delete = sum(1 for _ in app.root.iter("WayPoint"))
        app.selected = linked_wp
        app.multi_selected = [linked_wp]
        app.delete_selected()
        wp_count_after_delete = sum(1 for _ in app.root.iter("WayPoint"))
        safe_delete_pass = (
            wp_count_after_delete == wp_count_before_delete - 1
            and validate_root(app.root, app.db)["pass"]
        )
        app.undo()
        safe_delete_pass = safe_delete_pass and sum(1 for _ in app.root.iter("WayPoint")) == wp_count_before_delete

    app.multi_selected = []
    gate = validate_root(app.root, app.db)
    save_ok = app.save()
    reopened = _load_root(temp_sub)
    gate_after = validate_root(reopened, app.db)
    result = {
        "input": str(path),
        "entity_rows": entity_rows,
        "initial_root_entities": initial_count,
        "xml_panel_chars": xml_len,
        "waypoint_counts": [wp_before, wp_after_create, wp_after_undo],
        "undo_ok": wp_after_create == wp_before + 1 and wp_after_undo == wp_before,
        "wire_counts": [wire_before, wire_after],
        "wire_gate_pass": wire_gate_pass,
        "waypoint_link_pass": waypoint_link_pass,
        "align_pass": align_pass,
        "safe_delete_pass": safe_delete_pass,
        "gate_before_save": gate,
        "save_ok": bool(save_ok),
        "gate_after_save": gate_after,
    }
    app.destroy()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["undo_ok"] and result["wire_gate_pass"] and result["waypoint_link_pass"] and result["align_pass"] and result["safe_delete_pass"] and save_ok and gate_after["pass"] and entity_rows > 0 and xml_len > 0 else 3


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("sub", nargs="?", default=str(DEFAULT_SUB))
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--ui-selftest", action="store_true")
    args = ap.parse_args()
    p = pathlib.Path(args.sub)
    if args.selftest:
        raise SystemExit(selftest(p))
    if args.ui_selftest:
        raise SystemExit(ui_selftest(p))
    app = Editor(p if p.exists() else None)
    app.mainloop()
