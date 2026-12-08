# Beacons Extended CN support G1/G2 closure — 2026-12-08

After the loader fix from `<Lua>` to `<Other>`, Actions run **48117313889** launched three independent current Barotrauma 1.15.34.1 Windows Dedicated Server jobs with:

- Beacons Extended Workshop root **2389600483**
- LuaCsForBarotrauma **2559634234**
- `QYZ Beacons Extended CN Runtime 1.0`

For requested station names `BeaconEK04`, `BeaconRYR03`, and `BeaconSING09A`, all three jobs proved:

- Beacons Extended loaded = true
- LuaCs loaded = true
- QYZ Beacons CN autorun marker = true
- one real `Round started.`
- severe content/Lua errors = 0

The server `sub` command did **not** select these beacon-station assets as player submarines; each job remained on `Azimuth`. Therefore the zero patch counts from this controlled attempt are **not** translation failures and are not used as target-label evidence.

Gate interpretation:

- G0 package = PASS_EXACT
- G1 load = PASS_PROFILE
- G2 real round = PASS_PROFILE
- actual target-label patch/residual = still pending natural/valid controlled generation
- G7 lifecycle = pending
- graphical visibility = LOCAL_GATE / pending
- G8 exact final composition = pending

The controlled-target workflow is removed after this diagnosis because player-sub selection is not a valid way to instantiate beacon-station assets.
