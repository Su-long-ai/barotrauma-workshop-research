# QYZ Quick Buy All 1.9.6.1 — Dedicated Server Acceptance

Date: 2026-12-13  
Game/server: Barotrauma 1.15.38.1  
Canonical source: `projects/qyz_quick_buy_all_1_9_5/`  
Workshop item: `3854340017`

## Final result

**PASS**

Final cloud runs:

- Dedicated Server acceptance: **49120437993** — SUCCESS
- Vanilla real round lifecycle: **49119828896** — SUCCESS
- R20 full-modpack real round lifecycle: **49119833709** — SUCCESS

## Dedicated Server logic gates

The canonical production policies are compiled against the real DedicatedServer assemblies.

- Current 1.9.6.1 regression suite: **102/102 PASS**
- Preserved 1.9.5 historical suite: **83/83 PASS**
- Production server probe build: 0 warnings / 0 errors
- Two independent server launches: PASS
- Probe result #1: PASS
- Probe result #2: PASS
- Deterministic reload equality: PASS

### Live-incident gates

The server probe executes the exact production policy against the real runtime prefab registry.

- `pomegrenadeextract` remains Medical: PASS
- 106 -> 10 meth inventory cliff is quarantined rather than learned as 96 uses: PASS
- legacy meth history dominated by the false 96-use event is sanitized: PASS
- public-spare ammo planner buys revolver reserve even when 30 rounds are already carried/loaded: PASS

The real server result reported:

- `pomegrenade_medical_pass = true`
- `meth_discontinuity_pass = true`
- `meth_legacy_sanitize_pass = true`
- `public_ammo_reserve_planner_pass = true`

### Blueprint semantics gate

The old probe incorrectly required every blueprint-looking prefab to be `ProtectedHold`.

1.9.6.1 distinguishes:

- actual permanent recipe-unlock items: `DurablePortfolio / Tool / recipe_unlock`, base target 0, auto-sell forbidden;
- blueprint-looking items with no proven unlock behavior: fail closed as `ProtectedHold`.

This retains protection without rejecting legitimate permanent unlock capability items.

## Vanilla real-round lifecycle

Run **49119828896** completed two self-driven StartRound / EndRound cycles.

- completed cycles: **2/2**
- classification digest remained stable:
  `72731F89611B6979189960609C7185537F5175BEAAFDA430D5F5B3A69D6A96AF`
- vanilla revolver live object scenario:
  family/static/loose-public/loaded-private/loaded-still-compatible = all PASS
- vanilla harpoon live object scenario:
  family/static/loose-public/loaded-private/loaded-still-compatible = all PASS
- working-set span across round-entry observations: **45,260,800 bytes**
- no fatal/unhandled lifecycle failure

Enhanced Armaments is intentionally optional in this vanilla gate.

## R20 full-modpack real-round lifecycle

Run **49119833709** completed two self-driven rounds with the full R20 public set.

- completed cycles: **2/2**
- real loaded prefab count at round entry: **3369**
- classification digest remained stable:
  `20AC629E9CD30F5E55DF4782F3CC22F166D6475CF9924E42EE9CE9A2E2A40C89`

Real Item objects were created inside DedicatedServer and checked with the **same `AmmoReservePolicy` used by production**.

### Enhanced Armaments .45

`scp_meusoc` + `scp_45mag`:

- exact ammo family: PASS
- static compatibility: PASS
- loose magazine counts as public spare: PASS
- inserted/loaded magazine no longer counts as public spare: PASS
- compatibility remains true after the weapon is loaded: PASS

### Vanilla revolver

`revolver` + `revolverround`:

- family/static/loose-public/loaded-private/loaded-still-compatible: all PASS

### Harpoon gun

`harpoongun` + available harpoon ammo prefab:

- family/static/loose-public/loaded-private/loaded-still-compatible: all PASS

R20 memory observation:

- working set first: 1,821,351,936
- working set last: 2,206,253,056
- span: 384,901,120
- no fatal/unhandled lifecycle failure

## Coverage boundary

Dedicated Server now owns the primary gates for:

- classification;
- adaptive consumption learning;
- corrupted-state sanitation;
- static weapon/ammo compatibility;
- public spare vs carried/loaded ammo;
- purchase planning;
- vanilla lifecycle;
- R20 lifecycle;
- deterministic reload and basic memory observation.

Windows client acceptance remains necessary only for genuinely client-specific behavior such as F8/UI interaction and collectible Runtime/Loader hot-reload file-handle behavior.
