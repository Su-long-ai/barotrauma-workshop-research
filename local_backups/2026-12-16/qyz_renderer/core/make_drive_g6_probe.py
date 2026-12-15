from pathlib import Path
src=Path(r"D:\cpod\qyz_renderer\probe_r0008_g6_canonical_windows.py")
dst=Path(r"D:\cpod\qyz_renderer\probe_r0012_drive_canonical_windows.py")
s=src.read_text(encoding="utf-8")
needle='''        if travel_client.get("ingame") != 1:
            raise RuntimeError(f"fake client not in A->B travel: {travel_client}")

        # The travel-level production updater only progresses at the end when an
'''
insert='''        if travel_client.get("ingame") != 1:
            raise RuntimeError(f"fake client not in A->B travel: {travel_client}")

        # Real drive acceptance: exercise the same Steering.ReceiveSignal -> Steering.Update
        # -> velocity_x/y_out -> relay/circuit -> Engine/Pump path used by a player helm,
        # then require actual main-sub physics displacement in the free travel level.
        drive_mark = sv.mark()
        sv.send("qyzdrivestatus", 1)
        sv.send("qyzdrive 100 0", 1)
        time.sleep(8)
        sv.send("qyzdrivestatus", 1)
        sv.send("qyzdrive 0 65", 1)
        time.sleep(5)
        sv.send("qyzdrivestatus", 1)
        sv.send("qyzdrive 0 0", 1)
        time.sleep(1)
        drive_window = clean(sv.since(drive_mark))[-40000:]
        status_matches = re.findall(
            r"\\[QYZ POWER\\] DRIVE_STATUS subPos=([-0-9.]+),([-0-9.]+) velocity=([-0-9.]+),([-0-9.]+).*?engines=(\\d+) ballast=(\\d+)",
            drive_window,
            re.I,
        )
        engine_forces = [
            float(x) for x in re.findall(r"\\[QYZ POWER\\] DRIVE_ENGINE .*? force=([-0-9.]+)", drive_window, re.I)
        ]
        ballast_targets = [
            float(x) for x in re.findall(r"\\[QYZ POWER\\] DRIVE_BALLAST .*? target=([-0-9.]+)", drive_window, re.I)
        ]
        if len(status_matches) < 3:
            raise RuntimeError(f"real drive status receipts missing: {drive_window[-12000:]}")
        b0 = tuple(float(x) for x in status_matches[0][:4])
        bx = tuple(float(x) for x in status_matches[1][:4])
        by = tuple(float(x) for x in status_matches[2][:4])
        horizontal_displacement = abs(bx[0] - b0[0])
        horizontal_velocity = abs(bx[2])
        vertical_control_change = abs(by[3] - bx[3])
        actual_engine_force = max((abs(x) for x in engine_forces), default=0.0)
        ballast_span = (
            max(ballast_targets) - min(ballast_targets)
            if ballast_targets else 0.0
        )
        drive_receipt = {
            "window": drive_window,
            "statuses": status_matches,
            "baseline": b0,
            "after_horizontal": bx,
            "after_vertical": by,
            "horizontal_displacement": horizontal_displacement,
            "horizontal_velocity": horizontal_velocity,
            "vertical_velocity_change": vertical_control_change,
            "max_engine_force": actual_engine_force,
            "ballast_target_span": ballast_span,
            "drive_set_seen": bool(re.search(r"\\[QYZ POWER\\] DRIVE_SET", drive_window, re.I)),
        }
        result["real_drive_receipt"] = drive_receipt
        if not drive_receipt["drive_set_seen"]:
            raise RuntimeError(f"qyzdrive did not reach primary helm: {drive_window[-12000:]}")
        if actual_engine_force < 1.0:
            raise RuntimeError(f"real drive produced no engine force: {drive_receipt}")
        if horizontal_displacement < 1.0 or horizontal_velocity < 0.01:
            raise RuntimeError(f"main submarine did not physically move under helm input: {drive_receipt}")
        if not ballast_targets:
            raise RuntimeError(f"real drive produced no ballast runtime receipts: {drive_receipt}")

        # The travel-level production updater only progresses at the end when an
'''
if needle not in s:
    raise SystemExit("insertion point not found")
s=s.replace(needle,insert,1)

needle2='''            "client_initial_ingame": in_game,
            "a": info_a,
'''
insert2='''            "client_initial_ingame": in_game,
            "real_drive_receipt": drive_receipt,
            "a": info_a,
'''
if needle2 not in s:
    raise SystemExit("result insert point not found")
s=s.replace(needle2,insert2,1)

dst.write_text(s,encoding="utf-8")
print(dst)
