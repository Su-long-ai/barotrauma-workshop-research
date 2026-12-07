# QOL / UI / campaign-convenience route — live state

Authority baseline: `latest-unrestricted-cn-2026-12-07` @ `22a6604ce6b97f2c7fc4f041d540a08f8030d233`.

Current cross-route evidence is additionally read from `integration/cloud-continuation-2026-12-08` and `compat/global-adversarial-2026-12-08`; those branches are evidence sources, not wholesale merge targets.

This route deliberately ignores the historical `data/candidate_refresh_2026-12-06/LOAD_ORDER_V2.csv` and does not depend on the never-committed `OPTIONAL_QOL_V2.csv`.

## Inherited accepted baseline

- Target: Barotrauma 1.15.34.1, Windows client, Simplified-Chinese-first.
- NEUTRAL V4 remains the accepted integration baseline.
- BetterHealthUI V4 is inherited as **CLIENT PASS**; do not restart validation from zero:
  - 17/17 Workshop items;
  - medical UI + settings UI + Chinese checked;
  - save reload + full restart passed;
  - 0 material Package/C# compile/unhandled/fatal errors.
- BetterFabricatorUI 2811300302 is already in NEUTRAL V4 and inherits the accepted Neutral client campaign smoke.
- Improved Quick Interactions 3702794488 remains **HOLD** because its embedded IgnoresAccessChecksToAttribute polluted later LuaCs C# compilations.

## Current package-level evidence

Integration QOL static run **47880156461 PASS** downloaded all five current Workshop payloads with SteamCMD and parsed them with 0 XML parse errors:

| ID | Package | Current payload | Static structure |
|---|---|---|---|
| 3231293294 | BetterHealthUI Rework | 2.3.0.2 / game 1.15.34.1 | 21 files, 3 DLLs, 0 definitions/overrides |
| 3638836658 | BetterHealthUI CN | 1.0.3 / game 1.11.5.0 | 4 files, 0 DLLs, 0 definitions/overrides, Simplified Chinese present |
| 3847124130 | ConditionBars Fixed | 1.1 / game 1.15.33.2 | 7 files, no DLL, one Harmony textual surface, 0 definitions/overrides, English text |
| 3715230190 | Crew Health Display | 3.1.0 / game 1.15.33.2 | 7 files, 3 DLLs, 0 definitions/overrides |
| 2811300302 | BetterFabricatorUI | 1.4.6 / game 1.15.33.2 | 16 files, 4 DLLs, 0 definitions/overrides, native Simplified/Traditional Chinese |

This removes the earlier package-acquisition uncertainty. Remaining gates for ConditionBars Fixed and Crew Health Display are client/plugin behavior, hard-coded visible text/current Chinese closure, hotkeys, HUD overlap, performance and restart/save behavior.

## Active QOL gates

1. **3847124130 — ConditionBarsForInteractionLabels (Fixed)**
   - replacement for broken original 3471496395; never enable both.
   - current Workshop requires LuaCsForBarotrauma and marks it client-side QOL.
   - uploader says the fork changes the comparison needed by the new game version.
   - current actual package static audit is clean at XML/content-definition level.
   - Workshop comments contain both successful current/DLC reports and a fabricator-crash report; keep isolated until client acceptance.
2. **3715230190 — Crew Health Display / 船员血量显示**
   - actual current payload: 3.1.0, 7 files, 3 DLLs, zero XML definitions/overrides.
   - client C#; Lua/C# support required.
   - Workshop UI is bilingual; Alt+U toggles the panel; settings control size/position and healthy-crew hiding.
   - package scanner found no declared XML language pack, so hard-coded/decompiled visible-text review is still required.
3. **2811300302 — BetterFabricatorUI**
   - MAIN baseline.
   - upstream 1.4.6 source audited: client-only IBarotraumaPlugin + Harmony patches on Fabricator GUI/filter methods; no Lua.
   - built-in Simplified/Traditional Chinese and pinyin search.
   - unload path removes injected UI/event references.
   - actual current package static audit confirms zero content definitions/overrides.

## Cross-route integration context

The integration branch is 54 commits ahead of the accepted V4 base and currently reports:
- global static/composition gate PASS;
- FULL/COMBAT/FLEET composed Windows dedicated startup PASS with 0 material errors;
- BetterHealthUI participates in FULL as an accepted source;
- QOL package static audit found the QOL lane structurally orthogonal to XML-heavy world/military/hostile routes.

This does **not** substitute client acceptance for the two new HUD candidates.

## Current classification

See `QOL_DECISIONS_V1.csv`.
- MAIN: accepted baseline / high confidence.
- OPTIONAL_VERIFIED: passed dedicated client acceptance but not forced into neutral.
- OPTIONAL_TEST: actual package evidence is good, but client/UI gate still open.
- HOLD: excluded from combined route.

## Current CI evidence

- QOL route profile/exclusion gate: run **47891217316 PASS**.
- Integration current-payload QOL static audit: run **47880156461 PASS**.
- Primary deep code/decompile audit is staged in `.github/workflows/qol_primary_deep_audit.yml`.

## Next successors

1. Deep-audit current ConditionBars Fixed source and Crew Health DLLs for patch targets, hotkeys, settings, visible literals and Update/Draw surfaces.
2. Run isolated client acceptance for ConditionBars Fixed and Crew Health Display when a Windows client runner/local machine is available; do not block cloud/static work on that.
3. Run combined BetterHealthUI + ConditionBars Fixed + Crew Health Display + BetterFabricatorUI only after isolated gates.
4. Expand actual-package static audit to high-value inventory/container/trade/status/campaign-convenience candidates.
