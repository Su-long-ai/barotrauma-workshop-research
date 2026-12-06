# First Test Configuration V3

This is the current operational baseline. It supersedes V1/V2.

The core principle is **one failure domain at a time**. The configuration now contains 18 in-scope Workshop/source items, but they are not enabled all at once.

## A0 — Foundation first

Enable only:

1. LuaCsForBarotrauma — 2559634234
2. Shadow Culling — 3621263586
3. Enhanced Loading — 3623124595
4. BetterFabricatorUI — 2811300302
5. Simple Scannable Plants — 3701257910

Why these five:
- LuaCs is current for the Companion Update.
- Shadow Culling has already migrated to the new built-in plugin environment.
- Enhanced Loading is current and isolated to loading.
- BetterFabricatorUI was updated after the Companion Update.
- Simple Scannable Plants is tiny XML/no-Lua/no-override content.

Acceptance:
- no red loader errors;
- fresh campaign starts;
- one level transition succeeds;
- fabricator filters/pinyin work;
- mineral scanner sees wild plants;
- no disappearing visible items caused by Shadow Culling.

## A1 — Older plugin QOL, one by one

Add **toomanybaro** first:
- 3447054878
- Chinese supported.
- It is an older C# mod and has no strong post-Companion verification, so test it separately.

Then add **More Orders**:
- 3574799606
- high-value single-player crew-management feature;
- also lacks strong post-Companion verification;
- test six-order assignment, broadcast order/reprioritize/dismiss, save/load.

If either fails compilation or plugin activation, remove only that item and continue. It is not allowed to block the rest of the stack.

### Explicit removal from A0/A1

ConditionBarsForInteractionLabels (3471496395) is no longer in the baseline:
- current comments report that the Companion Update broke it and caused assembly compilation failures;
- a community Fixed version exists, but its Workshop ID is outside the fixed 1,488 universe;
- under the hard candidate rule, we do not import the fixed fork.

## B — Arsenal

After A0/A1 state is known, add:

- EK Armory Remastered — 2995424153
- EK Gunnery Remastered — 3000949045
- EK Dockyard Remastered — 3012187347
- EK Utilities Remastered — 3008781099
- Enhanced Armaments — 2764968387

Do **not** add Bullet Collision Fix yet.

### Enhanced Armaments Chinese support

Do not use the stale standalone EA Chinese patch.

Use Workshop 2861028841 only as an **exact-download source**:
- do not normal-subscribe to its broad Required-items graph;
- run `scripts/prepare_local_translation_mirror.ps1` after exact-downloading it;
- enable the resulting local mirror;
- place that local translation package at the very bottom.

Acceptance:
- representative EK and EA items fabricate/spawn;
- magazines and reloads work;
- no missing-item red errors;
- current EA strings are sufficiently translated;
- save/load works.

## B1 — Arsenal support add-on

Only after B passes, test:

- Bullet Collision Fix — 3728965716

Reason: it is recommended for EA, but its code predates the Companion Update and has no strong current compatibility proof. Add it only when EA itself is already known-good so any plugin failure is attributable.

## C1 — Barotraumatic

Add:
- Barotraumatic汉化 — 3073925793
- Barotraumatic — 2518816103

Order constraint:
- translation above Barotraumatic;
- EK Utilities remains above Barotraumatic.

Acceptance:
- normal campaign generation;
- creature/event spawning;
- wreck/ruin visits;
- newest December content text check;
- no repeated event-manager errors.

## C2 — T.S.M

Add:
- T.S.M MISSIONS — 2852411866

Acceptance:
- T.S.M faction/mission content appears;
- choose at least one T.S.M mission;
- verify mission-scoped creatures;
- test T.S.M firearms alongside EA/EK;
- check fabricator/vendor clutter and save/load.

## C3 — Baroverhaul

Add:
- Baroverhaul — 3279470465

Acceptance:
- all job talent trees open;
- basic talents/items work;
- one mission round completes;
- no obvious collision with T.S.M/Barotraumatic;
- Chinese text remains usable.

## C4 — Artifacts and Ruins Enhanced

Add last:
- Artifacts and Ruins Enhanced — 3218219821

Acceptance:
- visit ruins;
- identify/research an artifact;
- inspect new technologies/research bench;
- verify Chinese text;
- verify ruin generation and save/load with Barotraumatic + T.S.M + Baroverhaul already enabled.

## After the baseline

Test one at a time:
- Humanlike AI — 3843293549
- Press R to Reload — 3413495302
- ItemOptimizer — 3706355579
- BaroCraftables (No Overrides) — 2499918466
- Bullet Collision Fix — 3728965716, if not already tested in B1

## Debug rule

During all phases:
- keep the debug console visible/available;
- do not enable `Dont Open Debug Console On Errors`;
- record the first repeatable red error after each newly introduced mod;
- if a new phase fails, remove only that phase before changing older stable layers.
