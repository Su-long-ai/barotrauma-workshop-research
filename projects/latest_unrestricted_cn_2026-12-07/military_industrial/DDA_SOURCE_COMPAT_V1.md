# DDA + rebuilt VCE source compatibility V1

Status date: 2026-12-08
Branch: `agent/military-industrial-2026-12-08`

## Decision

`COMPAT_CANDIDATE_ISOLATED` for the rebuilt-source route.

This does **not** change the status of stock Workshop VCE 2.1.0, which remains blocked on Barotrauma 1.15.34.1 by its Immutable9 / old `ItemPrefab.tags` binary assumptions.

## Reproducible rebuild

- VCE upstream: `NotAlwaysTrue/Vanilla-Components-Expanded`.
- Pinned source commit: `cb4a0fa1fbbb2f5f05ca02627489ca11bd3b030a`.
- Server compatibility baseline: Barotrauma publicized/reference assemblies 1.15.33.2 + `System.Collections.Immutable` 8.
- Windows Client target: same 1.15.33.2 client reference line, which itself requires Immutable9; client build is therefore intentionally split from server dependency alignment.
- Current runtime target: Barotrauma Dedicated Server 1.15.34.1.
- No rebuilt third-party binary is committed to this repository; Actions rebuild it from pinned source.

## Proven gates

### Windows Dedicated Server

- current 1.15.34.1 server starts;
- DDA current Workshop package loads;
- GunsmithFramework initializes;
- DDA Lua features including Hs3000 lock, Human AI hooks, AIRandomWeapon and other startup modules initialize;
- material error count: 0.

Evidence: `hardening/vce_source_rebuild_v1/DDA_RUNTIME.json`.

### Linux Dedicated Server real round

- current 1.15.34.1 Linux server starts;
- `Round started` is observed;
- material error count: 0;
- GunsmithFramework startup validation: 0 errors / 0 warnings;
- DDA runtime modules initialize;
- external DLL staging outside the VCE package is **not used** in this Linux proof.

Evidence: `hardening/vce_source_rebuild_v1/DDA_LINUX_ROUND.json` and `LINUX_PROFILE.json`.

### Windows Client build

The same rebuild job successfully builds `VanillaComponentsExpandedClient.dll` for Windows after switching only the client target back to Immutable9, as required by the 1.15.33.2 client publicized reference assembly. This is a compile/build proof, **not** a live graphical client acceptance test.

Evidence: GitHub Actions workflow `military_vce_source_rebuild_v1.yml`, run 47986248416, `rebuild` job success.

## Effective package order

The isolated DDA compatibility profile uses config priority order:

`LuaCs -> DDA -> DDA Supporter -> GunsmithFramework -> VCE`

Barotrauma resolves this surface effectively bottom-up, so VCE/Gunsmith are loaded before DDA needs them. The Linux real-round proof demonstrates that this order is sufficient without app-base or DDA-local VCE DLL copying.

## Why this remains isolated

Even after runtime repair, DDA is not an additive EA MAIN package:

- about 1,198 current item IDs;
- 278 direct Override targets;
- seven exact shared EA Job Override targets;
- job/location/outpost/world-generation ownership;
- internal fabrication ratio around 0.55, making it a self-contained industrial ecosystem.

Therefore runtime compatibility does not erase architecture/economy overlap. DDA remains an alternate high-content military profile rather than a package to stack blindly on EA MAIN.

## Remaining non-server gate

Only a real Windows graphical-client gameplay acceptance can prove VCE/DDA client UI, virtualized magazine behavior, controls and visuals end-to-end. This is not a server-side blocker for the isolated compatibility candidate, but it is required before recommending the rebuilt client payload for live user deployment.