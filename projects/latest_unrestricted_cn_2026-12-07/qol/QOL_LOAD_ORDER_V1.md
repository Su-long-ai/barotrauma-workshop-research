# QOL load-order policy V1

This is derived from current V4, not historical LOAD_ORDER_V2.

- Preserve the accepted V4 relative order.
- Insert new client QOL candidates before the existing performance/QOL baseline for isolated tests.
- Keep LuaCsForBarotrauma present exactly once.
- 3847124130 and 3471496395 are mutually exclusive; only the fixed fork is eligible.
- Load `QYZ ConditionBars Fixed CN Delta 1.1` as the local support layer paired with fixed 3847124130; the profile must never reference the original 3471496395.
- If S.O.S - Standard Operations Schematics is later enabled, 3847124130 must remain above S.O.S per the fixed-fork author.
- BetterHealthUI root/support ordering remains exactly as accepted in `QYZ_TEST_BETTERHEALTHUI_V4.xml`.
- Crew Health Display remains CN-blocked and client-gated; its presence in the combined profile is experimental, not a default recommendation.
- The combined stack is a test profile until all new client candidates independently pass.

Test progression:
1. NEUTRAL V4 + ConditionBars Fixed + QYZ ConditionBars CN Delta.
2. NEUTRAL V4 + Crew Health Display (English DLL UI accepted only for test).
3. Accepted BetterHealthUI V4 + ConditionBars Fixed/CN + Crew Health Display as a cross-HUD stress profile.
