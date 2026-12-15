from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import pathlib
import shutil
import sys
import time
import xml.etree.ElementTree as ET
from collections import Counter
from typing import Any

from PIL import Image, ImageChops, ImageDraw, ImageStat

import qyz_editor
import qyz_render


ROOT = pathlib.Path(__file__).resolve().parent
ITER_ROOT = ROOT / "iterations"


def now_stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def slug(text: str) -> str:
    out = "".join(c.lower() if c.isalnum() else "-" for c in text)
    while "--" in out:
        out = out.replace("--", "-")
    return out.strip("-") or "session"


def assign_stable_checkval(root: ET.Element) -> int:
    root.attrib.pop("checkval", None)
    payload = ET.tostring(root, encoding="utf-8")
    value = int.from_bytes(hashlib.sha256(payload).digest()[:4], "little") & 0x7FFFFFFF
    if value == 0:
        value = 1
    root.set("checkval", str(value))
    return value


def load_json(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: pathlib.Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def session_dir(name: str) -> pathlib.Path:
    return ITER_ROOT / slug(name)


def state_path(name: str) -> pathlib.Path:
    return session_dir(name) / "state.json"


def load_state(name: str) -> dict:
    p = state_path(name)
    if not p.exists():
        raise FileNotFoundError(f"session not initialized: {name}")
    return load_json(p)


def save_state(name: str, state: dict) -> None:
    save_json(state_path(name), state)


def revision_dir(name: str, revision: str) -> pathlib.Path:
    return session_dir(name) / "revisions" / revision


def candidate_dir(name: str, candidate: str) -> pathlib.Path:
    return session_dir(name) / "candidates" / candidate


def scope_element(root: ET.Element, scope: str | None) -> ET.Element:
    scope = scope or "root"
    if scope == "root":
        return root
    if scope.startswith("linked:"):
        target = scope.split(":", 1)[1]
        for e in root.findall("LinkedSubmarine"):
            if e.attrib.get("name") == target:
                return e
        raise ValueError(f"LinkedSubmarine scope not found: {target}")
    raise ValueError(f"unsupported scope: {scope}")


def direct_entities(parent: ET.Element) -> list[ET.Element]:
    return [e for e in list(parent) if e.tag in qyz_editor.ALLOWED_ENTITY_TAGS]


def match_selector(e: ET.Element, sel: dict) -> bool:
    if "tag" in sel and e.tag != str(sel["tag"]):
        return False
    if "id" in sel and e.attrib.get("ID") != str(sel["id"]):
        return False
    if "identifier" in sel and e.attrib.get("identifier") != str(sel["identifier"]):
        return False
    if "name" in sel and e.attrib.get("name") != str(sel["name"]):
        return False
    if "roomname" in sel and e.attrib.get("RoomName") != str(sel["roomname"]):
        return False
    if "contains" in sel:
        q = str(sel["contains"]).lower()
        hay = " ".join([
            e.tag,
            e.attrib.get("ID", ""),
            e.attrib.get("identifier", ""),
            e.attrib.get("name", ""),
            e.attrib.get("RoomName", ""),
        ]).lower()
        if q not in hay:
            return False
    return True


def select(parent: ET.Element, sel: dict, many: bool = False) -> list[ET.Element]:
    rows = [e for e in direct_entities(parent) if match_selector(e, sel)]
    if "index" in sel:
        idx = int(sel["index"])
        rows = [rows[idx]] if 0 <= idx < len(rows) else []
    if not rows:
        raise ValueError(f"selector matched nothing: {sel}")
    if not many and len(rows) != 1:
        raise ValueError(f"selector expected exactly one entity but matched {len(rows)}: {sel}")
    return rows if many else [rows[0]]


def fmt(v: float) -> str:
    return qyz_editor._fmt_num(v)


def parse_rect(e: ET.Element) -> tuple[float, float, float, float]:
    return qyz_editor._parse_rect(e.attrib.get("rect", "0,0,0,0"))


def scope_offset(root: ET.Element, scope: str | None) -> tuple[float, float]:
    scope = scope or "root"
    if scope == "root":
        return 0.0, 0.0
    if scope.startswith("linked:"):
        linked = scope_element(root, scope)
        return qyz_render.parse_vec2(linked.attrib.get("pos", "0,0"), (0.0, 0.0))
    return 0.0, 0.0


def entity_bounds(root: ET.Element, scope: str, e: ET.Element) -> tuple[float, float, float, float] | None:
    ox, oy = scope_offset(root, scope)
    try:
        if e.tag in ("Item", "Structure", "Hull", "Gap"):
            x, y, w, h = parse_rect(e)
            return x + ox, y - h + oy, x + w + ox, y + oy
        if e.tag == "WayPoint":
            x = float(e.attrib.get("x", 0)) + ox
            y = float(e.attrib.get("y", 0)) + oy
            return x - 20, y - 20, x + 20, y + 20
        if e.tag == "LinkedSubmarine":
            lox, loy = qyz_render.parse_vec2(e.attrib.get("pos", "0,0"), (0.0, 0.0))
            bs = []
            for c in list(e):
                if c.tag in ("Item", "Structure", "Hull", "Gap"):
                    x, y, w, h = qyz_editor._parse_rect(c.attrib.get("rect", "0,0,0,0"))
                    bs.append((x + lox, y - h + loy, x + w + lox, y + loy))
            if bs:
                return min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)
            return lox - 32, loy - 32, lox + 32, loy + 32
    except Exception:
        return None
    return None


def union_bounds(bounds: list[tuple[float, float, float, float] | None]) -> tuple[float, float, float, float] | None:
    bs = [b for b in bounds if b is not None]
    if not bs:
        return None
    return (
        min(b[0] for b in bs),
        min(b[1] for b in bs),
        max(b[2] for b in bs),
        max(b[3] for b in bs),
    )


