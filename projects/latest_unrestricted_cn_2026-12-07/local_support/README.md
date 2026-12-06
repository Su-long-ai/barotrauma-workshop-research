# QYZ local Chinese delta patches

These are **local support mods**, not Workshop releases.

They only fill text keys proven missing by file-level comparison against the current roots:
- Enhanced Armaments 1.45 / game 1.15.34.1
- Barotraumatic 1.0.282 / game 1.15.34.1

## QYZ EA CN Delta 1.45
Requires and loads above:
- Enhanced Armaments (2764968387)
- Enhanced Armaments个人完全汉化 (3736991687)

Adds exactly the 25 current root keys missing from the external Chinese patch.

## QYZ Barotraumatic CN Delta 1.0.282
Requires and loads above:
- Barotraumatic (2518816103)
- Barotraumatic汉化 (3073925793)

Adds 40 visible/non-empty current root keys missing from the selected Chinese patch. Three current English keys are intentionally empty and are not duplicated.

## Maintenance rule
Regenerate the diff after either root or upstream translation updates. Do not merge these deltas into the upstream mods or claim them as upstream releases.


## Kubek 3.5

**Active package:** `QYZ_Kubek_CN_Full_3.5.0` / package name `QYZ Kubek CN Full 3.5.0`.

This is the installable behavior-neutral package: exactly 298/298 current Kubek 3.5 XML text keys and no Lua/C#/DLL code.

`QYZ_Kubek_CN_Delta_3.5.0` is a build-stage/source delta used to construct the full package. **Do not install it together with the full package.** The older Workshop Chinese patches contain Lua module replacements from earlier Kubek versions and are intentionally not required by the active V3 profile.
