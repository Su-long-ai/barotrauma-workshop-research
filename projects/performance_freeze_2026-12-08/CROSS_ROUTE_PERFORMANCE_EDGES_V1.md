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

## Hostile ecology route

### Adaptive Europa — 3810623890

Latest global-compat runtime evidence (newer than the earlier 30-Crawler pilot):
- COMBAT baseline Windows dedicated startup: PASS;
- COMBAT + Adaptive Europa startup: PASS;
- Linux PTY performance A/B: 60 Crawlers, 120 seconds per run, two runs per arm, alternating order COMBAT#1 -> ADAPTIVE#1 -> ADAPTIVE#2 -> COMBAT#2;
- COMBAT aggregate CPU mean: 6.998%; p95: 12.496%; RSS mean: 1,548,611 KiB; RSS peak: 1,554,872 KiB;
- Adaptive aggregate CPU mean: 7.502%; p95: 22.492%; RSS mean: 1,754,630 KiB; RSS peak: 1,768,600 KiB;
- Adaptive / COMBAT ratios: CPU mean 1.072; CPU p95 1.800; RSS mean 1.133; RSS peak 1.137.

The earlier 30-Crawler pilot (mean 1.349 / p95 1.400) is superseded for current decision-making by this larger, repeated alternating-order run.

Interpretation:
- Adaptive's latest measured cost is much smaller in CPU mean than the pilot, but materially worse in tail CPU and memory;
- this pattern points to burst/AI-event pressure rather than a uniform 35% CPU tax;
- it is still not an automatic rejection because the tactical-adaptation role is unique;
- promotion should budget p95/tail and RSS, not only average CPU.

Next performance profiles:
- H00 COMBAT baseline;
- H01 H00 + Adaptive Europa;
- H02 H01 + Rebound Guard;
- use the same 60-Crawler / 120-second / two-repetition alternating-order harness so H02 answers whether Rebound's event/network/index fast paths reduce Adaptive's tail cost rather than comparing unlike workloads.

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