def next_scope_id(parent: ET.Element) -> int:
    ids = []
    for e in list(parent):
        raw = e.attrib.get("ID", "")
        if raw.isdigit():
            ids.append(int(raw))
    return max(ids, default=0) + 1


def offset_entity(e: ET.Element, dx: float, dy: float) -> None:
    if e.tag in ("Item", "Structure", "Hull", "Gap"):
        x, y, w, h = parse_rect(e)
        e.set("rect", ",".join(map(fmt, (x + dx, y + dy, w, h))))
    elif e.tag == "WayPoint":
        e.set("x", fmt(float(e.attrib.get("x", 0)) + dx))
        e.set("y", fmt(float(e.attrib.get("y", 0)) + dy))
    elif e.tag == "LinkedSubmarine":
        x, y = qyz_render.parse_vec2(e.attrib.get("pos", "0,0"), (0.0, 0.0))
        e.set("pos", f"{fmt(x+dx)},{fmt(y+dy)}")
    else:
        raise ValueError(f"move unsupported for {e.tag}")


def waypoint_links(e: ET.Element) -> list[str]:
    rows = []
    for k, v in e.attrib.items():
        if k.lower().startswith("linkedto") and v.isdigit():
            suffix = k[8:]
            order = int(suffix) if suffix.isdigit() else 999999
            rows.append((order, v))
    return [v for _, v in sorted(rows)]


def rewrite_waypoint_links(e: ET.Element, links: list[str]) -> None:
    for k in list(e.attrib):
        if k.lower().startswith("linkedto"):
            e.attrib.pop(k, None)
    seen = set()
    out = []
    for v in links:
        v = str(v)
        if v and v not in seen:
            seen.add(v)
            out.append(v)
    for i, v in enumerate(out):
        e.set(f"linkedto{i}", v)


def find_direct_by_id(parent: ET.Element, tag: str, eid: str) -> ET.Element | None:
    for e in list(parent):
        if e.tag == tag and e.attrib.get("ID") == str(eid):
            return e
    return None


def item_center(e: ET.Element) -> tuple[float, float]:
    x, y, w, h = parse_rect(e)
    return x + w / 2, y - h / 2


def orthogonal_nodes(sx: float, sy: float, tx: float, ty: float, grid: float = 8.0) -> str:
    def snap(v: float) -> float:
        return round(v / grid) * grid
    pts = [(sx, sy)]
    if abs(tx - sx) >= abs(ty - sy):
        mid = snap((sx + tx) / 2)
        pts += [(mid, sy), (mid, ty)]
    else:
        mid = snap((sy + ty) / 2)
        pts += [(sx, mid), (tx, mid)]
    pts.append((tx, ty))
    dedup = []
    for p in pts:
        if not dedup or p != dedup[-1]:
            dedup.append(p)
    vals = []
    for x, y in dedup:
        vals += [fmt(x), fmt(y)]
    return ";".join(vals)


def prefab_size(db: qyz_render.PrefabDB, ident: str) -> tuple[int, int]:
    prefab = db.resolve(ident)
    if prefab is None:
        return 64, 64
    kind = db.kind.get(ident, "Item")
    if kind == "Structure":
        try:
            w = float(prefab.attrib.get("width", "0") or 0)
            h = float(prefab.attrib.get("height", "0") or 0)
            if w > 0 and h > 0:
                return max(8, round(w)), max(8, round(h))
        except Exception:
            pass
    try:
        scale = float(prefab.attrib.get("scale", "1") or 1)
    except Exception:
        scale = 1.0
    for sp in qyz_render.direct_sprites(prefab):
        _, _, w, h = qyz_render.parse_rect(sp.attrib.get("sourcerect", sp.attrib.get("sourceRect", "0,0,0,0")))
        if w > 0 and h > 0:
            if kind == "Item":
                w *= scale
                h *= scale
            return max(8, round(abs(w))), max(8, round(abs(h)))
    return 64, 64


