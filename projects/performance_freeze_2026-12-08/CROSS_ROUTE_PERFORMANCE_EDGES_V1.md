# Cross-route Performance Edges V1

Target: Barotrauma 1.15.34.1.

This document imports only performance-relevant evidence from the current QOL and hostile-ecology workstreams. It does not replace their functional decisions.

## QOL route

### Crew Health Display — 3715230190

Current QOL decompile audit finds:
- CharacterHUD.Draw patch;
- GameScreen.Update access/patch surface;
- Character.Remove;
- GameSession.StartRound;
- Character Editor Draw/Update paths.

Performance implication:
- client-only cost is expected to scale with visible/managed crew count;
- it overlaps the same frame/update envelope used for client performance measurement even though it does not own MapEntity.UpdateAll;
- its isolated promotion gate must include P05 + Crew Health Display client frame-time and repeated StartRound testing.

Disposition here: PERFORMANCE-CONDITIONAL OPTIONAL.

### ConditionBarsForInteractionLabels Fixed — 3847124130

Current QOL source audit finds a narrow DrawLabelForItem / interaction-label surface, no MapEntity or Item global update replacement, no independent global hotkey loop.

Disposition here: LOW expected performance interference; ordinary client draw regression gate is sufficient unless runtime evidence says otherwise.

### BetterFabricatorUI — 2811300302

Current QOL decision records a Fabricator UI/filter-only client C# Harmony surface and inherited client pass.

Disposition here: LOW expected simulation interference; keep UI-specific frame/large-list benchmark.

### More Informative Descriptions — 3647060108

Current package has 11 Lua hooks and 9 patch targets. Even though the role is UI/description, the surface is broad enough that it should not be included in a "neutral performance witness" profile without its own control.

Disposition here: OPTIONAL / observation-noise gate.

## Global MAIN shared hotpaths

The latest global-compat Harmony audit finds two performance-relevant shared targets inside the actual MAIN/FULL content stack:

| Target | Mods | Shape | Risk |
|---|---|---|---|
| `GameScreen.Update` | T.S.M MISSIONS 2852411866 + Rebound Guard 3848036735 | T.S.M Postfix + Rebound Transpiler | MEDIUM_HIGH |
| `GameSession.EndRound` | T.S.M MISSIONS 2852411866 + Rebound Guard 3848036735 | T.S.M Prefix + Rebound Transpiler/finalizer-owned cleanup | MEDIUM_HIGH |

Neither shared target currently has a Prefix owner proven to skip the original method, so this is not a hard conflict by itself.

However, Rebound's current implementation deliberately checks for foreign patches around several protected fast paths and can fail closed to vanilla/original behavior. Runtime closure now exists for the current generated FULL profile:
- T.S.M + Rebound complete two StartRound -> EndRound cycles;
- no material errors;
- Level unloads after both EndRound calls;
- Rebound feature state after simulation is the same as C06: 18 installed + the same 3 known fail-closed paths;
- no additional fallback was introduced by the shared GameScreen.Update / GameSession.EndRound ownership.

This edge therefore moves from "pending interaction proof" to **observed compatible in the current FULL server profile**. It must be reopened if FULL membership or either mod version changes.

## Shadow Culling / Rebound client render ownership

The exact packages share one important client render target:

- Shadow Culling 3.2.3 patches `LightManager.UpdateObstructVision` with both a Finalizer and a Transpiler as part of its LOS/culling implementation.
- Rebound Guard's `RenderAllocationFixes` also has a LOS-array transpiler for `LightManager.UpdateObstructVision`.
- Rebound explicitly calls `PatchSafety.HasForeignPatch(target)` before installing each render-allocation transpiler and logs `other patch on it` instead of stacking onto a foreign owner.

In the current generated CORE/FULL/COMBAT/FLEET order, Shadow Culling precedes Rebound Guard. Therefore the expected current composition is:

1. Shadow owns the LOS/culling patch surface;
2. Rebound detects the foreign owner and intentionally does **not** install its LOS vertex-array allocation sub-optimization;
3. Rebound's other independent client optimizations remain eligible.

A real Windows 1.15.34.1 client report matches this expected shape: the LOS-vertex render allocation part was skipped because another patch owned the method, while Rebound's ragdoll-joint and limb-tint render-allocation fixes plus the broader client fast paths installed.

Disposition: **EXPECTED FAIL-CLOSED OWNERSHIP, not a hard conflict** for the current load order.

This also means client A/B results must not claim the full standalone Rebound render-allocation feature set when Shadow Culling is active. Reversing load order, changing either package version, or adding another `UpdateObstructVision` owner reopens this edge.

