# Astrobiology G3 negative evidence import — 2026-12-09

This is evidence preservation only. No gate is promoted and no runtime is repeated.

GitHub Actions run `48135300919` exercised the existing natural-generation G3 probe with Barotrauma 1.15.34.1. Eleven real rounds reached round start with Astrobiology, Barotraumatic, LuaCs and the observation-only probe loaded. The run reported zero severe/runtime material errors, but every observed target list remained empty; the twelfth sample did not complete before the job failed the proof condition.

The static target inventory contains seven Astrobiology species and found no authored-event species references for those targets. Therefore the result is valid `G3=NOT_PROVEN`, not a harness/environment failure and not a Mod failure.

Next action is **not** to repeat the same 12/24/48 blind seed sweep. The world route should first trace Astrobiology's actual spawn/trigger path, then design a runtime probe that exercises that path. Exact-B0 G6 is already PASS_PROFILE via run `48139473724`; ClientGate remains separate.