def apply_operation(root: ET.Element, db: qyz_render.PrefabDB, op: dict) -> dict:
    kind = op["op"]
    scope = op.get("scope", "root")
    parent = scope_element(root, scope)
    affected_before = []
    affected_after = []

    if kind == "set_submarine_attr":
        if scope != "root":
            raise ValueError("set_submarine_attr only supports the root Submarine")
        attrs = {str(k): str(v) for k, v in op.get("attrs", {}).items()}
        before = {k: root.attrib.get(k) for k in attrs}
        for k, v in attrs.items():
            root.set(k, v)
        return {"op": kind, "before": before, "attrs": attrs, "bounds": None}

    if kind == "set_component_attr":
        rows = select(parent, op["selector"], many=bool(op.get("many", False)))
        component_tag = str(op["component"])
        component_index = int(op.get("component_index", 0))
        attrs = {str(k): str(v) for k, v in op.get("attrs", {}).items()}
        changed = []
        for e in rows:
            comps = e.findall(component_tag)
            if component_index < 0 or component_index >= len(comps):
                raise ValueError(
                    f"{e.tag} ID={e.attrib.get('ID')} has no {component_tag}[{component_index}] component"
                )
            comp = comps[component_index]
            before = {k: comp.attrib.get(k) for k in attrs}
            for k, v in attrs.items():
                comp.set(k, v)
            changed.append({
                "entity_id": e.attrib.get("ID"),
                "identifier": e.attrib.get("identifier", ""),
                "component": component_tag,
                "component_index": component_index,
                "before": before,
                "attrs": attrs,
            })
        return {
            "op": kind,
            "matched": len(rows),
            "changes": changed,
            "bounds": union_bounds([entity_bounds(root, scope, e) for e in rows]),
        }

    if kind in ("move", "set_attr", "delete", "duplicate", "resize"):
        many = bool(op.get("many", False))
        rows = select(parent, op["selector"], many=many)
        affected_before += [entity_bounds(root, scope, e) for e in rows]

    if kind == "move":
        dx, dy = float(op.get("dx", 0)), float(op.get("dy", 0))
        for e in rows:
            offset_entity(e, dx, dy)
        affected_after += [entity_bounds(root, scope, e) for e in rows]
        return {"op": kind, "matched": len(rows), "dx": dx, "dy": dy, "bounds": union_bounds(affected_before + affected_after)}

    if kind == "set_attr":
        attrs = {str(k): str(v) for k, v in op.get("attrs", {}).items()}
        for e in rows:
            for k, v in attrs.items():
                e.set(k, v)
        affected_after += [entity_bounds(root, scope, e) for e in rows]
        return {"op": kind, "matched": len(rows), "attrs": attrs, "bounds": union_bounds(affected_before + affected_after)}

    if kind == "resize":
        fx = float(op.get("factor_x", op.get("factor", 1.0)))
        fy = float(op.get("factor_y", op.get("factor", 1.0)))
        for e in rows:
            if e.tag not in ("Item", "Structure", "Hull", "Gap"):
                raise ValueError(f"resize unsupported for {e.tag}")
            x, y, w, h = parse_rect(e)
            nw, nh = max(4, w * fx), max(4, h * fy)
            cx, cy = x + w / 2, y - h / 2
            e.set("rect", ",".join(map(fmt, (cx - nw / 2, cy + nh / 2, nw, nh))))
            if e.tag == "Hull":
                old_area = max(1.0, abs(w * h))
                try:
                    ratio = float(e.attrib.get("Oxygen", old_area)) / old_area
                except Exception:
                    ratio = 1.0
                e.set("Oxygen", fmt(max(0, min(1, ratio)) * abs(nw * nh)))
        affected_after += [entity_bounds(root, scope, e) for e in rows]
        return {"op": kind, "matched": len(rows), "factor_x": fx, "factor_y": fy, "bounds": union_bounds(affected_before + affected_after)}

    if kind == "duplicate":
        dx, dy = float(op.get("dx", 32)), float(op.get("dy", -32))
        copies = int(op.get("copies", 1))
        created = []
        for src in rows:
            if src.tag == "LinkedSubmarine":
                raise ValueError("LinkedSubmarine duplication is intentionally blocked")
            insert_at = list(parent).index(src) + 1
            for _ in range(copies):
                c = copy.deepcopy(src)
                c.set("ID", str(next_scope_id(parent)))
                for key in list(c.attrib):
                    if key in ("linked", "contained", "gap", "ladders") or key.lower().startswith("linkedto"):
                        c.attrib.pop(key, None)
                if c.tag == "Item":
                    cp = c.find("ConnectionPanel")
                    if cp is not None:
                        for conn in list(cp):
                            for lk in list(conn.findall("link")):
                                conn.remove(lk)
                offset_entity(c, dx, dy)
                parent.insert(insert_at, c)
                insert_at += 1
                created.append(c)
        affected_after += [entity_bounds(root, scope, e) for e in created]
        return {"op": kind, "created": len(created), "bounds": union_bounds(affected_before + affected_after)}

    if kind == "delete":
        if any(e.tag == "LinkedSubmarine" for e in rows):
            raise ValueError("LinkedSubmarine deletion is intentionally blocked")
        delete_ids = {e.attrib.get("ID", "") for e in rows if e.attrib.get("ID", "").isdigit()}
        # root/scope-local cleanup
        for e in list(parent):
            if e in rows:
                continue
            if e.tag == "WayPoint":
                rewrite_waypoint_links(e, [x for x in waypoint_links(e) if x not in delete_ids])
            for key in ("linked", "contained", "gap", "ladders", "linkedto"):
                raw = e.attrib.get(key)
                if raw is not None:
                    vals = [v.strip() for v in raw.split(",") if v.strip() and v.strip() not in delete_ids]
                    if vals:
                        e.set(key, ",".join(vals))
                    else:
                        e.attrib.pop(key, None)
            if e.tag == "Item":
                cp = e.find("ConnectionPanel")
                if cp is not None:
                    for conn in list(cp):
                        for lk in list(conn.findall("link")):
                            if lk.attrib.get("w") in delete_ids:
                                conn.remove(lk)
        for e in rows:
            parent.remove(e)
        return {"op": kind, "deleted": len(rows), "bounds": union_bounds(affected_before)}

    if kind == "add_prefab":
        ident = str(op["identifier"])
        prefab = db.resolve(ident)
        if prefab is None:
            raise ValueError(f"unresolved prefab: {ident}")
        tag = db.kind.get(ident, "Item")
        x, y = float(op["x"]), float(op["y"])
        w, h = prefab_size(db, ident)
        e = ET.Element(tag, {
            "name": prefab.attrib.get("name", ""),
            "identifier": ident,
            "ID": str(next_scope_id(parent)),
            "rect": f"{fmt(x-w/2)},{fmt(y+h/2)},{w},{h}",
        })
        if tag == "Item":
            e.set("markedfordeconstruction", "false")
            e.set("NonInteractable", "False")
            e.set("NonPlayerTeamInteractable", "False")
            e.set("AllowSwapping", "False")
            e.set("Rotation", "0")
        for k, v in op.get("attrs", {}).items():
            e.set(str(k), str(v))
        parent.append(e)
        return {"op": kind, "id": e.attrib["ID"], "identifier": ident, "bounds": entity_bounds(root, scope, e)}

    if kind == "contain_existing":
        container = select(parent, op["container"])[0]
        item = select(parent, op["item"])[0]
        if container.tag != "Item" or item.tag != "Item":
            raise ValueError("contain_existing requires Item selectors")
        if container is item:
            raise ValueError("an Item cannot contain itself")
        containers = container.findall("ItemContainer")
        if not containers:
            raise ValueError(f"container Item {container.attrib.get('ID')} has no saved ItemContainer component")
        container_index = int(op.get("container_index", 0))
        if container_index < 0 or container_index >= len(containers):
            raise ValueError(f"ItemContainer index out of range: {container_index}")
        target_ic = containers[container_index]
        item_id = item.attrib.get("ID", "")
        if not item_id:
            raise ValueError("contained Item has no ID")

        existing_owners = []
        for owner in direct_entities(parent):
            if owner.tag != "Item":
                continue
            for idx, ic in enumerate(owner.findall("ItemContainer")):
                vals = [
                    x.strip()
                    for x in ic.attrib.get("contained", "").replace(";", ",").split(",")
                    if x.strip()
                ]
                if item_id in vals:
                    existing_owners.append((owner.attrib.get("ID"), idx))
        if existing_owners:
            raise ValueError(f"Item {item_id} is already contained by {existing_owners}")

        existing = [x.strip() for x in target_ic.attrib.get("contained", "").split(",") if x.strip()]
        if existing and not bool(op.get("allow_nonempty", False)):
            raise ValueError(
                f"container {container.attrib.get('ID')} ItemContainer[{container_index}] is not empty: {existing}"
            )
        target_ic.set("contained", ",".join(existing + [item_id]))
        if bool(op.get("center_on_container", True)):
            cx, cy = item_center(container)
            try:
                _, _, iw, ih = qyz_editor._parse_rect(item.attrib.get("rect", "0,0,16,16"))
                item.set("rect", ",".join(map(fmt, (cx-iw/2, cy+ih/2, iw, ih))))
            except Exception:
                pass
        return {
            "op": kind,
            "container_id": container.attrib.get("ID"),
            "item_id": item_id,
            "identifier": item.attrib.get("identifier", ""),
            "bounds": entity_bounds(root, scope, container),
        }

    if kind == "add_contained_template":
        container = select(parent, op["container"])[0]
        if container.tag != "Item":
            raise ValueError("container selector must match an Item")
        containers = container.findall("ItemContainer")
        if not containers:
            raise ValueError(f"container Item {container.attrib.get('ID')} has no saved ItemContainer component")
        container_index = int(op.get("container_index", 0))
        if container_index < 0 or container_index >= len(containers):
            raise ValueError(f"ItemContainer index out of range: {container_index}")
        ic = containers[container_index]

        template_path = pathlib.Path(str(op["template_sub"]))
        template_id = str(op["template_item_id"])
        template_root = qyz_editor._load_root(template_path)
        template = next(
            (e for e in template_root.iter("Item") if e.attrib.get("ID") == template_id),
            None
        )
        if template is None:
            raise ValueError(f"template Item {template_id} not found in {template_path}")
        expected_ident = str(op.get("identifier", template.attrib.get("identifier", "")))
        if expected_ident and template.attrib.get("identifier", "") != expected_ident:
            raise ValueError(
                f"template identifier mismatch: expected {expected_ident}, got {template.attrib.get('identifier','')}"
            )

        existing = [x.strip() for x in ic.attrib.get("contained", "").split(",") if x.strip()]
        if existing and not bool(op.get("allow_nonempty", False)):
            raise ValueError(
                f"container {container.attrib.get('ID')} ItemContainer[{container_index}] is not empty: {existing}"
            )

        clone = copy.deepcopy(template)
        new_id = str(next_scope_id(parent))
        clone.set("ID", new_id)

        # The saved world-space rect of a contained item is not authoritative,
        # but centering it on the loader makes editor/debug views coherent.
        cx, cy = item_center(container)
        try:
            _, _, cw, ch = qyz_editor._parse_rect(clone.attrib.get("rect", "0,0,48,40"))
        except Exception:
            cw, ch = 48.0, 40.0
        clone.set("rect", ",".join(map(fmt, (cx-cw/2, cy+ch/2, cw, ch))))

        # Remove donor-sub graph references, but preserve official per-component
        # save-state (condition, Holdable/TurretAmmo state, etc.).
        for key in list(clone.attrib):
            if key in ("linked", "contained", "gap", "ladders") or key.lower().startswith("linkedto"):
                clone.attrib.pop(key, None)
        for child_ic in clone.findall("ItemContainer"):
            # Nested donor contents are not portable unless recreated explicitly.
            child_ic.set("contained", "")

        parent.append(clone)
        ic.set("contained", ",".join(existing + [new_id]))
        return {
            "op": kind,
            "container_id": container.attrib.get("ID"),
            "item_id": new_id,
            "identifier": clone.attrib.get("identifier", ""),
            "bounds": entity_bounds(root, scope, container),
        }

    if kind == "create":
        tag = str(op["tag"])
        x, y = float(op["x"]), float(op["y"])
        eid = str(next_scope_id(parent))
        if tag == "Hull":
            w, h = float(op.get("w", 256)), float(op.get("h", 128))
            e = ET.Element("Hull", {
                "ID": eid, "rect": f"{fmt(x-w/2)},{fmt(y+h/2)},{fmt(w)},{fmt(h)}",
                "water": "0", "backgroundsections": "", "RoomName": "", "AmbientLight": "0,0,0,0",
                "Oxygen": fmt(abs(w*h)), "IsWetRoom": "False", "AvoidStaying": "False",
                "DisallowedUpgrades": "", "SpriteDepth": "0.001", "Scale": "1", "HiddenInGame": "False",
            })
        elif tag == "Gap":
            w, h = float(op.get("w", 32)), float(op.get("h", 128))
            e = ET.Element("Gap", {
                "ID": eid, "horizontal": str(op.get("horizontal", True)).lower(),
                "HiddenInGame": "false", "IsDisabled": "false", "Layer": "",
                "rect": f"{fmt(x-w/2)},{fmt(y+h/2)},{fmt(w)},{fmt(h)}",
            })
        elif tag == "WayPoint":
            e = ET.Element("WayPoint", {
                "ID": eid, "x": fmt(x), "y": fmt(y), "spawn": str(op.get("spawn", "Path")),
                "IsDisabled": "false", "Layer": "",
            })
        else:
            raise ValueError(f"unsupported create tag: {tag}")
        for k, v in op.get("attrs", {}).items():
            e.set(str(k), str(v))
        parent.append(e)
        return {"op": kind, "id": eid, "tag": tag, "bounds": entity_bounds(root, scope, e)}

    if kind in ("link_waypoints", "unlink_waypoints"):
        a = select(parent, op["a"])[0]
        b = select(parent, op["b"])[0]
        if a.tag != "WayPoint" or b.tag != "WayPoint":
            raise ValueError("waypoint link operations require WayPoint selectors")
        aid, bid = a.attrib.get("ID", ""), b.attrib.get("ID", "")
        if not aid or not bid or aid == bid:
            raise ValueError("invalid waypoint IDs")
        affected_before += [entity_bounds(root, scope, a), entity_bounds(root, scope, b)]
        al, bl = waypoint_links(a), waypoint_links(b)
        if kind == "link_waypoints":
            if bid not in al: al.append(bid)
            if aid not in bl: bl.append(aid)
        else:
            al = [x for x in al if x != bid]
            bl = [x for x in bl if x != aid]
        rewrite_waypoint_links(a, al)
        rewrite_waypoint_links(b, bl)
        affected_after += [entity_bounds(root, scope, a), entity_bounds(root, scope, b)]
        return {"op": kind, "a": aid, "b": bid, "bounds": union_bounds(affected_before + affected_after)}

    if kind == "connect_wire":
        src_item = select(parent, op["source"]["item"])[0]
        dst_item = select(parent, op["target"]["item"])[0]
        if src_item.tag != "Item" or dst_item.tag != "Item":
            raise ValueError("wire endpoints must be Items")
        src_name = str(op["source"]["connection"])
        dst_name = str(op["target"]["connection"])
        def conn(item, name):
            cp = item.find("ConnectionPanel")
            if cp is None:
                return None
            return next((c for c in list(cp) if c.attrib.get("name") == name), None)
        sc, dc = conn(src_item, src_name), conn(dst_item, dst_name)
        if sc is None or dc is None:
            raise ValueError("connection name not found")
        if src_item is dst_item and src_name == dst_name:
            raise ValueError("cannot wire a connection to itself")
        sw = {lk.attrib.get("w", "") for lk in sc.findall("link")}
        dw = {lk.attrib.get("w", "") for lk in dc.findall("link")}
        if sw & dw:
            raise ValueError("endpoints already directly connected")
        ident = str(op.get("identifier", "redwire"))
        template = next((e for e in list(parent) if e.tag == "Item" and e.attrib.get("identifier") == ident and e.find("Wire") is not None), None)
        if template is None:
            raise ValueError(f"no existing {ident} wire template in this scope; headless mode refuses to synthesize component save-state")
        wire = copy.deepcopy(template)
        wid = str(next_scope_id(parent))
        wire.set("ID", wid)
        for key in list(wire.attrib):
            if key in ("linked", "contained", "gap", "ladders") or key.lower().startswith("linkedto"):
                wire.attrib.pop(key, None)
        sx, sy = item_center(src_item)
        tx, ty = item_center(dst_item)
        _, _, ww, wh = qyz_editor._parse_rect(wire.attrib.get("rect", "0,0,42,16"))
        wire.set("rect", ",".join(map(fmt, (sx - ww/2, sy + wh/2, ww, wh))))
        wn = wire.find("Wire")
        if wn is None:
            raise ValueError("wire template has no Wire component")
        wn.set("nodes", orthogonal_nodes(sx, sy, tx, ty, float(op.get("grid", 8))))
        ET.SubElement(sc, "link", {"w": wid, "i": "0"})
        ET.SubElement(dc, "link", {"w": wid, "i": "1"})
        parent.append(wire)
        return {"op": kind, "wire_id": wid, "bounds": union_bounds([entity_bounds(root, scope, src_item), entity_bounds(root, scope, dst_item)])}

    raise ValueError(f"unknown operation: {kind}")


