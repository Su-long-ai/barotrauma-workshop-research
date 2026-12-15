from pathlib import Path

p=Path(r"D:\cpod\qyz_renderer\qyz_editor.py")
s=p.read_text(encoding="utf-8")
needle='''        # Only flag an empty power_in when the resolved prefab actually declares
'''
insert='''        # Drive-control closure: there must be one unambiguous default primary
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

'''
if "Drive-control closure:" not in s:
    if needle not in s:
        raise SystemExit("insert point not found")
    s=s.replace(needle,insert+needle,1)
p.write_text(s,encoding="utf-8")
print("patched drive-control gate")
