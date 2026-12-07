# Animated Arms: Adaptive Combat source audit

- Source: Steam Workshop current payload 3527132073
- Workshop: 3527132073
- Package modversion: 1.0.365
- Package gameversion: 1.13.4.0
- Registered files: 117; XML: 117; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 203; unique identifiers: 203; duplicates: 0
- Weapon-like: 0; ammo-like: 8; armor/suit-like: 0
- Fabricate recipe edges: 2; deconstruct edges: 3; store rows: 0 across 0 named stores
- Items with fabrication: 1; deconstruction: 1; repairable: 0; upgrades: 1
- Override blocks: 8; direct override target rows: 2842
- C# source files: 8; Lua files: 55; DLL files: 0
- Localization files: 15; languages: {'English': 5, 'Simplified Chinese': 5, 'Russian': 5}
- English direct current-item coverage: names 197/203, descriptions 0/203, both 0/203
- Simplified Chinese direct current-item coverage: names 196/203, descriptions 0/203, both 0/203
- Russian direct current-item coverage: names 197/203, descriptions 0/203, both 0/203

## Category counts
- Material: 3
- Electrical: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