def content_db(root: ET.Element) -> tuple[qyz_render.PrefabDB, list[pathlib.Path], list[str]]:
    dirs, missing = qyz_editor.discover_required_mod_dirs(root)
    return qyz_render.PrefabDB(dirs), dirs, missing


def render_bundle(root: ET.Element, out_dir: pathlib.Path, db: qyz_render.PrefabDB, width: int = 3000) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    sub = out_dir / "ship.sub"
    qyz_editor._write_sub(sub, root)
    renderer = qyz_render.SubRenderer(db)
    normal = out_dir / "normal.jpg"
    overlay = out_dir / "overlay.jpg"
    meta_normal = renderer.render(str(sub), str(normal), max_width=width)
    meta_overlay = renderer.render(str(sub), str(overlay), max_width=width, overlays=["hulls", "gaps", "waypoints", "wires", "hidden"])
    return {"normal": str(normal), "overlay": str(overlay), "meta": meta_normal, "overlay_meta": meta_overlay}


def structural_snapshot(root: ET.Element) -> dict:
    tags = Counter(e.tag for e in root.iter())
    ids = Counter(e.attrib.get("identifier", "") for e in root.iter("Item") if e.attrib.get("identifier"))
    structs = Counter(e.attrib.get("identifier", "") for e in root.iter("Structure") if e.attrib.get("identifier"))
    return {
        "tags": dict(sorted(tags.items())),
        "top_items": ids.most_common(20),
        "top_structures": structs.most_common(20),
        "root_entities": len(direct_entities(root)),
    }


