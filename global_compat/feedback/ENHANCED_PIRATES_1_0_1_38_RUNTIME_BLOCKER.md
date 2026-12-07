# Enhanced Pirates 1.0.1.38 — Barotrauma 1.15.34.1 runtime blocker

Status: **HOLD_RUNTIME_BLOCKED**

Global isolated candidate: EXPERIMENTAL__HOSTILE_PIRATES  
Candidate stack: Kubek + Tactical Sonar + S.A.F.S + Enhanced Pirates 3790825866 + Better Submarine Upgrades 3786423733

## Reproduced blockers

The isolated Dedicated Server / PTY candidate probe reached the server process but the Enhanced Pirates package does not compile cleanly against 1.15.34.1.

- CSharp/Shared/PirateAiCore.cs references SubmarineInfo.IsEnemySubmarine, which is no longer available.
- CSharp/Server/TurretPatches.cs references Turret.ActiveUser, which is no longer available.
- Lua/Shared/RandomAppearance.lua resolves Barotrauma.PirateMission as an invalid class on the current runtime.

The Workshop package currently reports modversion 1.0.1.38 and gameversion 1.13.4.0. This is a concrete API/runtime blocker, not merely a theoretical Kubek AI overlap.

## Global disposition

Do not include 3790825866 in CORE/FULL/COMBAT/FLEET. Keep the isolated profile so a future upstream release or compatibility patch can be retested automatically. Better Submarine Upgrades metadata-cycle concerns remain secondary until the compile/runtime blocker is cleared.
