# False-negative rescue audit V1

Purpose: re-check high-value items held only because the first automated Chinese classifier could not prove Chinese usability.

## Rescued into the curated Steam collection

### 2526236489 — JobsExtended
- Updated 2026-12-06.
- Root explicitly declares supported languages: EN, CN, PTBR, PL, RUS.
- Strong role/job expansion; author says it is designed mainly for multiplayer/roleplay rather than solo.
- Disposition: OPTIONAL `JOBS_EXTENDED`, not neutral default.

### 2954637344 — Vanilla Weapons Overhaul (Draconis)
- Active/current weapon overhaul.
- Root explicitly credits a Chinese translation.
- Author explicitly advises against stacking it with other major weapon mods such as EHA/EA, CoL and THG.
- Disposition: OPTIONAL `WEAPON_VWO`, mutually-exclusive weapon route.

### 2184257427 — New Wrecks For Barotrauma (With sellable wrecks)
- 18 new wrecks plus variants, traps and Thalamus behavior.
- Current author comments state the mod is up to date around the Home & Harbor/Companion period.
- Gameplay is primarily world layouts/encounters rather than text-heavy UI.
- Required Movable and Sellable Wrecks is already in the neutral collection.
- Disposition: OPTIONAL `WORLD_WRECKS`.

### 2941124988 — Touhou Deep Sea Operation Team
- Large themed campaign expansion; updated 2026-12-03.
- 60+ missions, 41 Touhou characters, large job/talent/weapon systems, 4 beacon stations and 4 wrecks.
- Current author/community activity is Chinese-first; root explicitly contains Chinese AI dialogue and Chinese-maintained dependency chain.
- It is far too invasive/thematic for the neutral default, but excluding it only because the English-facing Workshop description confused the classifier was a false negative.
- Required closure retained with it:
  - 3561979908 Affliction Resistance Rework(Cs)
  - 3578631758 东方潜渊行动组Lua补丁
  - 3846835191 内容包加载应急修复
  - 3804378948 MemorySteward
- Disposition: OPTIONAL `THEME_TOUHOU`.

## Still held after re-check

### 3761685843 — 更像队友 AII
- Native Chinese and functionally attractive, but current-version evidence is not good enough.
- Last root update 2026-07-22.
- December users are asking for DLC/current-version updates.
- September-November reports include replenish-inventory error loops and ScriptStackOverflowException.
- Disposition: do not add to the current collection; watch for an update.

### 3822006749 — Advanced AI / Kubek
- Technically current and much stronger current-version evidence than the Chinese fork.
- Known Simplified Chinese patch targets 3.2.10 / Barotrauma 1.13.5.0 and explicitly warns root updates can invalidate it.
- Disposition: keep in collection as `WATCH_CN`, disabled in Chinese-first default.

## Rule learned

Do not equate an English Workshop description with English-only gameplay. For high-value roots, check root-declared supported languages, built-in translators, current Chinese community usage, and actual player-visible text before holding them.
