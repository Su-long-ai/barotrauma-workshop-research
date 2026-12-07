# EK Gunnery Remastered source audit

- Source: Steam Workshop / local package
- Workshop: 3000949045
- Package modversion: 1.0.39
- Package gameversion: 1.15.34.1
- Registered files: 21; XML: 19; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 33; unique identifiers: 33; duplicates: 0
- Weapon-like: 3; ammo-like: 0; armor/suit-like: 0
- Fabricate recipe edges: 0; deconstruct edges: 0; store rows: 0 across 0 named stores
- Items with fabrication: 0; deconstruction: 0; repairable: 0; upgrades: 0
- Override blocks: 12; direct override target rows: 192
- C# source files: 0; Lua files: 0; DLL files: 0
- Localization files: 3; languages: {'English': 1, 'Traditional Chinese': 1, 'Simplified Chinese': 1}
- English direct current-item coverage: names 30/33, descriptions 30/33, both 30/33
- Traditional Chinese direct current-item coverage: names 31/33, descriptions 31/33, both 31/33
- Simplified Chinese direct current-item coverage: names 31/33, descriptions 31/33, both 31/33

## Category counts
- Legacy: 32
- Misc: 1

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
