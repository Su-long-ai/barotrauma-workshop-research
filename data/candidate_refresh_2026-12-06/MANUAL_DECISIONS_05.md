# Manual Decisions 05 — Final VERIFY pass

The remaining 26 non-submarine VERIFY items are now resolved into main, optional, hold, support, or drop roles.

## Promoted to the main test stack

- Artifacts and Ruins Enhanced — unique exploration/research value and Chinese localization; test compatibility with the selected world stack.
- toomanybaro — Chinese client-side recipe/usage browser; complements BetterFabricatorUI.
- Simple Scannable Plants — tiny, no-Lua, no-overrides exploration QOL.
- Bullet Collision Fix — low-text support fix explicitly recommended for Enhanced Armaments.

## Kept as test-only AI

- Humanlike AI — low-visible-text behavior layer and the best in-pool alternative after old Smarter Bot AI branches became outdated. It predates Home & Harbor by four days, so actual DLC testing is required before promotion.

## Medical decision

The current official Neurotrauma is Neurotrauma CS, updated 2026-12-05. It has a current C# implementation and better expected performance than the old Lua version, but no base Simplified Chinese translation was found inside the fixed 1,488 universe. The Chinese NT Informative Descriptions and Neurotrauma In-Game Guide are useful companions but do not translate the entire base system. Therefore Neurotrauma remains a separate deep-medical profile rather than the Chinese main profile.

Enhanced Medical Operation is also kept out of the main profile: it broadly rewrites vanilla medical/armor/husk systems, only partially supports bot treatment, and has no Chinese evidence.

## Deliberate optionalization

Immersive Repairs, Acolyte Job, Better Beds, High Difficulty Hunting, cosmetic cloaking, theme/ACG jobs, Deus Ex Machina exosuits, Project Endfield, Twilight Rain, Sandbox tooling and multiplayer editor tooling remain optional. They are not rejected as poor mods; they are excluded from the default core because they strongly alter difficulty/style/balance or are tooling rather than campaign content.

## Explicit main-profile drops

- Enhanced Immersion (Zoom only): legacy module with explicit 2K/4K and stuck-camera issues.
- 地图杂物优化: improves FPS by deleting clutter and natural ruins, which directly conflicts with the chosen exploration/ruin content direction.
