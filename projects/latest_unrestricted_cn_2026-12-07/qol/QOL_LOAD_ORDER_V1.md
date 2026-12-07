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
