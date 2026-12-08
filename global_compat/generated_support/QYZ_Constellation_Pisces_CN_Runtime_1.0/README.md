# QYZ Constellation Pisces CN Runtime 1.0

Target Workshop: 3724580862 — 星座潜艇

Target submarine: `双鱼座~Pisces`

Scope is intentionally narrow: this package changes only exact `ItemLabel.Text` literals on the named submarine at runtime. It does not modify submarine files, wiring, components, weapons, balance, AI, recipes, or save data.

Mappings:

- `Undocking` → `正在脱离对接`
- `Docking` → `正在对接`
- `Close Hatch` → `关闭舱门`
- `Open Hatch` → `打开舱门`

The Lua hook runs on `roundStart` and `item.created`, and logs the number of labels replaced on round start so the cloud runtime gate can prove that the patch actually executed.
