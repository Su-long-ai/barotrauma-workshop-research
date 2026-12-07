# FFE / Tidebreaker Chinese Delta Hardening V1

Status: 2026-12-08

Both current local text-only deltas have passed visible-current-item closure and strict runtime previously. Successor hardening now adds update-drift and formatting gates.

## FFE

- Expected/current mod version: 1.6.12.
- Expected/current game version: 1.15.34.1.
- Local delta text keys checked: 136.
- duplicate keys: 0.
- empty keys: 0.
- Barotrauma color markup balance errors: 0.
- hardening gate: PASS.

## Tidebreaker

- Expected/current mod version: 1.0.59.
- Expected/current game version: 1.15.34.1.
- Local delta text keys checked: 191.
- duplicate keys: 0.
- empty keys: 0.
- Barotrauma color markup balance errors: 0.
- hardening gate: PASS.

The gate intentionally treats both `‖color:end‖` and legacy `‖end‖` as valid closing tokens.

## Result

Tidebreaker is no longer held for Chinese coverage. It is a current-version, language-closed, runtime-passing high-end optional military tier. FFE is likewise a language-closed native EA extension. Future Workshop version drift or text-format regressions now fail CI instead of silently invalidating the local deltas.

Evidence:
- `hardening/cn_delta_v1/RESULT.json`
- `ffe_cn_delta_validation_v1/`
- `tide_cn_delta_validation_v1/`
- FFE/Tide runtime result directories.
