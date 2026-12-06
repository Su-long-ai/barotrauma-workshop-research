# Manual Decisions 07 — High-rank rescue and performance closure

A false-positive audit corrected the obsolete classifier: generic Chinese words such as “废弃站点” no longer mean that the mod itself is abandoned, and a product name ending in “Legacy” is not automatically obsolete. Explicit title markers such as [Outdated], [Deprecated], [Legacy], Discontinued and explicit abandonment statements still count.

Important rescued decisions:
- Combat Overhaul Legacy is active and current, but is an alternate full gunplay system rather than part of the selected Enhanced Armaments + EK route.
- 晨星号无畏舰 is a normal Chinese submarine and moves to the vessel library.
- Waifu in the Deep v0.5a is retained only as an older visual alternative; its own description points users to the newer integrated visual pack.
- The old WH40K equipment package points to a newer replacement outside the fixed 1,488 universe, so the old copy is excluded.

Translation improvement:
- The integrated 老虎脱粒机汉化组 patch pack updated on 2026-12-06 and explicitly includes Enhanced Armaments. It is preferred over the standalone EA Chinese patch from 2024. The author says to load it client-side and place it at the bottom of the mod list.

Performance closure:
- Shadow Culling remains the runtime rendering optimization.
- Enhanced Loading is promoted to main because it is current, out of beta, client-side and safe to add/remove.
- Performance Fix is not used first because its author says it is old and benefits may now be small.
- ItemOptimizer is a stage-2 experiment after baseline stability.
