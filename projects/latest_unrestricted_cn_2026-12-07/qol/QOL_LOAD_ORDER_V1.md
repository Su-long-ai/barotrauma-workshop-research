# QOL load-order policy V1

Derived from current V4, never from historical LOAD_ORDER_V2.

## Stable rules

- Preserve accepted V4 relative order.
- Insert isolated client-QOL test roots after the existing local CN support layers and before the V4 performance/QOL baseline unless the mod declares a stricter relative order.
- Keep LuaCsForBarotrauma exactly once.
- 3847124130 fixed and 3471496395 original are mutually exclusive; only fixed is eligible.
- Pair fixed ConditionBars with local `QYZ ConditionBars Fixed CN Delta 1.1`.
- Pair More Orders 3574799606 with local `QYZ More Orders CN Delta 1.2.2`; the local support layer precedes the Workshop root in the test profile.
- Pair Medical Icons 3748775860 with local `QYZ Medical Icons CN Delta 2.1.1`; exact live 2.1.1 key set is 37/37 closed.
- BetterHealthUI root/support ordering stays exactly as the accepted V4 BetterHealthUI profile.
- Crew Health remains CN-blocked; combined presence is stress-test only.
- Old All Jobs See Reports 3169182250 is HOLD because it owns five report-order definitions; if report visibility is tested, use Lua root 3342076717 instead and never co-enable both.
- Sort Container UI is HOLD.
- Do not put QuickInventoryKeys and toomanybaro into the same first-pass profile because both touch Inventory.UpdateSlot.
- Preserve BetterFabricatorUI as MAIN. Fabricator Stock Display must first be tested in an **alternative profile that removes BetterFabricatorUI**, because both Prefix `Fabricator.DrawInputOverLay`. A separate explicit stress profile may contain both only for collision testing.
- Quick Swap Hand~Bag is HOLD while More Orders retains LeftAlt as its default broadcast modifier.
- Extra Info Repair Markers is independently testable with its default LeftAlt, but **must be rebound away from LeftAlt before a combined More Orders profile**.
- Level Catchup Crew is a progression/catch-up layer and may use the normal V4 QOL ordering; do not combine it with other XP/catch-up mods in the first pass.

## Isolated progression

1. NEUTRAL V4 + ConditionBars Fixed + QYZ ConditionBars CN Delta.
2. NEUTRAL V4 + Remove GUI Window Position Restrictions.
3. NEUTRAL V4 + QuickInventoryKeys.
4. NEUTRAL V4 + Crew Health Display (English DLL UI accepted only for test).
5. NEUTRAL V4 + QYZ More Orders CN Delta + More Orders.
6. NEUTRAL V4 + toomanybaro legacy-compat.
7. NEUTRAL V4 + All Jobs See Reports (Lua).
8. NEUTRAL V4 with BetterFabricatorUI replaced by Fabricator Stock Display.
9. Only after FSD alternative passes: explicit BetterFabricatorUI + FSD collision stress.
10. NEUTRAL V4 + QYZ Medical Icons CN Delta 2.1.1 + Medical Icons 2.1.1.
11. NEUTRAL V4 + Extra Info Repair Markers.
12. NEUTRAL V4 + Level Catchup Crew.
13. Only after individual passes: combined HUD/inventory/command/progression stress profiles.

## Candidate relative order for later combined QOL stress

Local CN support layers
→ BetterHealthUI support/root if selected
→ ConditionBars CN delta + ConditionBars fixed
→ Remove GUI Restrictions
→ QuickInventoryKeys **or** toomanybaro for first combined inventory pass
→ Medical Icons CN delta + Medical Icons if selected
→ More Orders CN delta + More Orders if selected
→ existing V4 performance/QOL/content roots
→ LuaCs exactly once at the existing V4 tail.

## Wave6 successor rules

