# World ecology public-evidence decisions — 2026-12-08

Target game: Barotrauma 1.15.34.1.

## Stable direction before second cloud pass

- **MAIN baselines:** T.S.M, Artifacts and Ruins Enhanced, Barotraumatic.
- **MAIN candidate:** Astrobiology. Its current Workshop package declares game version 1.15.34.1 and its author describes separate spawn events rather than replacement of vanilla progression events.
- **OPTIONAL → MAIN candidate:** New Wrecks + Movable and Sellable Wrecks. New Wrecks carries an old 1.13.4 filelist header, but the author explicitly says the mod is current and answered yes to compatibility with the new expansion; therefore stale header alone is not a rejection criterion.
- **OPTIONAL → MAIN candidate:** More Content for Europa. Public description advertises Simplified Chinese, mid-campaign installation, additive unique IDs, and replaces the author's three legacy More-* roots. File-level proof is still required.
- **EXPERIMENTAL only:** DynamicEuropa. Current author warning says it is not yet compatible with the DLC, requires a new campaign, and removing it can destroy the campaign map. This blocks MAIN independently of any static XML result.
- **HOLD:** More Level Content [Swan Song], Into The Abyss, MoreMissionsMod, old More-* roots. Reasons are DLC discontinuation, severe age, explicit mission-mod conflicts, or supersession.

## Profile architecture

1. **WORLD_MAIN_SAFE** — current neutral/main world baseline plus Astrobiology; New Wrecks only after v2 collision/text review; no DE.
2. **WORLD_RICH_OPTIONAL** — MAIN_SAFE plus More Content for Europa and selected additional wreck/beacon packs after file-level uniqueness checks.
3. **WORLD_WRECK_LAB** — New Wrecks + Movable/Sellable Wrecks; Derelicts and Even More Wrecks introduced one at a time for Thalamus/navterminal/performance testing.
4. **WORLD_DE_DLC_RISK** — fresh-save-only DE experiment with current Chinese patch and only necessary bridge patches. Never reuse production campaign saves.
5. **WORLD_DE_INTEGRATION_STRESS** — separate disposable save for DE + T.S.M/EA/Baroverhaul bridge semantics. This is specifically for detecting custom-outpost mission/faction/NPC pool failures, not for normal play.

## Compatibility-layer policy

- Do **not** patch DynamicEuropa's DLC incompatibility locally. That is upstream-level map/content behavior and is unsafe to paper over.
- Do not create a custom patch merely because two packages mention the same vanilla identifier. Patch only when the second semantic audit proves competing top-level definitions that both need to survive.
- Prefer existing maintained bridge mods (DE↔Baroverhaul, DE↔Enhanced Armaments, DE↔Frith) over bespoke duplication.
- For wreck packs, isolate Thalamus/navterminal overrides before stacking. Derelicts explicitly documents a required order above New Wrecks.
- Keep all current-game profile XMLs separate from the live profile; this lane does not mutate the user's running configuration.
