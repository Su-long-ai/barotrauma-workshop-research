# Enhanced Armaments source audit

- Source: Steam Workshop current payload 2764968387
- Workshop: 2764968387
- Package modversion: 1.45
- Package gameversion: 1.15.34.1
- Registered files: 31; XML: 31; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 424; unique identifiers: 424; duplicates: 0
- Weapon-like: 290; ammo-like: 154; armor/suit-like: 41
- Fabricate recipe edges: 844; deconstruct edges: 743; store rows: 1371 across 14 named stores
- Items with fabrication: 260; deconstruction: 336; repairable: 11; upgrades: 19
- Override blocks: 10; direct override target rows: 172
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 2; languages: {'English': 2}
- English direct current-item coverage: names 377/424, descriptions 376/424, both 375/424

## Category counts
- Weapon: 269
- Equipment: 70
- material: 20
- Machine: 16
- Medical: 15
- Misc: 12
- Diving: 4
- Material: 4
- Legacy: 2
- Alien: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
