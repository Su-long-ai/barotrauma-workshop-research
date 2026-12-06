# Optional file-level decisions V3

Target: Barotrauma 1.15.34.1, Simplified-Chinese-first.

This supersedes the V2 decision layer where it conflicts with newer file-level/runtime evidence.

## Active language architecture

### Neutral root
- Enhanced Armaments 1.45: upstream CN + QYZ 25-key delta = 100% current visible XML text.
- Barotraumatic 1.0.282: upstream CN + QYZ 40-key delta = 100% current non-empty visible XML text.

### BetterHealthUI
- root 2.3.0.2 / 1.15.34.1.
- upstream CN covers 52/54 current visible keys.
- QYZ 2-key delta closes exactly the remaining keys.
- unified validator: 100%, no overlap, no extra.

### EK Remastered
- current Armory / Gunnery / Utilities are all 1.15.34.1-era packages.
- current built-in CN is already nearly complete.
- QYZ deltas close exactly:
  - Armory: 5 visible keys;
  - Gunnery: 17 visible keys;
  - Utilities: 2 visible keys.
- unified validator: 100%, no overlap, no extra.
- terminology aligned to existing EK translations: 追踪弹 / 榴霰弹 / 装弹器 / 枪手无人机 / 步行无人机.
- preferred Chinese EK route over EK Definitive for this one-day release.

### Neurotrauma CS
- root 2.0.18 / 1.15.34.1.
- current C# translation package covers 797/819 current visible root keys.
- QYZ 22-key delta closes the remaining current keys.
- unified validator: 100%, no overlap, no extra.
- current C# translation's addon dependencies are optional; do not auto-enable all addons.

### Combat Overhaul Legacy
- root 1.2 / 1.15.34.1.
- best current standalone CN base is 3775883833.
- current root contains some live text keys in a non-English/mixed-language source file; validators use the union of current root text keys rather than pretending only the explicit English file is authoritative.
- QYZ 30-key delta closes the current visible root surface.
- unified validator: 100%, no overlap, no extra.
- still a high-overlap gameplay route and should be tested isolated before adding Barotraumatic/T.S.M.

### Kubek Advanced AI
- root 3.5.0 / 1.15.34.1.
- current XML/localization surface: 298 keys.
- older Workshop Chinese packages are **not** active dependencies because the newer 3.3.1 translation contains 20 Lua files and redirects Kubek modules to translated copies from an older root.
- active language package is `QYZ Kubek CN Full 3.5.0`:
  - 140 current keys safely reused from the newer 3.3.1 Chinese translation;
  - 158 current 3.5-only/missing keys supplied by the QYZ delta;
  - exactly 298/298 current root keys;
  - missing 0, extra 0, placeholder errors 0;
  - no Lua/C#/DLL code.
- therefore the active Kubek profile preserves all AI behavior from the current 3.5 root.
- current-source code overlay research exists separately for hardcoded GUI strings; it is not required for the active profile.

### Real Sonar / Tactical Sonar / Barotrauma 3D / Baroverhaul
- Real Sonar Community: current built-in Simplified Chinese is exact for its audited 153-key text surface.
- Tactical Sonar: selected CN patch closes the current audited root text surface.
- Barotrauma 3D: current patch closes 146/146 current keys.
- Baroverhaul: selected CN patch closes the current audited root text surface.

## EK Definitive

Keep in the Steam collection, but deprioritize for the Chinese-first active test set.

Cleanly reusable current Chinese from the broad Tiger translation aggregate reaches only roughly the high-80% range of the current EK Definitive visible surface, leaving hundreds of keys. Pulling the broad aggregate directly would also contaminate dependency closure with unrelated gameplay roots.

Global-benefit decision:
- do not spend the one-day budget manually translating hundreds of EK Definitive strings;
- retain EK Definitive as a strong optional route;
- use EK Remastered as the currently better-maintained Chinese-first EK test route.

## Definition-overlap risk tiers

These counts are **new shared active definition identifiers vs neutral V3**, not automatic incompatibility.

Tier A / zero new overlap:
- Kubek: 0
- Tactical Sonar: 0
- BetterHealthUI: 0
- Barotrauma 3D: 0

Tier B / small overlap:
- Real Sonar Community: 5
- Neurotrauma CS: 13
- EK Definitive: 20
- EK Remastered: 26

Tier C / high overlap:
- VWO: 85
- Baroverhaul: 86
- COL: 158

High-overlap routes are tested isolated first; they are not discarded for overlap alone.

## Active profile authority

Use `profiles/ACTIVE_PROFILE_INDEX_V3.*`.

First-choice sequence:
1. NEUTRAL
2. BETTER_HEALTH_UI
3. KUBEK
4. TACTICAL_SONAR
5. BAROTRAUMA_3D
6. REAL_SONAR
7. NTCS_ISOLATED
8. EK_REMASTERED
9. VWO_ISOLATED
10. BAROVERHAUL_ISOLATED
11. COL_ISOLATED

Older V1/V2 profiles not in the active index remain useful as history or second-stage integrated tests, but are not the primary local handoff.

## Validation state

Strict profile validation currently passes across the neutral V3 and all audited V2/V3 profile files:
- required Workshop dependencies present;
- declared Below/Above ordering satisfied;
- LocalMod names resolve exactly;
- mutually exclusive major weapon/sonar route sanity checks pass.

Remaining meaningful gate is runtime behavior, not static package syntax.
