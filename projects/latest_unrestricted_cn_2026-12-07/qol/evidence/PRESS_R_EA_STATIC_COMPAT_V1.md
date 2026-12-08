# Press R to Reload × Enhanced Armaments static compatibility V1

This audit uses the current local Workshop payloads:
- Press R to Reload 3413495302: 1.0.26 / declared game 1.15.33.2
- Enhanced Armaments 2764968387: current accepted V4 payload

## Press R mechanism

Press R is client-only Lua. On the configured key hit it patches only `Character.ControlLocalPlayer` (After), then:
- inspects the locally controlled character's held item(s);
- requires the held item to carry the `weapon` tag;
- uses the held item's `OwnInventory`;
- asks the actual runtime `ItemInventory.CanBePutInSlot` / `CanBePut` methods which carried items can enter each weapon container slot;
- uses `TryPutItem` / Combine rather than a hard-coded weapon-ID compatibility list;
- avoids stealing items tagged `weapon` from the other hand;
- scans subcontainers in the player's carried inventory;
- only keeps a bounded retry hook when a multiplayer magazine move needs retry (0.3 s interval, max 3 attempts, 5 s validity).

## Enhanced Armaments structural coverage

A current XML scan found:
- 123 EA items carrying the `weapon` tag with at least one `ItemContainer`;
- 116 of those also contain a `RangedWeapon` component;
- the overwhelming majority of EA firearms use exactly the generic `RangedWeapon + ItemContainer + Containable` structure that Press R queries dynamically.

Examples include:
- M4S90 / M590 shotgun shell stacks;
- SG550 / VAL / SCAR / AK-family detachable magazines;
- revolvers with multi-round stacks;
- RPG / grenade launcher / HMG containers;
- EA overrides of vanilla SMG, revolver, shotgun, assault rifle, autoshotgun, grenade launcher, HMG and other firearms;
- DLC kinetic/gloop weapon overrides.

## Remaining special cases

Static structure is strong evidence, not full client acceptance. A few EA definitions need live behavior checks:
- capacity-0/internal special containers;
- weapons whose visible indicator slot is not slot 0;
- under-barrel grenade containers / multi-slot weapons;
- weapons where ammo is stack-based rather than detachable-magazine based;
- dual-wield cases and partially full magazine merge behavior.

## Decision

Press R remains **OPTIONAL_TEST_NEAR_MAIN_RELOAD** and is the preferred generic reload candidate for the current Enhanced Armaments neutral lane.

No EA-specific fork is justified at this point because the mod intentionally delegates compatibility to Barotrauma's own `CanBePutInSlot` rules. Windows client acceptance should sample representative EA structures rather than trying every weapon:
1. detachable rifle magazine;
2. stacked-shell shotgun;
3. revolver;
4. launcher / multi-slot weapon;
5. under-barrel grenade weapon;
6. dual-wield sidearms;
7. full/partial/empty magazine transitions.
