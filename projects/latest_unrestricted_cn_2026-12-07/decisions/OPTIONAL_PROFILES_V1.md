# Optional profiles V1

Profiles preserve strong mods that should not be forced into the neutral default.

## MEDICAL_NTCS

Purpose: deep medical gameplay.

Enable:
- 3744761298 Neurotrauma CS
- 3848073208 NeurotraumaCS汉化补丁 (current candidate, updated 2026-12-02)

First isolation test:
- temporarily disable Enhanced Armaments 2764968387 and its Chinese patch;
- keep LuaCs;
- keep the neutral world/QOL spine.

Reason: NTCS explicitly says old Neurotrauma add-ons are incompatible and old XML/Lua patches are case-by-case. The currently discoverable EA+Neurotrauma patches do not yet provide enough evidence of a true NTCS port. Test NTCS cleanly first, then test NTCS+EA without a patch, then only adopt a bridge that is proven NTCS-aware.

Optional NTCS extensions are admitted one-by-one after the base medical profile passes. The new C# addon ecosystem is active and should be preferred over old Lua-era addons.

## AI_ADVANCED

Purpose: bots that can replace more human crew work.

Enable:
- 3822006749 Advanced AI - Smarter Bots

Technical state:
- current root is KAIO 3.5.0 for Barotrauma 1.15.34.1;
- requires LuaCs with C# enabled;
- explicit Home & Harbor support;
- explicit integration with Enhanced Armaments and Neurotrauma CS;
- other crew-AI overhauls should be disabled.

Language state:
- HOLD for the Chinese-first release until a current 3.5.x Simplified Chinese path is verified.
- The old author-linked CN patch targeting 3.2.10 / 1.13.5 is not evidence of current coverage.

## SONAR_REAL

Purpose: immersive/hardcore sonar.

Enable:
- 3846673823 Real Sonar (Community Update)

Disable:
- 2936760984 original Real Sonar
- other sonar replacements during the first test.

Why Chinese-usable:
- Community Update preserves the original content/localizations while porting API hooks to 1.15.33.2+.
- Original Real Sonar integrated Simplified Chinese in its 2024 maintenance update.

Order rule:
- LuaCs first;
- Real Sonar Community Update above mods that replace nav-terminal / sonar UI or sounds.

## SONAR_TACTICAL

Alternative to SONAR_REAL:
- 3755729681 Tactical Sonar [beta]
- 3816533832 Simplified Chinese patch

Do not enable both sonar routes for the first comparison.

## CLIENT_3D

Enable on clients that want it:
- 3847199015 Barotrauma 3D
- 3850639038 Barotrauma 3D 汉化补丁

Facts:
- Windows only;
- Barotrauma 1.15+;
- uses the built-in plugin loader, no LuaCs dependency;
- multiplayer players without it can remain 2D;
- materially heavier than 2D and still an early version.

Therefore it stays client opt-in even if it passes.

## CLIENT_HEALTH_UI

Enable:
- 3231293294 BetterHealthUI (Rework)
- 3638836658 BetterHealthUI (Rework) CN Patch

Order: root then CN patch.

State: optional test, not default until recent 1.15/C# issue reports are cleared locally.

## WEAPON_EK_DEFINITIVE

Enable:
- 3454053631 EK Mods - Definitive Edition

Disable:
- Enhanced Armaments route
- all EK Remastered modules

Reason: Definitive explicitly forbids other EK versions and its balance is distorted by EA penetration changes.

## WEAPON_EK_REMASTERED

Enable modularly:
- 2995424153 EK Armory Remastered
- 3000949045 EK Gunnery Remastered
- 3008781099 EK Utilities Remastered
- current EK Dockyard Remastered branch

Important:
- EK Gunnery Remastered contains complete Simplified Chinese.
- If Barotraumatic is enabled, EK Utilities Remastered must be above Barotraumatic.
- Do not combine with EK Definitive.

## WEAPON_COL

Enable:
- 3028141718 Combat Overhaul Legacy

Disable other broad combat overhauls for the first test.

COL remains a valid active route despite its name; the author lists Barotraumatic as a good pairing.

## BAROVERHAUL

Enable:
- 3279470465 Baroverhaul
- 3272104490 Simplified Chinese localization

Keep Barotraumatic; author explicitly says compatible.

Test separately before promoting into the neutral default because Baroverhaul touches talents, items, weapons, factions, events and missions at once.

## PERFORMANCE_AGGRESSIVE

Benchmark alternatives, do not stack blindly:
- 3618710101 PerformanceEnhancement
- 3629459376 ProjectEP
- 3617551399 EntityDisableDistance
- 2954718814 remove particles

Neutral default keeps Rebound Guard + Shadow Culling + Enhanced Loading until profiling proves a better combination.
