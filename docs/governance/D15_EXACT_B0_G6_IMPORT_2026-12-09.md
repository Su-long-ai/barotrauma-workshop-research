# D-15 exact-B0 G6 import — 2026-12-09

This is an evidence migration only. The successful runtime is **not rerun** here.

## Identity

- Candidate: `3116931023` — **[LRSS] D-15歼星舰**
- Release role: `B0_ACTIVE`
- Workflow branch: `governance/g6-b0-d15-run-2026-12-09`
- Workflow head: `7fa33f21e6873dfe5026d27211684ccba2af445b`
- GitHub Actions run: `48137718096` — **SUCCESS**
- Exact B0 source commit: `60890d66644d370dc6e7962201cbc01f460b893e`
- Exact B0 profile SHA-256: `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`
- Enabled production packages: **21**
- Public payload is checked against the canonical B0 payload lock before the probe.

## Why SUCCESS is sufficient for G6 PASS_PROFILE

The workflow is fail-closed:

1. it materializes the exact 21-package B0 profile and rejects profile/count drift;
2. it requires canonical public-payload `MATCH`;
3. it runs `probe_station_transition_g6.py` specifically with `--sub "[LRSS] D-15歼星舰"`;
4. phase 1 requires a real A→B travel round, live connected client character, production transition signal and saved `currentlocation` advancement;
5. phase 2 starts a separate server process, requires the B save to reload at the expected location, then requires a real B→C round and a second saved-location advancement;
6. hard errors or any probe exception fail the run;
7. final aggregation exits nonzero unless the exact-profile identity, payload match and D-15 probe `pass` are all true.

The controlled `teleportsub endoutpost` command is used only to accelerate traversal after the production travel round has started; it is not the accepted transition signal. The saved campaign location changes are authoritative.

## Canonical registry change

- `G6_StationTransition`: `PENDING` → `PASS_PROFILE`
- No other D-15 G0–G8 or ClientGate field is promoted.
- Mandatory graphical `ClientGate` remains `PENDING`.
- B0 remains exactly **23 subscribed / 21 enabled**.
