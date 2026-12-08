# Fleet + Military G5/G7 evidence archive

This archive preserves already-successful exact-profile receipts from the long-lived
`integration/fleet-military-continuation-2026-12-08` route without re-running them merely to
populate current `main`.

Historical evidence source commit:

`b33655f6854f71afc29100004baea5e8c983195a`

## Exact profile

`projects/fleet_military_2026-12-08/profiles/QYZ_FLEET_MILITARY_G5G6_V1.xml`

Profile SHA-256:

`2b1e395eeccf61638564f79572b332779b339720904d068d1bf84e9dd0d3ec8f`

Windows DedicatedServer SHA-256:

`0c202901fe846118fbf724e886a78119f6d1618ad71528b8ab2d20ff9c3c312b`

## G5 receipt

Authoritative result:

`projects/fleet_military_2026-12-08/g5_campaign_v1/RESULT.json`

The exact D-15 + military MAIN profile:
- selected D-15;
- created a campaign and reached a real round;
- wrote `qyz-fm-g5.save`;
- save SHA-256: `F43E3B357C8BFAF6115D604A81F3B6D195CC38DCE090AE9D523D5BAA0B76AAED`;
- a second independent DedicatedServer process reopened the same campaign;
- campaign/current-location metadata survived reload;
- no material hard errors were recorded.

Current G5 states are maintained separately in `docs/governance/GLOBAL_MOD_REGISTRY.csv`.

## G7 receipt

Authoritative result:

`projects/fleet_military_2026-12-08/g3_runtime_v1/G7_RESULT.json`

The same exact profile completed four real round lifecycle cycles. Each cycle reached
`Round started`, each end command was observed, and the receipt contains CPU/RSS/thread/handle
measurements with zero material hard errors. This is lifecycle evidence; it is not by itself a
memory-leak proof or long-duration client FPS proof.

Current G7 states are maintained separately in the global registry.

## Reproduction sources

Preserved probes:
- `scripts/probe_fleet_military_campaign_create.py`
- `scripts/probe_fleet_military_campaign_reload.py`
- `scripts/probe_fleet_military_g7_lifecycle.py`

The historical workflow definitions remain available at source commit
`b33655f6854f71afc29100004baea5e8c983195a`:
- `.github/workflows/fleet_military_g5_campaign_v1.yml`
- `.github/workflows/fleet_military_g3_runtime_v1.yml`

They are intentionally not copied as active push-triggered workflows here. Re-run only when the
profile/payload identity changes or a gate explicitly requires fresh evidence.

## Boundaries

This archive does not close military G3 semantics, G6 station transition, graphical client gates,
or exact final G8 for the military stack. It does not mutate Steam or the user's live game config.
