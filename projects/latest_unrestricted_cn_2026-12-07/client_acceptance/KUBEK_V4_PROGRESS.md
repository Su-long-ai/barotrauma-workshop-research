# KUBEK V4 client acceptance — in progress

Status: **IN PROGRESS**

Checkpoint: 2026-12-07 14:26 +08:00.

## Current root drift

Workshop 3822006749 — Advanced AI - Smarter Bots (AI Mining Order) has advanced from the previously audited 3.5.0 line to:

- modversion: **3.5.2**
- gameversion: **1.15.34.1**
- current English text keys: **309**

The Workshop item was present in the Steam cache but was not subscribed/imported into Barotrauma's Installed cache on this Windows account. It has now been subscribed through the logged-in Steam client and imported successfully.

## Chinese closure updated for 3.5.2

Created:
- `local_support/QYZ_Kubek_CN_Full_3.5.2`
- `scripts/validate_kubek_full_cn_current.py`

The new package:
- carries forward the accepted 3.5.0 translations;
- removes 2 keys retired by the current root;
- adds 13 current 3.5.2 keys;
- remains pure text only.

Dynamic current-root validation:
- root keys: **309**
- Chinese keys: **309**
- missing: **0**
- extra: **0**
- placeholder errors: **0**
- code files in CN package: **0**
- result: **PASS**

Evidence:
- `kubek_cn_audit/KUBEK_CN_CURRENT_VALIDATION_V1.json`
- `kubek_cn_audit/KUBEK_CN_AUDIT_3.5.2_V1.json`
- `kubek_cn_audit/KUBEK_HARDCODED_UI_AUDIT_3.5.2_V1.json`

## Local activation

The authoritative KUBEK V4 profile now references `QYZ Kubek CN Full 3.5.2`.

Current Windows activation:
- Workshop items: **16/16**
- Local packages: **3**
- total regular packages: **19**
- missing Workshop items: **0**
- active Kubek local package: **QYZ Kubek CN Full 3.5.2**
- old 3.5.0 local package: not active

## Open client gate

The 3.5.2 root still contains hard-coded English fallback/UI literals in Lua. The heuristic count is lower than the prior audited build (89 current lines vs 113 prior), and many new literals are fallback strings that have localized TextManager/TextOf keys.

However `configGui.lua` still renders some page titles/tips directly from hard-coded literals. Therefore KUBEK is **not yet client-accepted**.

Next:
1. launch the exact 19-package KUBEK V4 route;
2. load the accepted campaign save and verify gameplay/movement/runtime;
3. open the Kubek Advanced AI settings UI;
4. record which hard-coded English strings are actually player-visible;
5. if needed, add only a hash-gated, string-only current-3.5.2 UI patch—no old replacement Lua logic;
6. restart/reload and collect material-error evidence;
7. promote to formal PASS/FAIL.
