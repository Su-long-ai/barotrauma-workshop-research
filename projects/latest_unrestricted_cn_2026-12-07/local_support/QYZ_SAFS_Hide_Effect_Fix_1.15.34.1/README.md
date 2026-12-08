# QYZ SAFS Hide Effect Fix 1.15.34.1

Narrow compatibility fix for the current S.A.F.S `hide` affliction on Barotrauma 1.15.34.1.

Current SAFS defines two overlapping effects while the affliction itself has `maxstrength="1"`:

- effect 1: 0..1, `strengthchange=-0.6`, applies `indetectable=true`;
- effect 2: 0..10, `strengthchange=-1.0`, body tint 0→255 alpha and speed multiplier 1→5.

Barotrauma selects the first matching effect. Therefore the second effect is unreachable throughout the affliction's entire usable 0..1 range.

This patch merges the second effect's visual/speed parameters into the first effect while preserving the currently effective `strengthchange=-0.6` and `indetectable=true`. It does not change item stats, prices, recipes, identifiers, or the effective stealth decay rate.

Promotion requires A/B real-round evidence showing:
1. the SAFS overlap warning disappears;
2. the merged prefab has one 0..1 effect with both indetectability and visual/speed fields;
3. no new material runtime errors appear.
