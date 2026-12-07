# QOL load-order policy V1

This is derived from current V4, not historical LOAD_ORDER_V2.

- Preserve the accepted V4 relative order.
- Insert new client QOL candidates before the existing performance/QOL baseline for isolated tests.
- Keep LuaCsForBarotrauma present exactly once.
- 3847124130 and 3471496395 are mutually exclusive; only the fixed fork is eligible.
- If S.O.S - Standard Operations Schematics is later enabled, 3847124130 must be above S.O.S per the fixed fork author.
- BetterHealthUI root/support ordering remains exactly as accepted in QYZ_TEST_BETTERHEALTHUI_V4.xml.
- Combined stack is a test profile only until both new candidates independently pass.

Test progression:
1. NEUTRAL V4 + ConditionBars fixed.
2. NEUTRAL V4 + Crew Health Display.
3. accepted BetterHealthUI V4 + both candidates.
