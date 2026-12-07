# Vanilla_Components_Expanded source audit

- Source: Steam Workshop current payload 3606054332
- Workshop: 3606054332
- Package modversion: 2.1.0
- Package gameversion: 1.15.33.2
- Registered files: 5; XML: 5; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 3; unique identifiers: 3; duplicates: 0
- Weapon-like: 2; ammo-like: 2; armor/suit-like: 0
- Fabricate recipe edges: 0; deconstruct edges: 0; store rows: 0 across 0 named stores
- Items with fabrication: 0; deconstruction: 0; repairable: 0; upgrades: 0
- Override blocks: 0; direct override target rows: 0
- C# source files: 0; Lua files: 0; DLL files: 6
- Localization files: 2; languages: {'Simplified Chinese': 1, 'English': 1}
- Simplified Chinese direct current-item coverage: names 0/3, descriptions 0/3, both 0/3
- English direct current-item coverage: names 0/3, descriptions 0/3, both 0/3

## Category counts
- Weapon: 2
- Machine: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
