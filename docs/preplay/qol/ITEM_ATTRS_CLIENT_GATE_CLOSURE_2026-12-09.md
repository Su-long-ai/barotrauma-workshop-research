# 3783463427 显示物品属性 — preserved Windows ClientGate closure — 2026-12-09

This is an evidence import, not a new runtime test and not a live configuration change.

## Exact payload identity

The accepted QOL Windows snapshot on `agent/qol-ui-campaign-2026-12-08` records Workshop **3783463427**:

- title/name: `显示物品属性-可显示详细信息`
- modversion: **1.2**
- declared gameversion: 1.13.4.0
- filelist SHA-256: `6a2994d0de0f7b64f696d181cf7ff3ed1d75f4d878b1ecbdb9694a660d84b2db`
- behavior SHA-256: `61137f1ae09dd48867c4b5f6a5fb63eee65ec8f0ce7030e5a4366929b31ebfdc`
- code SHA-256: `8ba2bea80ccd70e9934d472e97419ea53ac29c25d50af738120d6778eeaefa53`

Current main `docs/preplay/collection/B0-public-payload-lock.json` locks the B0 root to the same version **1.2** and the same filelist SHA-256 `6a2994d0...b2db`. This closes payload-drift ambiguity.

## Preserved Windows client authority

The same QOL branch records:

- `QOL_DECISIONS_V1.csv`: Decision=`MAIN`, EvidenceLevel=`INHERITED_NEUTRAL_CLIENT_PASS`, Chinese=`NATIVE_CN_EVIDENCE`, note=`already in Neutral V4`.
- `NEUTRAL_V4_CLIENT_ACCEPTANCE_V1.json`: Barotrauma **1.15.34.1** Windows client, Simplified Chinese, full clean NEUTRAL V4, 15/15 Workshop items present, main menu/new campaign/generation/playable round/movement/autosave/full restart/save reload/post-reload movement all PASS, Chinese visual smoke PASS, material runtime errors **0**.
- `ACTIVE_WORKSHOP_SNAPSHOT_WINDOWS_V2.json`: NEUTRAL explicitly includes Workshop 3783463427.

Because the accepted client profile and current B0 lock refer to the exact same Workshop payload, repeating the graphical acceptance would not add version/payload information.

## Decision

For Workshop 3783463427:

- `ClientGate: PENDING -> PASS_PROFILE`
- retain the historical `LEGACY_HEADER_RUNTIME_GATE` fact;
- retain existing G0/G1/G2/G7/G8 results;
- continue Workshop drift monitoring.

This does not infer any result for unrelated QOL candidates.
