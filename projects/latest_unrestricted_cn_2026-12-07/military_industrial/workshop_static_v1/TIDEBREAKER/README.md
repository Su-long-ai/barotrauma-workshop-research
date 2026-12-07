# Tidebreaker Arsenals source audit

- Source: Steam Workshop / local package
- Workshop: 3516482057
- Package modversion: 1.0.59
- Package gameversion: 1.15.34.1
- Registered files: 29; XML: 29; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 117; unique identifiers: 117; duplicates: 0
- Weapon-like: 75; ammo-like: 46; armor/suit-like: 8
- Fabricate recipe edges: 389; deconstruct edges: 235; store rows: 509 across 8 named stores
- Items with fabrication: 94; deconstruction: 90; repairable: 0; upgrades: 10
- Override blocks: 0; direct override target rows: 0
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 0; languages: {}

## Category counts
- Weapon: 73
- Equipment: 20
- weapon: 8
- Misc: 7
- material: 4
- Machine: 1
- Decorative: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
