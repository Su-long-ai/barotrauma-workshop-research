# QYZ King Immortal CN Runtime 1.0

Target Workshop: 3850064789 — 君王不朽号

Target submarine: `君王不朽号`

Scope is intentionally narrow: this package changes only exact `ItemLabel.Text` literals on the named submarine at runtime. It does not modify submarine files, wiring, components, weapons, balance, AI, recipes, or save data.

Mappings:

- `research station     medical fabricator` → `研究台     医疗制造台`
- `AMMUNITION RACK` → `弹药架`
- `RAILGUN AMMO` → `轨道炮弹药`

The Lua hook runs on `roundStart` and `item.created`, and logs the number of labels replaced on round start so the cloud runtime gate can prove that the patch actually executed.
