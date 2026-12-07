# Ammo Storage source audit

- Source: Sherdrom/Deep-Diving-Armory
- Workshop: 3732248096
- Package modversion: 1.10.6
- Package gameversion: 1.15.34.1
- Registered files: 18; XML: 18; missing: 0; case mismatches: 0; parse errors: 0
- Top-level item prefabs: 7; unique identifiers: 7; duplicates: 0
- Weapon-like: 0; ammo-like: 7; armor/suit-like: 0
- Fabricate recipe edges: 0; deconstruct edges: 0; store rows: 0 across 0 named stores
- Items with fabrication: 0; deconstruction: 0; repairable: 0; upgrades: 0
- Override blocks: 0; direct override target rows: 0
- C# source files: 0; Lua files: 0

## Category counts
- Misc: 5

## Interpretation
- This is a structural inventory, not a balance verdict. MAIN/OPTIONAL/HOLD promotion must also compare identifier/override collisions against Enhanced Armaments, EK, Tidebreaker and SAFS.
- Recipe and store outputs are preserved as machine-readable CSV so economy overlap can be compared later.
