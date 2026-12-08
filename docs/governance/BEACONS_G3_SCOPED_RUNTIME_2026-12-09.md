# Beacons Extended exact scoped G3 acceptance — 2026-12-09

No runtime is repeated by this import. It preserves Actions run `48157787563`.

## Exact B0 identity

Workshop `2389600483`, Beacons Extended:

- declared version: `1.0.66`
- expected / actual files: `81 / 81`
- expected tree SHA-256: `e8ab00a0b9f3f4968e03bd596c6fd1d22f7883dde84f0b1e0dfd717b47b23755`
- actual tree SHA-256: the same
- manifest and Workshop identity: MATCH

## Representative content instance

The current package registers `BeaconCRO01.sub` as a BeaconStation content file. In a real Barotrauma `1.15.34.1` round the deliberately scoped test overlay followed the same core engine path used by the official offline `spawnsub` command:

`SubmarineInfo.SavedSubmarines lookup -> Submarine.Load(subInfo, false)`.

The engine loaded BeaconCRO01 in about 407 ms, creating its real waypoints/items/hulls/wires. The observer then read the live instance from `Submarine.Loaded`:

- name: `BeaconCRO01`
- path: `LocalMods/2389600483/BeaconStations/BeaconCRO01.sub`
- type: `4` (BeaconStation)
- severe/material errors: `0`
- receipt `pass=true`

## Boundary

This closes **G3 representative content instantiation**. It deliberately does not claim random/natural beacon-selection frequency, path waypoint availability on every generated level, or graphical Chinese/UI quality. Those are stronger world-quality/client concerns and are not the G3 contract.

Decision: `G3_Content: NOT_PROVEN -> PASS_EXACT`.
