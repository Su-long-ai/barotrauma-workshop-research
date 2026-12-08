# Exact-B0 G6 import — 2026-12-09

This is an evidence migration only. The successful runtime is **not rerun** here.

## Canonical runtime receipt

- GitHub Actions run: `48139473724` — **SUCCESS**
- Workflow head: `ef484d0181f70f3fc0a271f6df1cab34e425ead0`
- Game: **Barotrauma 1.15.34.1**
- Collection: `3852311895`
- Exact profile SHA-256: `3e4b7e8e68cabb2f34c573dbeed74446409a51bead58d0d4ba23bcaf7371c9ad`
- Expected profile SHA-256: same
- Public payload outcome: **MATCH**
- Enabled production packages: **21**
- Scope: `EXACT_B0_21_ENABLED_PRODUCTION_PACKAGES_NO_TEST_MOD_OVERLAY`
- Aggregate result: `profile_g6_pass=true`
- Bastion F 1.06 vessel probe: **pass=true**
- [LRSS] D-15歼星舰 vessel probe: **pass=true**

The run uses the production campaign/client protocol path. It requires real A→B travel, live in-game client state, authoritative campaign save advancement, a separate server-process reload at B, and a real B→C departure. Controlled teleport commands only accelerate traversal to a real level endpoint; they do not synthesize the campaign transition.

## Promotion boundary

The repository's fail-closed B0 G6 batch matrix allows a successful exact-profile receipt to support non-vessel B0 rows only when:

1. the exact B0 profile/hash is proven;
2. the row is present in that profile; and
3. promotion is only to `PASS_PROFILE`.

Vessel rows additionally require the matching submarine variant to be the live selected vessel.

Accordingly this migration promotes:

- New Wrecks For Barotrauma (With sellable wrecks)
- Beacons Extended
- ADV Beacon Stations
- LuaCsForBarotrauma
- T.S.M MISSIONS - 问君此去几时还
- Enhanced Loading
- Astrobiology
- Bastion F 1.06

from `G6_StationTransition=PENDING` to `PASS_PROFILE`.

D-15 is intentionally not edited here because PR #116 already carries its row-specific G6 import from the same exact-B0 evidence family.

No G3, G4, ClientGate, release membership, Workshop payload, collection visibility, or gameplay configuration is changed by this migration.