def render_crop(img_path: pathlib.Path, meta: dict, world_bounds: tuple[float, float, float, float], pad_px: int = 90) -> Image.Image:
    img = Image.open(img_path).convert("RGB")
    minx, miny, maxx, maxy = meta["world_bounds"]
    scale = float(meta["scale"])
    margin = qyz_render.SubRenderer.__dict__.get("MARGIN", 120)
    # qyz_render uses a local default margin=120.
    margin = 120
    x1, y1, x2, y2 = world_bounds
    px1 = margin + (x1 - minx) * scale
    px2 = margin + (x2 - minx) * scale
    py1 = margin + (maxy - y2) * scale
    py2 = margin + (maxy - y1) * scale
    left = max(0, int(min(px1, px2) - pad_px))
    right = min(img.width, int(max(px1, px2) + pad_px))
    top = max(0, int(min(py1, py2) - pad_px))
    bottom = min(img.height, int(max(py1, py2) + pad_px))
    if right <= left or bottom <= top:
        return img
    return img.crop((left, top, right, bottom))


def labeled(im: Image.Image, label: str) -> Image.Image:
    im = im.copy()
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, min(im.width, 360), 34), fill=(0, 0, 0))
    d.text((10, 9), label, fill=(255, 255, 255))
    return im


def compose_pair(a: Image.Image, b: Image.Image, out: pathlib.Path, labels=("accepted", "candidate")) -> None:
    h = max(a.height, b.height)
    target_w = max(a.width, b.width)
    def fit(im):
        if im.width == target_w:
            return im
        scale = target_w / im.width
        return im.resize((target_w, max(1, int(im.height * scale))), Image.Resampling.LANCZOS)
    a2, b2 = fit(a), fit(b)
    h = max(a2.height, b2.height)
    canvas = Image.new("RGB", (target_w * 2, h), (12, 12, 12))
    canvas.paste(labeled(a2, labels[0]), (0, 0))
    canvas.paste(labeled(b2, labels[1]), (target_w, 0))
    canvas.save(out, quality=94)


