# Astrobiology natural G3 runtime diagnosis — 2026-12-09

## Current Workshop facts

Current Workshop item **3745737955** manifest is `1483008158894660746` (2026-12-03 16:20:16 in DepotDownloader output).

The current authored master EventSet is already:

- `identifier=astrobiology_fauna_additive_master`
- `chooserandom=false`
- `allowatstart=true`
- `additive=true`
- `selectalways=true`
- `campaign=true`

Therefore the temporary hypothesis that a missing `campaign=true` excluded Astrobiology from campaign rounds is **false for the current Workshop bytes**. No compatibility patch/support package is required for that attribute.

The generated-support builder now records `support_required=false` when it sees this upstream state.

## Authored runtime gates

The current authored child milestones are:

| EventSet | MinDistanceTraveled | MinMissionTime |
| --- | ---: | ---: |
| astrobiology_milestone_prealpha | 0.15 | 120 s |
| astrobiology_milestone_alpha | 0.40 | 300 s |
| astrobiology_milestone_beta | 0.60 | 480 s |
| astrobiology_milestone_gamma | 0.80 | 720 s |

Barotrauma 1.15.34.1 `CanStartEventSet` uses:

`(distanceTraveled < MinDistanceTraveled) AND (roundDuration < MinMissionTime)`

as the blocker. In other words, **either** the route-distance threshold **or** the mission-time threshold can open the child set.

The six-seed matrix run **48151231475** is retained as a clean negative sample:
- 6/6 campaigns infrastructure-clean;
- no event/spawn command;
- no severe errors;
- the harness moved the main submarine to nominal 20/45/65/82% straight-line positions;
- 0/6 Astrobiology CharacterList hits.

It does **not** prove the mod is broken because the old harness did not observe EventManager's internal `distanceTraveled`; straight-line interpolation is not guaranteed to equal the engine pathfinder's route-length fraction. Each milestone was also held only briefly, so the time fallback was not reached.

## Current decisive gate

The next gate is observation-only EventManager runtime evidence, not another blind seed matrix.

Actions workflow: `world_astrobiology_eventmanager_runtime.yml`

It records:
- EventManager `roundDuration`;
- internal pathfinder-derived `distanceTraveled`;
- `eventCoolDown`;
- `eventThreshold` and current intensity;
- Astrobiology pending EventSets;
- Astrobiology active events;
- CharacterList target species.

The run moves the main submarine to nominal 20%, then observes through 130 seconds. It issues no event/spawn/monster command.

Interpretation:
1. if internal distance reaches >=0.15 and the prealpha set leaves pending, G3 should be observable without waiting 120 s;
2. if internal distance remains <0.15, the 120 s time fallback is the authoritative trigger;
3. if the set is pending after both conditions are open, cooldown/intensity state identifies the blocker;
4. if an Astrobiology event becomes active but no target Character appears, investigate MonsterEvent spawn placement/state rather than EventSet selection.

Do not add a compatibility mod until this observation proves a real current-version defect.
