# DDA Supporter Pack source audit

- Source: Steam Workshop / local package
- Workshop: 3847821021
- Package modversion: 1.4
- Package gameversion: 1.15.34.1
- Registered files: 41; XML: 41; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 95; unique identifiers: 95; duplicates: 0
- Weapon-like: 65; ammo-like: 20; armor/suit-like: 26
- Fabricate recipe edges: 230; deconstruct edges: 77; store rows: 150 across 5 named stores
- Items with fabrication: 87; deconstruction: 88; repairable: 0; upgrades: 32
- Override blocks: 0; direct override target rows: 0
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 2; languages: {'Simplified Chinese': 1, 'English': 1}
- Simplified Chinese direct current-item coverage: names 90/95, descriptions 90/95, both 90/95
- English direct current-item coverage: names 88/95, descriptions 88/95, both 88/95

## Category counts
- Weapon: 64
- Equipment: 28
- Diving: 3
- weapon: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
