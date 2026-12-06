# First Test Configuration V4 — root pool + support closure

This supersedes V3.

## Rule

- Every independent/root gameplay mod must come from the fixed 1,488 dual-board universe.
- A selected root may bring pool-external dependencies, translations, compatibility patches and current fixed forks.
- Pool-external support does not create a new independent candidate.

## A0 — foundation

Enable:
1. LuaCsForBarotrauma — 2559634234
2. Shadow Culling — 3621263586
3. Enhanced Loading — 3623124595
4. BetterFabricatorUI — 2811300302
5. Simple Scannable Plants — 3701257910

Test:
- clean startup;
- fresh campaign;
- one level transition;
- fabricator UI/pinyin;
- scanner plants;
- no render disappearance.

## A1 — plugin/QOL one by one

Add:
- toomanybaro — 3447054878
- More Orders — 3574799606

ConditionBars root:
- 3471496395 is a valid in-pool root.
- the original currently has post-Companion breakage reports.
- a pool-external current fixed fork is allowed as direct support closure.
- do not enable the broken original alone.
- once the exact fixed fork is verified, use the fixed support package and record its ID in SUPPORT_CLOSURE_V1.csv.

## B — arsenal

Enable:
- EK Armory Remastered — 2995424153
- EK Gunnery Remastered — 3000949045
- EK Dockyard Remastered — 3012187347
- EK Utilities Remastered — 3008781099
- Enhanced Armaments — 2764968387

### Enhanced Armaments Chinese support

The support-closure rule now allows an EA-only Chinese patch outside the 1,488 root pool.

Preferred order of choice:
1. a current, direct EA-only Chinese patch with clean dependencies;
2. if not verified, exact-download the current integrated pack 2861028841 and mirror it locally;
3. do not use the old standalone 2856700611 as baseline because it is stale and has reported compatibility problems.

The integrated bundle remains only a fallback because its Steam Required-items list is too broad.

Acceptance:
- magazines/reloads;
- fabrication;
- EK/EA items;
- no missing-item errors;
- current Chinese strings;
- save/load.

## C1 — Barotraumatic

- Barotraumatic汉化 — 3073925793
- Barotraumatic — 2518816103

Order:
- translation above Barotraumatic;
- EK Utilities above Barotraumatic.

## C2 — T.S.M

- T.S.M MISSIONS — 2852411866

Check mission/faction content, T.S.M firearms alongside EA/EK, vendor/fabricator clutter and save/load.

## C3 — Baroverhaul

- Baroverhaul — 3279470465

Check talent trees, Chinese text, mission completion and interactions with T.S.M/Barotraumatic.

## C4 — Artifacts and Ruins Enhanced

- Artifacts and Ruins Enhanced — 3218219821

Add last; test ruin generation, artifact research, Chinese UI and save/load.

## AI follow-up under corrected support rule

Kubek Advanced AI root is eligible because 3822006749 is inside the 1,488 root pool.

Pool-external Chinese support is allowed. However, the Chinese patch currently located at 3831027736 targets Kubek 3.2.10 / Barotrauma 1.13.5.0, while current Kubek material advertises 3.4.7 / Barotrauma 1.15.34.1. So Kubek is held for a **current translation**, not because support is outside the root pool.

Humanlike AI remains the low-text fallback test.

## Debug rule

Keep the debug console visible during all phases. Add one failure domain at a time; if a phase fails, remove only that phase first.