def image_delta(a_path: pathlib.Path, b_path: pathlib.Path) -> dict:
    a = Image.open(a_path).convert("RGB")
    b = Image.open(b_path).convert("RGB")
    if a.size != b.size:
        b = b.resize(a.size, Image.Resampling.BILINEAR)
    diff = ImageChops.difference(a, b)
    stat = ImageStat.Stat(diff)
    mean = sum(stat.mean) / 3
    bbox = diff.getbbox()
    changed_fraction = 0.0
    if bbox:
        x1, y1, x2, y2 = bbox
        changed_fraction = ((x2-x1)*(y2-y1)) / max(1, a.width*a.height)
    return {"mean_abs_rgb_delta": round(mean, 4), "changed_bbox_fraction": round(changed_fraction, 6)}


def make_review(
    accepted_dir: pathlib.Path,
    cand_dir: pathlib.Path,
    cand_report: dict,
) -> dict:
    accepted_report = load_json(accepted_dir / "report.json")
    a_normal = pathlib.Path(accepted_report["render"]["normal"])
    c_normal = pathlib.Path(cand_report["render"]["normal"])
    review = cand_dir / "review_full.jpg"
    compose_pair(Image.open(a_normal).convert("RGB"), Image.open(c_normal).convert("RGB"), review)

    focus = None
    wb = cand_report.get("changed_world_bounds")
    if wb:
        wb_t = tuple(float(x) for x in wb)
        a_crop = render_crop(a_normal, accepted_report["render"]["meta"], wb_t)
        c_crop = render_crop(c_normal, cand_report["render"]["meta"], wb_t)
        focus = cand_dir / "review_focus.jpg"
        compose_pair(a_crop, c_crop, focus, ("accepted focus", "candidate focus"))
    return {
        "full": str(review),
        "focus": str(focus) if focus else None,
        "pixel_delta": image_delta(a_normal, c_normal),
    }


def prepare_report(root: ET.Element, db: qyz_render.PrefabDB, missing_packages: list[str], ops_result: list[dict], render: dict) -> dict:
    qyz_editor._normalize_for_save(root)
    gate = qyz_editor.validate_root(root, db)
    if missing_packages:
        gate["errors"].append("required content package(s) not found locally: " + ", ".join(missing_packages))
        gate["pass"] = False
    bounds = union_bounds([tuple(x["bounds"]) if x.get("bounds") else None for x in ops_result])
    return {
        "created_at": now_stamp(),
        "gate": gate,
        "operations": ops_result,
        "changed_world_bounds": list(bounds) if bounds else None,
        "snapshot": structural_snapshot(root),
        "render": render,
    }


def init_session(source: pathlib.Path, name: str) -> dict:
    sd = session_dir(name)
    if sd.exists():
        raise FileExistsError(f"session already exists: {sd}")
    root = qyz_editor._load_root(source)
    db, dirs, missing = content_db(root)
    qyz_editor._normalize_for_save(root)
    gate = qyz_editor.validate_root(root, db)
    if missing:
        gate["errors"].append("required content package(s) not found locally: " + ", ".join(missing))
        gate["pass"] = False
    if not gate["pass"]:
        raise RuntimeError("baseline gate failed: " + json.dumps(gate["errors"], ensure_ascii=False))

    rev = "r0000"
    rd = revision_dir(name, rev)
    render = render_bundle(root, rd, db)
    report = {
        "created_at": now_stamp(),
        "source": str(source),
        "gate": gate,
        "operations": [],
        "changed_world_bounds": None,
        "snapshot": structural_snapshot(root),
        "render": render,
        "required_mod_dirs": [str(p) for p in dirs],
    }
    save_json(rd / "report.json", report)
    state = {
        "session": name,
        "source": str(source),
        "created_at": now_stamp(),
        "accepted_revision": rev,
        "next_revision": 1,
        "next_candidate": 1,
        "candidates": {},
        "history": [{"event": "init", "revision": rev, "at": now_stamp()}],
    }
    save_state(name, state)
    return {"session": name, "revision": rev, "dir": str(sd), "gate": gate, "render": render}


