# Fleet compatibility policy V1

Target: Barotrauma 1.15.34.1.

## Military baselines

The current project has two authoritative military environments:

1. **NEUTRAL / default fleet**
   - Enhanced Armaments (2764968387)
   - T.S.M MISSIONS (2852411866)
   - Barotraumatic and the current neutral support stack
   - This is the primary MAIN compatibility target.

2. **EK_REMASTERED / alternate fleet**
   - EK Armory Remastered (2995424153)
   - EK Gunnery Remastered (3000949045)
   - EK Utilities Remastered (3008781099)
   - T.S.M MISSIONS and the common support stack
   - Enhanced Armaments is intentionally replaced in this route.
   - EK-dependent vessels can be MAIN inside this isolated fleet route, but are not promoted into default MAIN merely because their raw combat score is high.

## Ranking semantics

- **MAIN**: entity-backed, player-driveable, current-version evidence, no unresolved hard dependency conflict with the target military environment, and fills a useful fleet role.
- **OPTIONAL**: entity-backed and usable, but redundant, specialized, unusually large/expensive, or belongs to an alternate military environment.
- **HOLD**: unresolved version/dependency/localization/entity-type issue, or evidence indicates it is not a player vessel.
- **MAIN_BASELINE**: 关外 from the T.S.M package; retained as comparison authority even if another vessel outranks it.

## Fleet roles

The final recommendation must cover, where evidence supports it:
- BATTLESHIP / dreadnought / behemoth
- CARRIER / mothership with real embedded shuttle/drone craft
- ATTACK / combat cruiser or fast strike boat
- SUPPORT / logistics, fabrication, medical, salvage, or exploration support
- GENERAL / balanced campaign flagship when useful

## Compatibility evidence

Entity scan records:
- package gameversion / modversion;
- external ModDir references;
- package item-definition participation;
- direct EA / EK / T.S.M markers where present;
- Chinese text-package presence and CJK payload;
- actual .sub-embedded items, weapon mounts, docking ports, automation and support facilities.

A lack of explicit mod references is not proof of runtime compatibility; it is only a lower static collision-risk signal. Runtime/client acceptance remains a separate gate.

## Speed evidence

Do not invent km/h from .sub geometry. Static ranking records:
- engine count;
- engine max-force evidence;
- a size-normalized mobility proxy.

Published speed claims can be retained as metadata but are not treated as measured runtime speed until client testing.