## Hostile ecology route

### Adaptive Europa — 3810623890

The current global-compat 60-Crawler benchmark is **not accepted as a promotion-quality performance result**.

Audit of its raw per-second samples found a lifecycle confound:
- both COMBAT runs spent the first ~60 seconds around 10–11% CPU, then fell toward ~0–2%;
- Adaptive #1 spent the first ~60 seconds around 19% CPU, then likewise collapsed toward idle;
- Adaptive #2 collapsed even earlier;
- the harness proved only that the round started, not that the round remained active for the 120-second measurement window;
- the main submarine was not protected, so a hostile-pressure-induced round end / inactive world is a plausible mechanism for the idle tail.

Therefore the previously reported aggregate ratios (including CPU mean 1.072 and p95 1.800) are retained only as **invalidated provenance**, not as current performance evidence. The earlier 30-Crawler pilot is also insufficient for promotion.

The corrected benchmark must:
1. use a real PTY;
2. enable cheats and `godmode_mainsub` after round start;
3. continuously drain console output while sampling;
4. fail the run if `Round ended.` appears during the measurement window;
5. periodically prove the world remains active (for example `showseed` must not report `No level loaded.`);
6. use identical actor count, duration and run ordering across COMBAT / Adaptive / Adaptive+Rebound.

Until that corrected run completes, Adaptive Europa is **PERFORMANCE-GATED with no accepted quantitative overhead figure**.

Next performance profiles:
- H00 COMBAT baseline;
- H01 H00 + Adaptive Europa;
- H02 H01 + Rebound Guard;
- 60 Crawlers / 120 seconds / two repetitions per arm / symmetric order, with main-sub godmode and active-round watchdog.

### Hostile EndRound patch cluster

Current hostile exact-hook audit finds GameSession.EndRound patches in:
- 3797834409 — XCOM Alien Intelligence / NpcCover;
- 3428506670 — XCOM:TFTA support code;
- 3844806077 — Fake Mission / Intrigue patches.

This matters even if the performance trio passes isolated Start->End->Start.

Rule:
- any final profile containing one or more of these candidates needs a full-stack transition profile;
- if several are present together, EndRound ordering/cleanup is a HIGH interaction surface;
- failure must be localized by removing one EndRound owner at a time, not attributed to the performance trio by default.

### Kubek / hostile AI overlap

The hostile route records shared AI surfaces between Kubek 3822006749 and other hostile-human/alien AI candidates, including HumanAIController.Update and AIObjectiveCombat methods.

Performance implication:
- AI cost and lockstep update pressure can dominate before generic engine optimization matters;
- performance benchmarks must match actor count and AI stack, otherwise an optimizer comparison is confounded by different hostile behavior.

### Enhanced Pirates / large hostile-human profiles

The route explicitly warns that large hostile-sub/AI populations are performance-sensitive. Current repaired compatibility work is progressing separately.

When the patched route becomes runtime-valid, add:
- matched hostile crew counts;
- matched enemy-sub count;
- Rebound Guard server network/event metrics;
- no-Rebound control.

The goal is to measure whether Rebound's event/position/index paths pay for the extra hostile population, not just whether the server starts.

## Full-collection implication

The safe-performance ladder P00-P05 remains useful for optimizer isolation, but final promotion requires two additional layers:

1. **CONTENT-STRESS** — representative large submarine, high item/projectile count, hostile AI/event load.
2. **FULL-TRANSITION** — selected QOL + hostile/world/mission lifecycle patches through StartRound -> EndRound -> second StartRound.

A clean P05 result does not automatically clear unrelated EndRound, AI, HUD or mission lifecycle patches.

The previous user-observed complete freeze remains F0 / UNATTRIBUTED. None of these cross-route overlaps is treated as causal without a reproduced marker.


## Accepted 60-Crawler pressure result — Adaptive route

Authority: `adaptive_rebound_perf_v1/RESULT.json`.

The corrected fixed-seed, active-round, symmetric two-repeat benchmark shows:
- Adaptive vs COMBAT: CPU mean 1.597x, CPU P95 1.553x, RSS mean 1.022x;
- Adaptive + Rebound vs Adaptive: CPU mean 0.955x, CPU P95 0.915x, RSS mean 0.981x.

This is a workload trade-off, not an automatic rejection rule. Adaptive adds gameplay/content work and therefore costs CPU in this scene. Rebound measurably recovers part of that cost but does not make the Adaptive route performance-neutral.

The old 120-second result is invalid and is not authority.
