# Revision 17 owner Windows graphical acceptance

This is the only owner visual/client acceptance needed for B1 revision 17. Machine-side runtime, SP1, dependency closure, G6/G7/G8 are tracked separately.

Exact composition SHA-256: `c1da60d606a17958b2856465eb1c9fc5c8d53f3848d5fac71c45ad406de55edd`

## One-pass checklist

1. Load the exact revision-17 preset and start a campaign round on DTV-N.
2. Confirm the main HUD remains readable and stable with BetterHealthUI + ConditionBars; no duplicated health panels, clipped labels, runaway redraw/flicker, or obvious frame-pacing regression.
3. Open BetterHealthUI settings and verify visible Simplified Chinese text is correct.
4. Exercise ConditionBars interaction labels on a damaged/repairable item and verify the translated label is readable.
5. Open a fabricator and verify BetterFabricatorUI layout, search/filter controls and item text render correctly.
6. Open inventory and exercise QuickInventoryKeys; verify the retained hotkeys work and do not steal normal interaction/chat controls.
7. Open More Orders / AI command UI, issue representative orders to bots, and verify Chinese labels plus command selection/clearing work.
8. Check LuaCs policy/options UI and settings labels; verify Disabled / Prompt / Enabled and related settings render correctly in Chinese.
9. Inspect representative item attribute/detail UI from 显示物品属性 and confirm no clipping/overlap.
10. On DTV-N, inspect representative vessel labels/descriptions and confirm the QYZ DTV-N CN runtime has no obvious untranslated player-visible residue.
11. Trigger a representative Barotraumatic/AVP encounter or mission/UI text when convenient; verify no obvious mojibake/missing localization.
12. Save, return to menu, reload the same campaign once, and confirm the above client settings/UI remain usable.

## Pass boundary

Owner CLIENT_PASS means the retained revision-17 graphical/UI surfaces are readable, functionally usable and free of obvious visual conflicts on the exact profile. It is not a requirement to visually inspect every item or every translated string.

Removed revision-16 content (Crew Health Display, Medical Icons, Tidebreaker, S.A.F.S) is explicitly out of scope.
