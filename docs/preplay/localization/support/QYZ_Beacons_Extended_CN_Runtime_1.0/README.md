# QYZ Beacons Extended CN Runtime 1.0

Narrow LuaCs compatibility layer for direct ItemLabel text in Workshop 2389600483.

It changes only exact source strings on exact Beacons Extended submarine names:

- BeaconSING09A/B: Test -> 测试
- BeaconEK04: AIRLOCK / WANTED / Reward: 60,000mk / Dead Or Deader
- BeaconRYR03: LOCK / DOWN

Intentionally not changed:

- H.T. ECAN x4: ambiguous stylized text
- beaconstationsonarlabel x1: token-like, needs client context
- four Modules/*.sub selection names: not proven player-visible
- hidden Bandit/reactor/CONTAINER labels already classified non-player-visible

The source semantic audit had 39 candidates; 20 were hidden and 2 were localization tokens. This candidate targets 8 of the remaining 17 instances, leaving 9 for LOCAL_GATE even if runtime load/lifecycle passes.

No root .sub asset is copied or overridden.
