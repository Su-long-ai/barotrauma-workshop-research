# Wave6 dedicated runtime evidence V1

GitHub Actions run **47974418989** tested commit `698e87338c711059cbc1adaed195d05493f54838` against the current Barotrauma 1.15.34.1 Dedicated Server.

The workflow downloaded the current Workshop union with dependency closure, materialized QYZ local support packages, started a campaign on Dugong, issued `start`, and required a real **Round started** signal.

| Profile | Server started | Round started | Compile/package errors | Start rejections | Result |
|---|---:|---:|---:|---:|---|
| QYZ_TEST_AI_GEAR_UP_QOL_V1 | yes | yes | 0 | 0 | PASS |
| QYZ_TEST_KUBEK_AI_GEAR_UP_QOL_V1 | yes | yes | 0 | 0 | PASS |
| QYZ_TEST_LET_ME_CRAFT_IT_QOL_V1 | yes | yes | 0 | 0 | PASS |
| QYZ_TEST_63_STACK_QOL_V1 | yes | yes | 0 | 0 | PASS |

Artifact: `qol-wave6-runtime`, ID `16128604793`, SHA-256 `d9e1c920126d264d3ef36c72ad4aa49e36c4221695a3c802a9cc56dcc4e7216e`.

## Interpretation

This closes the current-package **Dedicated Server / package / compile / true round-start** gate for all four Wave6 profiles.

It does not close:
- AI Gear Up: Windows client F6/Shift+profile UI, campaign persistence, actual bot gear/refill behavior, or Kubek behavior ownership.
- Kubek + AI Gear Up: the required `SmarterLoadItems` isolation configuration was not applied by this server-only probe, so no behavioral coexistence claim is made.
- Let Me Craft It: blueprint acquisition/use, five vanilla blueprint-override semantics, or in-game 46/46 Chinese rendering.
- 63 Stack: opt-in talent interaction, persistent ExtraStackSize save/reload and actual container behavior.

No MAIN promotion is made solely from this server evidence.
