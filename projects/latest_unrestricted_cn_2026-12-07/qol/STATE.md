# QOL / UI / campaign-convenience route — live state

Authority baseline: `latest-unrestricted-cn-2026-12-07` @ `22a6604ce6b97f2c7fc4f041d540a08f8030d233`.

This route deliberately ignores the historical `data/candidate_refresh_2026-12-06/LOAD_ORDER_V2.csv` and does not depend on the never-committed `OPTIONAL_QOL_V2.csv`.

## Inherited accepted baseline

- Barotrauma target: 1.15.34.1, Windows client, Simplified Chinese.
- NEUTRAL V4 is the integration baseline.
- BetterHealthUI V4 is inherited as **CLIENT PASS**; do not restart its validation from zero.
  - 17/17 Workshop items.
  - medical UI + settings UI + Chinese inspected.
  - save reload + full restart passed.
  - 0 material Package/C# compile/unhandled/fatal errors.
- BetterFabricatorUI 2811300302 is already in NEUTRAL V4 and therefore inherits the accepted Neutral client campaign smoke. Current Windows snapshot: mod 1.4.6, declared game 1.15.33.2.
- Improved Quick Interactions 3702794488 is **HOLD** and must stay absent from active QOL profiles because its embedded IgnoresAccessChecksToAttribute polluted later LuaCs C# compilations.

## Active QOL gates

1. 3847124130 — ConditionBarsForInteractionLabels (Fixed)
   - replacement for broken original 3471496395; never enable both.
   - current Workshop page requires LuaCsForBarotrauma and identifies it as client-side QOL.
   - uploader states the fixed fork changes the comparison needed for the new game version.
   - mixed Workshop reports exist (including one fabricator crash report), so this remains isolated until package/runtime evidence passes.
2. 3715230190 — Crew Health Display / 船员血量显示
   - client-side C#; Lua/C# support required.
   - built-in bilingual description; Alt+U toggle; configurable size/position and healthy-crew hiding.
   - isolated before stacking with BetterHealthUI/ConditionBars.
3. 2811300302 — BetterFabricatorUI
   - MAIN baseline. Upstream 1.4.6 source audited.
   - client-only IBarotraumaPlugin + Harmony UI patches; no Lua.
   - patches Fabricator CreateGUI / overlay draw / FilterEntities only.
   - built-in Simplified/Traditional Chinese and pinyin search.
   - unload cleanup explicitly removes injected UI/event references.

## Current classification

See `QOL_DECISIONS_V1.csv`. MAIN means safe/current baseline; OPTIONAL_TEST means high-value but still isolated; HOLD means excluded from combined route.

## Package acquisition boundary

The Windows Local Operator tunnel was offline during this pass, so the two newly-added candidates (3847124130, 3715230190) do not yet have a fresh local Workshop file fingerprint in this branch. Their Workshop metadata is current, but package-code/runtime promotion is intentionally not fabricated. BetterFabricatorUI and BetterHealthUI do have authoritative current Windows snapshot / client evidence inherited from V4.

## Next successors

- obtain and fingerprint 3847124130 and 3715230190 from the current Workshop install;
- inspect code/XML/text and dependency declarations;
- run isolated client smoke for each;
- only then run the combined QOL stack;
- continue with More Informative Descriptions, More Orders, inventory/container/trade candidates, preferring current low-interference client-side additions.
