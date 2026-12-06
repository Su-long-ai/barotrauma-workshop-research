# Medical profile V2

Primary Chinese binding changed to **3850130219 Neurotrauma C# Addons 汉化（简中）**.

Why:
- updated 2026-12-06;
- explicitly states compatibility with Barotrauma 1.15.34.1;
- pure text package;
- states coverage of Neurotrauma CS base plus 12 current C# addons, 1631 entries;
- therefore matches the current NTCS ecosystem better than a base-only patch.

First medical test delta from neutral V2:
1. disable Enhanced Armaments 2764968387 and its EA CN patch;
2. enable 3744761298 Neurotrauma CS;
3. enable 3850130219 NTCS C# Addons Chinese package;
4. do not enable the 12 addon roots merely because their strings are covered; add addons one-by-one only when selected on gameplay merit;
5. do not stack 3848073208 at the same time unless a text comparison proves it fills missing base strings without duplicate overrides.

Second medical test:
- re-enable EA without an old Lua-Neurotrauma compatibility patch and inspect warnings/spawn/loadout/medical item behavior;
- only adopt a bridge patch after proving it explicitly targets Neurotrauma CS.