- Old All Crew Suit Up 3768475510 is superseded and must never coexist with AI Gear Up 3851478070.
- AI Gear Up is a native client/server plugin. Test it first on the NEUTRAL-derived isolated profile.
- Kubek + AI Gear Up is stress-only. Before that test, disable Kubek `SmarterLoadItems` in an isolated/copied configuration; do not mutate the live user's current config while Barotrauma is running.
- Pair Let Me Craft It root 3586526700 with Workshop CN patch 3620327957 and local `QYZ Let Me Craft It CN Delta 1.3.1`. The local delta closes the two Safety Harness keys missing from the current patch, producing exact 46/46 Simplified-Chinese root-key coverage.
- 63 Stack 3775764508 is an isolated balance-convenience profile; do not combine it with 62x Lua in first-pass testing.
- Keep 62x Lua 2916504564, More hat/helmet slots 3708348126, More Distinguishable Textures 3539579595, old All Crew Suit Up 3768475510 and current-buggy Hotkey Reload-Swap 2887170458 out of active QOL profiles.

## Wave6 isolated progression

14. NEUTRAL V4 + AI Gear Up.
15. KUBEK V4 + AI Gear Up with Kubek `SmarterLoadItems` disabled in the isolated test config.
16. NEUTRAL V4 + QYZ Let Me Craft It CN Delta + Workshop CN patch + Let Me Craft It root.
17. NEUTRAL V4 + 63 Stack / Jenga Champion as an optional balance-convenience profile.

## Wave7 isolated progression

18. NEUTRAL V4 + Press R to Reload 3413495302.
19. NEUTRAL V4 + AutoRecycleLoot 3819670743.
20. NEUTRAL V4 + Display Ruin Map 3426396486.
21. Oxygen Reloader remains low-priority and must be rebound away from Q before any Item Finder combined test.

Rules:
- never combine Press R with the held Hotkey Reload-Swap profile; Press R replaces its reload function for the default QOL lane;
- Immersive Repairs and Multiplayer crew manager REVIVED are major-profile candidates, not additions to the neutral QOL stack;
- AutoRecycleLoot needs a Barotraumatic FractalPylon live regression and resource-economy acceptance before any default promotion;
- Display Ruin Map must remain above/below other future `handheldstatusmonitor` owners according to exact collision testing; current V4 has no exact target hit.

## Wave8 isolated progression

22. NEUTRAL V4 + Simple Scannable Plants 3701257910.
23. Neurotrauma In-Game Guide is **NTCS_ISOLATED-only**; do not place it in Neutral while its 206-key Simplified-Chinese gap remains.
24. Press R GE patch 3457759775 is support for Guns Enhanced 3371925534 only; do not stack it with the neutral Enhanced Armaments reload profile.

Rules:
- keep No Role Balance v2 out of active profiles because its tiny file count hides six complete Job overrides;
- keep Diving Suit Light out of EA/EK-rich profiles because it owns full suit definitions and exactly overlaps EA on combatdivingsuit;
- keep Enhanced Medical Operation as a separate medical-overhaul route, never alongside NTCS/BetterHealthUI as casual QOL;
- keep 12 Slots++ out of the BetterFabricatorUI lane.

## Wave9–10 stability/client progression

25. NEUTRAL V4 + Missing No 3716489248 as an isolated stability profile. Dedicated Server + true round-start already PASS; do not merge into default staging until Windows missing-entity reproduction and warning-UI decision.
26. NEUTRAL V4 + Dont Open Debug Console On Errors 2807566753 as a client-only presentation test. Trigger a normal non-message-box error and verify the error still logs while a previously-closed console remains closed.

Rules:
- `Don't Crash` 3462357985 is HOLD and must not enter active QOL profiles; broad lifecycle finalizers are not an anti-freeze default.
- `NetworkTweaks` 3329396988 is HOLD in QOL because network timing/policy belongs the ReboundGuard/performance route.
- Disconnect Kill And Stun Remover 2658872348 is multiplayer-semantics OPTIONAL only; do not silently add it to single-player/default staging.
- Dont Open Debug Console On Errors has no relative-order requirement beyond the normal isolated-client-QOL placement before the existing V4 performance/QOL tail.

