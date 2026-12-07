# Military 7033 leak scan V1

Date: 2026-12-08  
Authority: global integration successor audit  
Source universe: `projects/latest_unrestricted_cn_2026-12-07/triage/ALL_7033_TRIAGED.csv`

## Purpose

The military route did strong file-level work, but its initial funnel inherited the older 1,488 dual-board pool plus targeted supplements. This scan asks a narrower question: **does the later 7,033-object unrestricted discovery contain military/arsenal/logistics candidates that never entered the military route's deep-audit tables?**

This is a leak scan, not a restart. Existing military decisions remain authoritative until a new candidate beats them on global value.

## Method

- Start from all 7,033 triaged Workshop objects.
- Exclude IDs already present in the route's core candidates, supplemental frontier and second-wave roots.
- Rank remaining objects by military semantics in title/description/tags (weapons, armory/arsenal, ammo, armor, turret/gunnery, firearms, combat equipment), then retain triage/adoption/recency/Chinese signals.
- Penalize stale, support-only and broad total-conversion surfaces.
- Manually remove obvious obsolete/unlimited-ammo/translation-only/decorative noise from the first-pass ranking.

The first semantic pass still produced hundreds of weak hits, so only globally useful successors are retained below.

## Priority A — audit next

| Workshop ID | Candidate | Why it survived the leak scan | Main gate |
|---:|---|---|---|
| 3046745287 | A Bit More Turrets | ~51k lifetime subscribers; post-companion/current discovery; focused turret expansion rather than another whole armory | exact EA/Ssparky/Tide/EK turret ID+Override diff; Chinese; current runtime |
| 3827418650 | Submarine Ammunition Plus+ | current post-companion candidate; ship-ammo expansion; description says 1.15.33.2+ and built-in C# plugin path, no LuaCs requirement | current binary/API audit; Ssparky/EA/Tide ammo overlap; server+client |
| 3775372699 | Auto Ammo Recycling | ~1.8k lifetime subscribers; directly improves large-ammunition logistics by adding automatic empty-box recycling | order/AI overlap with Kubek; fabrication/deconstruction economy; runtime |
| 3840146477 | T.S.M附属_特殊武器改造升级配方 | Chinese-first; closes a concrete TSM special-weapon progression gap instead of adding a duplicate arsenal | TSM/EA recipe IDs; upgrade economy; exact current version |
| 3829320891 | AI Turret Range Control / 更好的AI炮手 | current Chinese candidate; tunable AI turret sight/fire range is relevant to the stronger-enemy/stronger-player fleet goal | Kubek/turret-AI ownership; hotkeys/settings; C# runtime/perf |
| 3846608775 | 轨道炮自切弹药 / railgun shoot select | current Chinese QOL for railgun ammunition selection; narrow operational value rather than content bloat | loader/wiring assumptions; hotkeys; Ssparky/EA/Tide compatibility |
| 3115433575 | Handheld railgun / 手持轨道炮 | ~11.8k lifetime subscribers; Chinese; focused high-power personal weapon niche | EA/Tide functional duplication, balance and recipe/economy |
| 3049056253 | EK Armory 重製版-搬砲彈 | ~6k lifetime subscribers; focused EK-route ammunition inventory convenience | EK alternative-route only; inventory/economy balance; version |
| 3630177833 | JiuZhou Arsenal Rebalance (Compatible with TSM) | ~12.9k lifetime subscribers; post-companion and explicitly TSM-oriented | large-route alternative, not additive default; Chinese/runtime/override breadth |

## Priority B — alternative-route or niche research

| Workshop ID | Candidate | Reason to keep | Why not Priority A |
|---:|---|---|---|
| 3740365255 | F-14A Tomcat Arsenal / 雄猫武库 | 2.7k lifetime subscribers; weapons/equipment/gameplay/C# surface and Chinese branding | broader C# system; needs route-level comparison, not additive assumption |
| 3533267028 | SHELLSHOCK | current weapons/equipment candidate spanning multiple firearm classes | likely large overlap with EA/Tide; language and current package audit needed |
| 3567252615 | 焚燃 | current Chinese weapons/armor/combat content with active development signal | broad mixed scope; must prove distinct value beyond EA/SAFS |
| 3713650073 | RE: Stolaire's Armory | current overhaul of vanilla handheld weapons/explosives | overhaul semantics compete with EA; treat as alternative route |
| 3756717254 | Real Firearms: Escape From Europa | ~2k subscribers; substantial tactical firearms/gameplay system | total gameplay/loot-survival layer; high systemic overlap |
| 3264902533 | Blacksea Armory New Abyss | substantial established armory lineage | older/highly systemic route; unstable/broad scope per description |
| 3821838224 | MOK's CSS Weapon Pack | current multi-firearm pack | no Chinese evidence and likely lower marginal value |
| 3559363358 | 多弹药突击步枪 | Chinese multi-ammo weapon concept | small/niche; must beat existing EA/Tide weapon breadth |
| 3813087611 | 更大容量的弹药箱 - TSM适配 | Chinese TSM ammo-capacity extension | progression/balance impact may outweigh convenience |
| 3655549606 | ExoMaiden Exosuit companion | Chinese exosuit companion + melee/spotter weapon concept | companion/AI semantics outside normal additive military layer |

## Explicit low-priority / noise examples

Do not spend deep-runtime budget first on:
- abandoned EK turret/ammo forks;
- unlimited-ammo patches;
- old THG/EK compatibility fragments whose parent route is not selected;
- translation-only rows;
- decorative armory assemblies;
- DDA add-ons while DDA itself remains VCE-blocked;
- no-guns/no-armor strip-down variants unless a future alternative route specifically needs them.

## Consequence for military-route closure

The previous military MAIN/hardening result remains valid, but **the military route is not 7,033-closed yet**.

Successor order:
1. audit Priority A against the current EA + SAFS + AdvancedArmor + Ssparky + Ammo Storage MAIN;
2. promote only candidates with distinct net value;
3. keep route-wide alternatives isolated rather than stacking them;
4. rerun composed military + COMBAT + FLEET gates only for winners.

The scan is intentionally narrow: it does not reopen broad Workshop discovery and it does not invalidate the already completed military hardening.
