# Hostile Ecology Round 02 Audit

Date: 2026-12-08  
Target: Barotrauma 1.15.34.1  
Baseline: Barotraumatic + Kubek Advanced AI

## Pirate route split

Two distinct pirate/faction routes must not be conflated.

### 3790825866 — Enhanced Pirates and Faction Bounty - Reconstructed

This is the feature-rich preferred route if it passes runtime gates.

Observed current behavior surface:
- tiered enemy human presets up through an Executioner boss tier;
- custom hostile-sub crew injection;
- Coalition and Separatist combat mission dispatch;
- hostile-human Lua behavior for weapon/ammo acquisition, consumable resupply, suit selection, critical-system repair, ballast draining and ladder firing;
- doubled hostile-sub hull HP and doubled enemy range/detection distance.

Important dependency finding:
- Steam metadata marks Better Submarine Upgrades (3786423733) as a required item.
- The description itself says Better Submarine Upgrades is only a recommended synergy and says LuaCsPatcher is the actual prerequisite.
- Better Submarine Upgrades Steam metadata in turn marks Enhanced Pirates as required while its description also calls the combination optional.
- Therefore this is a **Workshop metadata dependency cycle**, not yet proven to be a runtime hard dependency. Package ContentPackage metadata and Lua references must decide the real dependency graph.

Current risk evidence:
- a 2026-12-02 public report says the new version cannot be used normally;
- comments report talent-reset interaction with All Talent Trees / Baroverhaul;
- one modified Separatist Barsuk reportedly had an unpowered oxygen generator causing its crew to suffocate;
- the mod itself warns that it spawns many enemy AIs.

### 3006663408 — original 增强海盗、敌对派系清剿任务

Retained as **OPTIONAL fallback**, not stacked with the reconstructed route.

It is structurally simpler:
- can be added mid-campaign;
- more pirate vessels;
- roughly 4–8x pirate hull durability after rebalance;
- roughly 1.5–3x NPC health after rebalance;
- pirate doctors, more NPC types, stronger rewards and unique pirate loot.

Why it is only fallback:
- difficulty is more stat-heavy and less behavior-rich;
- a 2026-12-05 comment asks whether it still works after the current game update and has no visible answer;
- the author explicitly notes that adding progression/growth tends to conflict with mainstream event mods.

## New high-value layers

### 3810623890 — Adaptive Europa

Role: tactical scaling.

Value:
- creatures remember how the player fights them across the campaign;
- adaptation is per-species and staged;
- potentially solves the late-game problem better than simply multiplying HP.

Gate:
- enumerate server-side hooks;
- confirm it does not fight Barotraumatic spawn ownership;
- measure simulation/update cost under a creature-heavy encounter;
- compare behavior with and without Kubek active.

### 3169653196 — Anomalous Artefacts

Role: wreck/ruin hostile interior layer.

Value:
- designed specifically to make wrecks and alien ruins dangerous;
- aligned with the Enhanced Armaments ecosystem rather than duplicating its player weapons;
- hazardous objects and environmental effects create threat types that are not just more open-water monsters.

Gate:
- current Steam surface is flagged incompatible/removed by crawler presentation and public comments include a mission portrait issue;
- inspect current package and mission XML before promotion.

### 3844806077 — Fake Mission

Role: faction betrayal / trap / beacon conflict layer.

Value:
- false contracts tied to faction reputation;
- campaign traps and people-in-need events;
- faction fighting over beacon stations.

Gate:
- diff Missions/RandomEvents identifiers against Barotraumatic and pirate routes;
- confirm it does not replace or suppress required campaign mission categories.

### 2810462005 — Sellable Pirates

Role: pirate combat reward loop.

Value:
- turns captured pirate vessels into marks and XP;
- gives enemy-sub combat an economic salvage endpoint.

Gate:
- verify hostile-sub ownership conversion against the selected pirate mod;
- multiplayer client/server Lua desync smoke;
- prevent double reward with elimination/bounty mission completion.

## Boarding implementation study

### 3382275716 — Dickard's Wrath

Useful pattern:
- self-propelled enemy boarding pods carrying Clowns, Husks and Pirates.

Whole package status: HOLD.
Reason:
- requires DynamicEuropa + Barotraumatic;
- also changes jobs, talents, Husk behavior, weather, balance and other unrelated systems.

### 3146260597 — BT-EW-T.S.M EventSet ALPHA

Useful pattern:
- Pirates, Husks and Clowns can invade through ballast tanks / airlocks;
- small enemies can enter through submarine vents.

Whole package status: HOLD/reference only.
Reason:
- complex dependency stack;
- overrides EventManagerSettings and many vanilla creature definitions;
- current missing-prefab report;
- boarding frequency can be excessive.

## Architecture after Round 02

Preferred layered target:

1. **Open-water pressure:** Barotraumatic.
2. **Friendly/crew competence:** Kubek.
3. **Hostile humans + enemy submarines:** Reconstructed Enhanced Pirates if it passes; original 3006663408 is fallback.
4. **Dynamic late-game tactical pressure:** Adaptive Europa if hook/performance gates pass.
5. **Wreck/ruin danger:** Anomalous Artefacts as OPTIONAL.
6. **Faction traps / betrayal:** Fake Mission as OPTIONAL.
7. **Boarding:** prefer a narrow implementation or explicit hostile-sub mission behavior; do not import an entire broad event overhaul just to obtain boarding.
8. **Boss/set-piece:** narrow boss modules remain preferable to broad duplicate ecosystems.
9. **Reward loop:** Sellable Pirates only after pirate-sub lifecycle validation.

This keeps each layer responsible for one combat role and prevents a giant stack of overlapping global event managers.
