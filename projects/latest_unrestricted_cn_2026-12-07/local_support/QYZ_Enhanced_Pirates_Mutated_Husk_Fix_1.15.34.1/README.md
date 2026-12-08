# QYZ Enhanced Pirates Mutated Husk Fix 1.15.34.1

Narrow compatibility/hardening override for current Enhanced Pirates (Workshop 3790825866).

Current upstream defines `mutatedhuskability` with three `Effect` nodes that all cover the same 0..1000 strength range:

1. movement multiplier 2..2.5;
2. face tint 255,0,0,0 .. 255,0,0,150;
3. SwimmingSpeed StatValue 2.

Barotrauma warns that overlapping strength ranges on one Affliction mean only one Effect can be active, so two intended effects may never work.

This package preserves every original value but merges those three simultaneous effects into one Effect node. It does not change enemy health, damage, spawn rate, equipment, economy, or strength thresholds.

Status: cross-route hardening candidate until the integrated COMBAT/FLEET real-round gate proves:
- no mutatedhuskability overlap warning;
- no duplicate affliction warning;
- no new material runtime errors.
