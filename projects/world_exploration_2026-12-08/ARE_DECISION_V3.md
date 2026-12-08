# Artifacts and Ruins Enhanced decision V3

Target: Barotrauma 1.15.34.1  
Workshop: 3218219821 — Artifacts and Ruins Enhanced

## Decision

**Tier: EXPERIMENTAL_CURRENT_CAMPAIGN_PASS / PUBLIC_FIX_WARNING / CONTENT_PATH_PENDING.**

The earlier machine label `CURRENT_RUNTIME_FAILURE_CONFIRMED` is **superseded and invalid**. It came from an over-broad detector that treated Barotrauma's benign first-run message

`Save folder "...\\Multiplayer" not found. Created new folder`

as a severe failure because it contained the words `not found`.

Run **47985887539** corrected that classifier.

## Correct current runtime result

On Dedicated Server **1.15.34.1**, with MAIN V6 + ARE:
- server started: PASS
- ARE content package loaded: PASS
- fresh campaign created: PASS
- real initial round started: PASS
- round ended normally: PASS
- campaign status remained available: PASS
- severe content/Lua errors: **0**

Machine classification:
- `CURRENT_STARTUP_CAMPAIGN_PASS_PUBLIC_DLC_WARNING_REMAINS`

Evidence:
- `cloud_are_current/ARE_CURRENT_REGRESSION.json`
- run 47985887539

## ARE-specific warning observed

The current round prints:
- `[Artifacts and Ruins Enhanced] WARNING: Item researchdata has multiple Holdable components (Holdable, Throwable).`

This is recorded as a package warning, not a load failure. It needs semantic/gameplay attention only if the research-data item behaves incorrectly in the content-path probe.

## Why ARE does not immediately return to MAIN

Direct evidence now contradicts the simplistic interpretation “Steam says incompatible, therefore current campaign cannot run.” The selected stack **can** create and run a current campaign.

However:
1. the public Workshop page still marks the package incompatible;
2. the author previously acknowledged a post-Home-&-Harbor break and was working on an update;
3. ARE's actual value is in its artifact / ruin / mission / event / generated-ruin content, not merely loading the package;
4. a package can pass initial campaign startup while a rarer generated ruin or artifact path is still broken.

Therefore the next authority is package-specific runtime evidence.

## Current content-path gate

Workflow:
- `world_are_content_probe.yml`

It automatically extracts current ARE:
- representative item/artifact identifiers;
- character species;
- mission identifiers;
- random-event identifiers;
- ARE_Ruin_* module internal names.

Then it:
- instantiates representative items;
- spawns ARE characters;
- checks mission registration;
- triggers current ARE events;
- runs deterministic additional rounds and observes whether ARE ruin modules participate in real generation.

Promotion is decided from that result, not from the outdated false failure label.
