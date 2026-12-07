# Hostile Ecology Shared AI Hook Semantics V1

Target: Barotrauma 1.15.34.1
Baseline: Barotraumatic + Kubek Advanced AI

This note refines static "same method" collisions into actual semantic risk. Sharing a method name is not automatically a conflict.

## Turret.CrewAIOperate — Enhanced Pirates + Kubek

**Result: structurally composable; behavior smoke still required.**

Enhanced Pirates installs an **After** hook and explicitly uses it only as an observation signal:
- records which enemy character is actually operating which turret;
- expires the state after 2.5 seconds;
- records whether a current target is within the aiming arc;
- does not replace the original return value.

Kubek installs a **postfix** on the same method. Its top-up logic only enters when:
- top-up feature is enabled;
- character exists;
- the turret currently has no target;
- cooldown elapsed;
- operator is a live bot crew member with an actual operate-weapons order.

The two patches therefore do not compete for method execution or return value. The remaining risk is secondary behavior (for example top-up movement affecting EP's short-lived “standing by” state), not a hard patch collision.

Recommended status: lower from generic HIGH patch-collision fear to MEDIUM behavior gate.

## AIObjectiveLoadItem.IsValidContainable — Enhanced Pirates + Kubek

**Result: real semantic overlap; compatibility rule required.**

Both packages install **Before** patches and both can set `PreventExecution=true` and return their own candidate decision.

Enhanced Pirates uses this to customize enemy battery/oxygen loading and prioritizes partially depleted resources that need refill.

Kubek's SmarterLoadItems performs the same class of override for configured refiller-tag load types and additionally applies its own minimum-condition/equipability rules.

This is not safely resolved from startup or hook registration. If both recognize the same target-container tag, whichever Before patch establishes the effective result/order can change which item the bot selects.

The exact configured domains are now confirmed to be identical in both packages:
- battery: item `mobilebattery`, containable `mobilebattery`, refiller `batterycellrecharger`;
- oxygen: item `refillableoxygensource`, containable `oxygensource`, refiller `oxygentankrefiller`.

Therefore this is not merely theoretical overlap.

Chosen stack ownership:
- **Kubek owns battery/oxygen AIObjectiveLoadItem selection and refill policy.**
- EP's battery/oxygen active-load table is left empty in the collection compatibility copy, making its two battery/oxygen hooks no-ops.
- EP's independent IdleScheduler weapon-ammo restock remains enabled.
- No other EP crew/turret/scaling behavior is disabled.

This is implemented by `scripts/patch_hostile_ai_stack_11534.py` and is validated separately before promotion.

## ShipCommandManager.UpdateNavigation — Enhanced Pirates + Adaptive Europa

**Result: both load; final navigation state can silently compete.**

Enhanced Pirates:
- Before hook can completely suppress vanilla navigation while retreating and steer directly away from the enemy;
- otherwise can promote enemy submarines into earlier aggressive pursuit or targeted patrol;
- After hook can initiate ramming for selected ship roles/tiers.

Adaptive Europa normal-pirate logic:
- runs After;
- skips Adaptive's special raider submarine;
- on aggressive approach, selects a learned safer flank and writes the tactical course;
- once the flank is reached, deliberately yields back to vanilla attack behavior.

Adaptive Europa raider logic:
- runs After for its owned raider submarine during lurk/approach/retreat;
- explicitly clears ram timer;
- sets tactical target / maintained position / autopilot for stealth boarding behavior.

The clean Windows EP+Adaptive startup proves coexistence at load level. The semantic concern is narrower:
- normal hostile subs: EP pursuit/ram and Adaptive flank approach may be complementary but ordering must be observed;
- Adaptive special raider: its state machine should have authoritative navigation ownership. Generic EP tactics should not ram or redirect that submarine while the raider phase is active.

Adaptive exposes an explicit ownership predicate: `AdaptiveEuropaRaiders.Owns(sub)` is true only for its current special Raider while phase is not `none`.

Chosen compatibility strategy is therefore a **narrow ownership exclusion**:
- EP `navBefore` and `navAfter` return immediately only while Adaptive explicitly owns that special Raider submarine.
- EP scaling/crew/turret systems remain enabled.
- EP normal-hostile-sub pursuit/retreat/ram remains enabled.
- Adaptive's normal pirate flank post-processing remains available for non-Raider enemies.

This guard is implemented by `scripts/patch_hostile_ai_stack_11534.py`; the stack is smoke-tested separately.

## XCOM AI

XCOM Alien Intelligence remains isolated from the default stack even after its compile issues are repaired:
- Kubek shares combat/crew AI targets;
- Adaptive shares EnemyAIController.Update / HumanAIController.Update;
- Adaptive raider boarding also relies on a HumanAIController.Update After hook.

This is a broad AI-controller ownership conflict, unlike the narrow EP/Kubek turret overlap.

## Practical ordering

Current evidence supports:
- keep Kubek baseline;
- keep patched Enhanced Pirates as MAIN intent;
- keep Adaptive as MAIN performance/behavior-gated;
- do not reject the stack merely because hooks share names;
- add compatibility only where two patches actually claim the same decision domain.