def build_candidate(name: str, ops: list[dict], label: str | None = None) -> dict:
    state = load_state(name)
    accepted = state["accepted_revision"]
    ar = revision_dir(name, accepted)
    root = qyz_editor._load_root(ar / "ship.sub")
    db, dirs, missing = content_db(root)

    ops_result = []
    for op in ops:
        result = apply_operation(root, db, op)
        if result.get("bounds") is not None:
            result["bounds"] = list(result["bounds"])
        ops_result.append(result)

    qyz_editor._normalize_for_save(root)
    cand = f"c{state['next_candidate']:04d}"
    state["next_candidate"] += 1
    cd = candidate_dir(name, cand)
    render = render_bundle(root, cd, db)
    report = prepare_report(root, db, missing, ops_result, render)
    report.update({
        "candidate": cand,
        "label": label or cand,
        "base_revision": accepted,
        "required_mod_dirs": [str(p) for p in dirs],
    })
    save_json(cd / "report.json", report)
    review = make_review(ar, cd, report)
    report["review"] = review
    save_json(cd / "report.json", report)

    state["candidates"][cand] = {
        "label": report["label"],
        "base_revision": accepted,
        "status": "pending",
        "dir": str(cd),
        "gate_pass": bool(report["gate"]["pass"]),
        "review": review,
        "created_at": now_stamp(),
    }
    state["history"].append({"event": "candidate", "candidate": cand, "base": accepted, "at": now_stamp()})
    save_state(name, state)
    return report


def accept_candidate(name: str, cand: str) -> dict:
    state = load_state(name)
    info = state["candidates"].get(cand)
    if not info:
        raise ValueError(f"candidate not found: {cand}")
    if info["status"] != "pending":
        raise ValueError(f"candidate status is {info['status']}")
    cd = candidate_dir(name, cand)
    report = load_json(cd / "report.json")
    if not report["gate"]["pass"]:
        raise RuntimeError("cannot accept candidate with failing gate")

    rev = f"r{state['next_revision']:04d}"
    state["next_revision"] += 1
    rd = revision_dir(name, rev)
    rd.mkdir(parents=True, exist_ok=True)
    for fn in ("ship.sub", "normal.jpg", "overlay.jpg"):
        shutil.copy2(cd / fn, rd / fn)
    accepted_report = copy.deepcopy(report)
    accepted_report["revision"] = rev
    accepted_report["accepted_from_candidate"] = cand
    accepted_report["render"]["normal"] = str(rd / "normal.jpg")
    accepted_report["render"]["overlay"] = str(rd / "overlay.jpg")
    save_json(rd / "report.json", accepted_report)

    old_rev = state["accepted_revision"]
    state["accepted_revision"] = rev
    info["status"] = "accepted"
    info["accepted_revision"] = rev
    for k, other in state["candidates"].items():
        if k != cand and other["status"] == "pending" and other["base_revision"] == old_rev:
            other["status"] = "superseded"
    state["history"].append({"event": "accept", "candidate": cand, "revision": rev, "from": old_rev, "at": now_stamp()})
    save_state(name, state)
    return {"accepted": cand, "revision": rev, "dir": str(rd), "report": accepted_report}


def reject_candidate(name: str, cand: str, reason: str = "") -> dict:
    state = load_state(name)
    info = state["candidates"].get(cand)
    if not info:
        raise ValueError(f"candidate not found: {cand}")
    info["status"] = "rejected"
    info["reason"] = reason
    state["history"].append({"event": "reject", "candidate": cand, "reason": reason, "at": now_stamp()})
    save_state(name, state)
    return {"candidate": cand, "status": "rejected", "reason": reason}


def rollback(name: str, rev: str) -> dict:
    state = load_state(name)
    rd = revision_dir(name, rev)
    if not rd.exists():
        raise ValueError(f"revision not found: {rev}")
    prev = state["accepted_revision"]
    state["accepted_revision"] = rev
    state["history"].append({"event": "rollback", "from": prev, "to": rev, "at": now_stamp()})
    save_state(name, state)
    return {"from": prev, "to": rev}


def status(name: str) -> dict:
    state = load_state(name)
    rev = state["accepted_revision"]
    report = load_json(revision_dir(name, rev) / "report.json")
    pending = {k: v for k, v in state["candidates"].items() if v["status"] == "pending"}
    receipts = report.get("receipts", {})
    required_receipts = ("dedicated_server_load", "campaign_reload", "g6_campaign_transition", "vital_bilge_runtime", "weapon_runtime", "damage_control_failover", "owner_visual_review")
    export_ready = bool(
        report["gate"].get("pass")
        and all(receipts.get(kind, {}).get("pass", False) for kind in required_receipts)
    )
    return {
        "session": name,
        "source": state["source"],
        "accepted_revision": rev,
        "accepted_report": str(revision_dir(name, rev) / "report.json"),
        "accepted_normal": report["render"]["normal"],
        "accepted_overlay": report["render"]["overlay"],
        "gate": report["gate"],
        "runtime_receipts": receipts,
        "export_ready": export_ready,
        "pending_candidates": pending,
        "history_tail": state["history"][-10:],
    }


def refresh_revision(name: str, revision: str | None = None) -> dict:
    state = load_state(name)
    rev = revision or state["accepted_revision"]
    rd = revision_dir(name, rev)
    if not rd.exists():
        raise ValueError(f"revision not found: {rev}")
    root = qyz_editor._load_root(rd / "ship.sub")
    db, dirs, missing = content_db(root)
    qyz_editor._normalize_for_save(root)
    gate = qyz_editor.validate_root(root, db)
    if missing:
        gate["errors"].append("required content package(s) not found locally: " + ", ".join(missing))
        gate["pass"] = False
    render = render_bundle(root, rd, db)
    old = load_json(rd / "report.json") if (rd / "report.json").exists() else {}
    old["gate"] = gate
    old["render"] = render
    old["snapshot"] = structural_snapshot(root)
    old["required_mod_dirs"] = [str(p) for p in dirs]
    old["refreshed_at"] = now_stamp()
    save_json(rd / "report.json", old)
    state["history"].append({"event":"refresh","revision":rev,"at":now_stamp()})
    save_state(name, state)
    return {"session":name,"revision":rev,"gate":gate,"render":render}


