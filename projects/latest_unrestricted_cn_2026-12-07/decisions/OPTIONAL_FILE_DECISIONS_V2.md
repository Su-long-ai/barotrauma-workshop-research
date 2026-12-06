# Optional profile file-level decisions V2

This supersedes description-only language/version judgments for the audited profiles.

## Rule change

For pure text/localization packages, an old `gameversion` attribute is **not** by itself a rejection reason.

The stronger checks are:
1. current root downloads and parses;
2. translation keys are compared against the current root's English keys;
3. visible-key coverage is measured directly;
4. missing keys are patched only when needed;
5. dependencies/load order come from current filelists when available.

## Fully Chinese-closed without new local delta

### Baroverhaul
- root: 3279470465, modversion 1.4.28, gameversion 1.15.34.1
- CN: 3272104490
- current English keys: 1939
- CN covers 1939/1939 visible/current keys = **100%**
- CN has 2 extra historical keys, harmless for coverage purposes
- disposition: Chinese-ready optional overhaul; runtime stack test still required.

### Tactical Sonar
- root: 3755729681, modversion 2.0, gameversion 1.15.33.2
- CN: 3816533832
- current English keys: 102
- CN covers 102/102 = **100%**
- disposition: Chinese-ready optional sonar route despite the translation filelist's old gameversion.

### Barotrauma 3D
- root: 3847199015, modversion 0.1.5, gameversion 1.15.34.1
- CN: 3850639038, gameversion 1.15.34.1
- current English keys: 146
- CN covers 146/146 = **100%**
- disposition: Chinese-ready Windows/client opt-in.

### Real Sonar Community Update
- root: 3846673823, modversion 2.4.0, gameversion 1.15.34.1
- built-in Simplified Chinese: 123/123 current visible English keys = **100%**
- explicit LuaCs dependency is present.
- disposition: Chinese-ready current sonar route, no external CN patch needed.

## Chinese-closed with QYZ local deltas

### BetterHealthUI (Rework)
Before local delta:
- root 2.3.0.2 / game 1.15.34.1
- upstream CN covers 52/54 = 96.2963%
- only missing:
  - return-to-main-menu notice title
  - return-to-main-menu notice body

Local support:
- QYZ BetterHealthUI CN Delta 2.3.0.2
- fills exactly those two keys.

### EK Remastered

Armory 1.0.83:
- built-in Simplified Chinese visible coverage 605/610 = 99.1803%
- QYZ delta adds 5 missing names.

Gunnery 1.0.39:
- built-in Simplified Chinese visible coverage 388/405 = 95.8025%
- QYZ delta adds 17 current 80mm-cannon/grappling-hook strings.

Utilities 1.0.50:
- built-in Simplified Chinese visible coverage 561/563 = 99.6448%
- QYZ delta adds 2 missing strings.

These deltas are text-only and must remain above their roots.

## Not Chinese-ready from current filelist evidence

### EK Definitive
- root 2.6.8 / game 1.15.34.1
- current filelists contain English text but no Simplified Chinese text.
- keep as optional combat route, **not Chinese-first ready** until an exact external/current translation is found or built.

### Combat Overhaul Legacy
- root 1.2 / game 1.15.34.1
- current filelists contain English text but no Simplified Chinese text.
- keep as optional combat route, **not Chinese-first ready** until translated.
- current filelist also carries several optional Above dependencies, including Barotraumatic and the Home & Harbor DLC app id.

### VWO
- root 1.0.421 / game 1.15.34.1
- no separate Text content in current filelist.
- Workshop description credits Chinese translation, but file-level text-key coverage cannot prove it because text may be inline/overrides.
- keep as Chinese-usable candidate pending runtime text spot-check; do not call it 100% localized from this audit alone.

## Neurotrauma CS

- root 2.0.18 / game 1.15.34.1
- CN package 3850130219 1.1.1 / game 1.15.34.1
- CN package carries 1631 Simplified Chinese entries across the base/addon ecosystem.
- its addon dependencies are optional and order Below; they do not authorize auto-enabling every addon.
- root explicitly depends on LuaCs.
- disposition: current and Chinese-ready for base profile, with addon-by-addon admission.

## Advanced AI

See `kubek_cn_audit/KUBEK_CN_AUDIT_V1.json`.

- current root 3.5.0 / game 1.15.34.1
- old Chinese patch covers only 140/298 current English keys = 46.98%
- 158 current visible keys are missing
- this is a substantial translation task, not a tiny delta
- keep route technically preferred; current Chinese closure work is tracked separately.
