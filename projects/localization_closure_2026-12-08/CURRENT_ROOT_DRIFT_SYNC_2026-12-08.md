# Current-root translation drift synchronization — 2026-12-08

Authority: compat/global-adversarial-2026-12-08.

- Kubek/Advanced AI 3822006749: root is 3.5.5 / game 1.15.34.1. QYZ Kubek CN Full 3.5.5 carries 309/309 current English keys, missing=0, retired=0, placeholder_errors=0, contains no code.
- Enhanced Armaments 2764968387: root is 1.46 / game 1.15.34.1. Drift audit found 29 current visible items requiring delta refresh; QYZ EA CN Delta 1.46 closes missing names/descriptions to zero, text-only with no gameplay definitions.
- Old 3.5.4 / 1.45 packages remain historical but are no longer active closure bindings.
- Kubek hard-coded Lua/C# UI remains a separate MAIN blocker; this sync only resolves Text XML version drift.
