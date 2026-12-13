# QYZ Quick Buy All 1.9.6.1 live audit

Workshop: 3854340017
Game: Barotrauma 1.15.38.1

This snapshot records the fixes derived from the 2026-12-13 live campaign audit.

## Fixed
- Per-item inventory cliffs are category-gated before being learned as real consumption.
- Legacy learning dominated by one impossible drop is sanitized automatically.
- The false 96-meth event is removed without wiping normal learning.
- pomegrenadeextract stays medical despite the lexical "grenade" substring.
- Handheld ammo compatibility is based on static ItemContainer restrictions, not current free-slot state.
- Enhanced Armaments .45 and 9mm fallback families are explicit.
- Ammo family reserve counts public spares, excluding crew-carried, weapon-loaded, nested ammo payload and loader-committed ammo.
- Planner uses ammo family reserve/target when deciding whether to create a purchase candidate.
- buyammodebug reports onboard/pending/store/consumer/family diagnostics.

## Live evidence
At Military location 124 the armory still had .45 magazines, 9mm magazines, revolver rounds and harpoon ammo, while the pending purchase list contained only 6 railgun harpoons. Railgun harpoons were truly sold out; handheld ammunition was skipped by the old planner.

Current save placement also showed all .45/revolver/harpoon ammunition committed to crew inventories or loaded weapons, with zero public spare reserve.

## Validation
- Runtime build: 0 warnings / 0 errors.
- Regression suite: 102/102 PASS.
- Hot reload 1.9.5 -> 1.9.6 succeeded with oldContextCollected=True.
- Final 1.9.6.1 Runtime is staged for the currently paused game session and published to Workshop 3854340017.
