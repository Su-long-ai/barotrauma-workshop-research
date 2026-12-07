# QOL load-order policy V1

Derived from current V4, never from historical LOAD_ORDER_V2.

## Stable rules

- Preserve accepted V4 relative order.
- Insert isolated client-QOL test roots after the existing local CN support layers and before the V4 performance/QOL baseline unless the mod declares a stricter relative order.
- Keep LuaCsForBarotrauma exactly once.
- 3847124130 fixed and 3471496395 original are mutually exclusive; only fixed is eligible.
- Pair fixed ConditionBars with local `QYZ ConditionBars Fixed CN Delta 1.1`.
- Pair More Orders 3574799606 with local `QYZ More Orders CN Delta 1.2.2`; the local support layer precedes the Workshop root in the test profile.
- BetterHealthUI root/support ordering stays exactly as the accepted V4 BetterHealthUI profile.
- Crew Health remains CN-blocked; combined presence is stress-test only.
- Old All Jobs See Reports is HOLD because it owns five report-order definitions.
- Sort Container UI is HOLD.
- Do not put QuickInventoryKeys and toomanybaro into the same first-pass profile because both touch Inventory.UpdateSlot.

## Isolated progression

1. NEUTRAL V4 + ConditionBars Fixed + QYZ ConditionBars CN Delta.
2. NEUTRAL V4 + Remove GUI Window Position Restrictions.
3. NEUTRAL V4 + QuickInventoryKeys.
4. NEUTRAL V4 + Crew Health Display (English DLL UI accepted only for test).
5. NEUTRAL V4 + QYZ More Orders CN Delta + More Orders.
6. NEUTRAL V4 + toomanybaro legacy-compat.
7. Only after individual passes: combined HUD/inventory/command stress profiles.

## Candidate relative order for later combined QOL stress

Local CN support layers
→ BetterHealthUI support/root if selected
→ ConditionBars CN delta + ConditionBars fixed
→ Remove GUI Restrictions
→ QuickInventoryKeys **or** toomanybaro for first combined inventory pass
→ More Orders CN delta + More Orders if selected
→ existing V4 performance/QOL/content roots
→ LuaCs exactly once at the existing V4 tail.
