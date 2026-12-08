# Hostile Ecology Round 14 — LuaCs Harness Repair

Date: 2026-12-08
Target: Barotrauma 1.15.34.1

## Finding

Adaptive Europa 0.45.0 contains 38 Lua files, including `Lua/ae_raiders.lua`, but its `filelist.xml` registers only ordinary Barotrauma XML content. It does **not** register Lua files as content entries.

Its `Lua/Autorun/main.lua` explicitly states that LuaCs supplies the package directory and then loads all core/optional modules, including `ae_raiders`.

Therefore a server profile that merely enables Adaptive Europa XML content without LuaCs can:
- accept `ae_raiders_small`;
- load the mission XML;
- start and soak a round;

while **not executing Adaptive's Lua AI at all**.

This explains why repeated test-only markers injected into `ae_raiders.lua` and the EP/Adaptive ownership bridge remained completely absent despite healthy rounds.

## Scope of the correction

This is a **cloud test-harness omission**, not a defect in the user's current V4 collection.

The authoritative V4 neutral profile already contains:
- `LuaCsForBarotrauma` — Workshop `2559634234`.

So the live collection already carries the required runtime infrastructure.

However, hostile-route focused workflows that reduced their roots to Barotraumatic/Kubek/EP/Adaptive omitted `2559634234`. Their results are reclassified as follows:

### Evidence that remains valid

- package/content compatibility;
- mission identifier acceptance;
- round start;
- zero hard/command errors;
- short pressure CPU/RSS samples;
- pure XML mission/content behavior.

### Evidence that must be re-proven with LuaCs enabled

- Kubek Lua decision ownership;
- Enhanced Pirates Lua hooks and navigation/rearm/refill logic;
- Adaptive Europa runtime modules and `ae_raiders` state machine;
- EP ↔ Adaptive Raider navigation ownership;
- any claim whose proof depends on an injected Lua marker.

## New gate

All future hostile Lua behavior workflows must include `2559634234` as an explicit infrastructure root before Lua-dependent packages.

The first repaired gate must prove all of the following in one focused stack:

1. LuaCs server runtime is active;
2. Adaptive `ae_selftest`/runtime command is registered;
3. injected `HOSTILE_AE_BIND / HOSTILE_AE_PHASE / HOSTILE_AE_NAV` markers execute for `ae_raiders_small`;
4. EP entry instrumentation reports whether the same Raider sub reaches EP navigation;
5. the real Raider round remains free of hard/command errors.

Only after this gate is green may the special Raider ownership question be considered closed.

## Profile consequence

`HOSTILE_PROFILES_V2.md` and `HOSTILE_PROFILE_ROOTS_V2.csv` must treat `2559634234` as shared runtime infrastructure for every Lua-dependent hostile profile.

The V4 main collection already satisfies this requirement; no user-side collection repair is required by this finding.


## Linux Kubek path blocker is now isolated

Two explicit-LuaCs Linux gates hit the same Kubek runtime exception before they could certify downstream behavior:

- CORE hostile Lua runtime run `47985645305`;
- High Difficulty completion run `47985722765`.

Both show LuaCs entering its running state, and CORE additionally proves the Kubek Autorun file executed. The shared hard error is a duplicated Linux settings path:

`.../Daedalic Entertainment GmbH/Barotrauma/Daedalic Entertainment GmbH/Barotrauma/...`

This is treated as a **Linux CI/runtime compatibility blocker in Kubek**, not as evidence that:
- the Windows V4 collection is broken;
- Enhanced Pirates is incompatible;
- High Difficulty Hunting cannot complete.

The current V4 profile is Windows-oriented and already contains LuaCs. A dedicated Windows CORE Lua gate now owns the production-relevant proof, while a separate Kubek path audit owns the Linux correction.

## Adaptive Raider evidence after explicit LuaCs

Explicit-LuaCs Raider run `47985479279` proves:
- LuaCs runtime loaded;
- Adaptive Europa loaded;
- `ae_selftest` is registered and reports `OVERALL STATUS: OK`;
- `ae_raiders debug` remains `phase=none sub=-`.

Static audit then proves `ourMission()` only scans `Game.GameSession.Missions`, and all three Raider mission prefabs are hidden `campaignonly=true` missions.

Therefore the old `gamemode 1 + mission ae_raiders_small` harness is not a valid ownership test: it can start a mission-mode round but does not make the hidden Raider mission appear as a real campaign mission to Adaptive. The next Raider gate must use Adaptive's own `ae_raiders unlock` / `Location.UnlockMission` campaign path.