def attach_receipt(name: str, revision: str, kind: str, report_path: pathlib.Path) -> dict:
    state = load_state(name)
    rd = revision_dir(name, revision)
    if not rd.exists():
        raise ValueError(f"revision not found: {revision}")
    external = load_json(report_path)
    report_file = rd / "report.json"
    report = load_json(report_file)
    receipts = report.setdefault("receipts", {})
    receipts[kind] = {
        "path": str(report_path.resolve()),
        "pass": bool(external.get("pass", False)),
        "recorded_at": now_stamp(),
        "summary": {
            k: external.get(k)
            for k in ("server_started", "selection_confirmed", "round_started", "hard_errors")
            if k in external
        },
    }
    save_json(report_file, report)
    state["history"].append({
        "event": "receipt",
        "revision": revision,
        "kind": kind,
        "pass": bool(external.get("pass", False)),
        "path": str(report_path.resolve()),
        "at": now_stamp(),
    })
    save_state(name, state)
    return {"revision": revision, "kind": kind, "receipt": receipts[kind]}


def export_session(name: str, output: pathlib.Path) -> dict:
    state = load_state(name)
    rev = state["accepted_revision"]
    rd = revision_dir(name, rev)
    root = qyz_editor._load_root(rd / "ship.sub")
    db, dirs, missing = content_db(root)
    qyz_editor._normalize_for_save(root)
    gate = qyz_editor.validate_root(root, db)
    if missing:
        gate["errors"].append("required content package(s) not found locally: " + ", ".join(missing))
        gate["pass"] = False
    if not gate["pass"]:
        raise RuntimeError("export blocked by gate: " + json.dumps(gate["errors"], ensure_ascii=False))

    revision_report = load_json(rd / "report.json")
    receipts = revision_report.get("receipts", {})
    required_receipts = ("dedicated_server_load", "campaign_reload", "g6_campaign_transition", "vital_bilge_runtime", "weapon_runtime", "damage_control_failover", "owner_visual_review")
    missing_receipts = [
        kind for kind in required_receipts
        if not receipts.get(kind, {}).get("pass", False)
    ]
    if missing_receipts:
        raise RuntimeError(
            "export blocked by missing/non-PASS runtime receipt(s): "
            + ", ".join(missing_receipts)
        )

    export_checkval = assign_stable_checkval(root)
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    backup = None
    if output.exists():
        backup = output.with_suffix(output.suffix + ".qyzbak")
        shutil.copy2(output, backup)
    qyz_editor._write_sub(output, root)
    state["history"].append({
        "event": "export", "revision": rev, "output": str(output),
        "backup": str(backup) if backup else None, "at": now_stamp()
    })
    save_state(name, state)
    return {
        "session": name,
        "revision": rev,
        "output": str(output),
        "backup": str(backup) if backup else None,
        "gate": gate,
        "checkval": export_checkval,
    }


def load_ops(args) -> list[dict]:
    if getattr(args, "ops_file", None):
        data = load_json(pathlib.Path(args.ops_file))
    elif getattr(args, "ops", None):
        data = json.loads(args.ops)
    else:
        raise ValueError("one of --ops or --ops-file is required")
    if isinstance(data, dict) and "ops" in data:
        data = data["ops"]
    if not isinstance(data, list):
        raise ValueError("ops must be a JSON list")
    return data


def main() -> int:
    ap = argparse.ArgumentParser(description="Headless self-iteration control plane for QYZ Sub Editor")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init")
    p.add_argument("source")
    p.add_argument("--session", required=True)

    p = sub.add_parser("status")
    p.add_argument("--session", required=True)

    p = sub.add_parser("candidate")
    p.add_argument("--session", required=True)
    p.add_argument("--label", default="")
    p.add_argument("--ops")
    p.add_argument("--ops-file")

    p = sub.add_parser("batch")
    p.add_argument("--session", required=True)
    p.add_argument("--spec", required=True, help="JSON: [{label,ops}, ...]")

    p = sub.add_parser("accept")
    p.add_argument("--session", required=True)
    p.add_argument("candidate")

    p = sub.add_parser("reject")
    p.add_argument("--session", required=True)
    p.add_argument("candidate")
    p.add_argument("--reason", default="")

    p = sub.add_parser("rollback")
    p.add_argument("--session", required=True)
    p.add_argument("revision")

    p = sub.add_parser("refresh")
    p.add_argument("--session", required=True)
    p.add_argument("--revision")

    p = sub.add_parser("export")
    p.add_argument("--session", required=True)
    p.add_argument("--out", required=True)

    p = sub.add_parser("receipt")
    p.add_argument("--session", required=True)
    p.add_argument("--revision", required=True)
    p.add_argument("--kind", required=True)
    p.add_argument("--report", required=True)

    args = ap.parse_args()
    if args.cmd == "init":
        out = init_session(pathlib.Path(args.source), args.session)
    elif args.cmd == "status":
        out = status(args.session)
    elif args.cmd == "candidate":
        out = build_candidate(args.session, load_ops(args), args.label or None)
    elif args.cmd == "batch":
        specs = load_json(pathlib.Path(args.spec))
        out = {"candidates": [build_candidate(args.session, x["ops"], x.get("label")) for x in specs]}
    elif args.cmd == "accept":
        out = accept_candidate(args.session, args.candidate)
    elif args.cmd == "reject":
        out = reject_candidate(args.session, args.candidate, args.reason)
    elif args.cmd == "rollback":
        out = rollback(args.session, args.revision)
    elif args.cmd == "refresh":
        out = refresh_revision(args.session, args.revision)
    elif args.cmd == "export":
        out = export_session(args.session, pathlib.Path(args.out))
    elif args.cmd == "receipt":
        out = attach_receipt(args.session, args.revision, args.kind, pathlib.Path(args.report))
    else:
        raise AssertionError(args.cmd)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

