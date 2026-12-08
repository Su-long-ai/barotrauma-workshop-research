# Fleet + Military G5 evidence integration — 2026-12-09

## Scope

This integration preserves the already-passing D-15 + military MAIN campaign-persistence receipt from the long-lived fleet/military route without merging its stale copy of the global registry and without rerunning the expensive G5 workflow merely to repopulate main.

Imported exact profile:
`projects/fleet_military_2026-12-08/profiles/QYZ_FLEET_MILITARY_G5G6_V1.xml`

Profile SHA-256:
`2b1e395eeccf61638564f79572b332779b339720904d068d1bf84e9dd0d3ec8f`

Server executable SHA-256:
`0c202901fe846118fbf724e886a78119f6d1618ad71528b8ab2d20ff9c3c312b`

## Proven receipt

The preserved workflow/result proves, for the recorded exact profile:

- D-15 selection was confirmed;
- a multiplayer campaign was created;
- a real initial round started;
- the campaign wrote `qyz-fm-g5.save`;
- save SHA-256 was `F43E3B357C8BFAF6115D604A81F3B6D195CC38DCE090AE9D523D5BAA0B76AAED`;
- a second independent DedicatedServer process reopened the same campaign;
- current-location/campaign metadata survived reload;
- no material hard errors were recorded.

Authoritative receipt:
`projects/fleet_military_2026-12-08/g5_campaign_v1/RESULT.json`

## Registry update

G5 is now `PASS_PROFILE` for the exact D-15 + military MAIN composition for:

- Enhanced Armaments — 2764968387
- S.A.F.S — 3341377109
- AdvancedArmor — 2964069479
- Ssparky's Gunnery — 2895083880
- Ammo Storage — 3732248096
- [LRSS] D-15歼星舰 — 3116931023

This does not promote G3 item/economy semantics, G6 station transitions, G7 lifecycle, client ergonomics/visuals/FPS, or final exact G8.

## Reproducibility

The exact Windows workflow and the two PTY probes are retained:

- `.github/workflows/fleet_military_g5_campaign_v1.yml`
- `scripts/probe_fleet_military_campaign_create.py`
- `scripts/probe_fleet_military_campaign_reload.py`

The workflow remains manually runnable after merge. Its historical support packages are materialized from the pinned route branch and all Workshop roots are hashed in the receipt.

## Non-actions

- no Steam collection mutation;
- no live local game configuration mutation;
- no stale route registry overwrite;
- no duplicate G5 rerun performed for this import.
