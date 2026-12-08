# Beacons Extended Optional Decision V2

Root: **2389600483 — Beacons Extended**  
Target: Barotrauma 1.15.34.1  
Decision: **OPTIONAL_RICH_BEACON / CURRENT_RUNTIME_PASS**

## Current package

- 62 `BeaconStation` entries plus 4 support submarines;
- zero XML Override nodes;
- zero Lua/C#/DLL runtime code;
- built-in Simplified Chinese text;
- substantially larger than the four remaining beacon alternatives.

## Current runtime evidence

Workflow **47974610116** ran the current MAIN V6 world stack plus Beacons Extended:
- 8/8 real rounds started;
- ADV Beacon Stations loaded;
- Beacons Extended loaded;
- New Wrecks loaded;
- M&S absent;
- natural Beacons Extended stations observed in multiple seeds:
  - `BeaconSING06`
  - `BeaconT01`
  - `BeaconCRO02`
  - `BeaconSING01A`
- dependency errors: 0;
- severe errors: 0;
- gate result: **PASS**.

Evidence: `cloud_beacons_extended/BE_RUNTIME.json`.

## Why optional, not MAIN

ADV Beacon Stations remains the default beacon root. Beacons Extended is a large additive variety layer, but it is older and not needed to make the default world complete. Keeping it optional avoids forcing higher beacon density and older station designs into every campaign.

## Profile

`profiles/QYZ_WORLD_BEACON_RICH_OPTIONAL_V3.xml`

This profile is MAIN V6 + Beacons Extended. It does not reintroduce M&S or other isolated world roots.

## Redundant beacon alternatives

The current static comparison leaves the four smaller candidates on HOLD:
- Even More Beacon Stations — 12 beacons;
- Beacon Variety — 9;
- SIN Beacon Stations — 5;
- Facehurt's Beacon Stations — 4.

None has enough incremental value to justify a second parallel optional-beacon route while Beacons Extended is current-runtime clean.
