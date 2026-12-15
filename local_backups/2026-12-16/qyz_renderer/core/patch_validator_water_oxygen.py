from pathlib import Path

p = Path(r"D:\cpod\qyz_renderer\qyz_editor.py")
s = p.read_text(encoding="utf-8")

needle = "    # Mirror Gap.FindHulls' two probe points closely enough to catch gaps"
insert = '''    # Saved starting water is gameplay state, not just editor metadata. A hull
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

'''
if "overfilled_hulls = []" not in s:
    if needle not in s:
        raise SystemExit("water insert point not found")
    s = s.replace(needle, insert + needle, 1)

needle2 = '''        if multiply_covered_vents:
            warnings.append(f"manual Vent item(s) covered by multiple OxygenGenerators: {multiply_covered_vents[:12]}")
'''
insert2 = needle2 + '''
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
'''
if "asymmetric_oxygen_links = []" not in s:
    if needle2 not in s:
        raise SystemExit("oxygen insert point not found")
    s = s.replace(needle2, insert2, 1)

p.write_text(s, encoding="utf-8")
print("patched", p)
