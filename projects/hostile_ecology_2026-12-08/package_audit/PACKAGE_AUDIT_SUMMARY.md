# Hostile Ecology Package Audit Summary

## AVP-Aliens — 2510534927

- files: 466
- bytes: 30771727
- identifiers: 5070
- interesting identifiers: 4259
- definition candidates: 183
- explicit definition overrides: 0
- Lua hooks found: 0
- exact Lua patch targets: 0
- Harmony/C# textual patches: 0
- exact C# method targets: 0
- DLLs: 0
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"AccentColor": "{R:147 G:112 B:219 A:255}", "corepackage": "False", "expectedhash": "0B51448F6791A12B77E99EB3055B7AD0", "gameversion": "1.15.34.1", "modversion": "1.0.109", "name": "AVP-Aliens", "steamworkshopid": "2510534927"}

### Definition candidate tags

- Item: 79
- EventSet: 46
- Affliction: 35
- MonsterMission: 23

## AVP-Predators — 2542258497

- files: 183
- bytes: 11899944
- identifiers: 1932
- interesting identifiers: 1694
- definition candidates: 74
- explicit definition overrides: 0
- Lua hooks found: 0
- exact Lua patch targets: 0
- Harmony/C# textual patches: 0
- exact C# method targets: 0
- DLLs: 0
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"corepackage": "False", "expectedhash": "D00D391DC2AB56545D31A5D6CA43475F", "gameversion": "1.11.5.0", "modversion": "1.0.34", "name": "AVP-Predators", "steamworkshopid": "2542258497"}

### Definition candidate tags

- Item: 49
- EventSet: 11
- Affliction: 7
- npcset: 5
- MonsterMission: 2

## Anomalous Artefacts — 3169653196

- files: 231
- bytes: 28823662
- identifiers: 3314
- interesting identifiers: 2509
- definition candidates: 262
- explicit definition overrides: 0
- Lua hooks found: 0
- exact Lua patch targets: 0
- Harmony/C# textual patches: 0
- exact C# method targets: 0
- DLLs: 0
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"corepackage": "False", "expectedhash": "8649E3569220C3CE5609CCF6DD93B99A", "gameversion": "1.13.5.0", "modversion": "1.0.53", "name": "Anomalous Artefacts", "steamworkshopid": "3169653196"}

### Definition candidate tags

- Item: 235
- Affliction: 25
- MonsterMission: 1
- npcset: 1

## XCOM:TFTA — 3428506670

- files: 2251
- bytes: 286586109
- identifiers: 11971
- interesting identifiers: 7734
- definition candidates: 1148
- explicit definition overrides: 0
- Lua hooks found: 77
- exact Lua patch targets: 13
- Harmony/C# textual patches: 7
- exact C# method targets: 5
- DLLs: 0
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"AccentColor": "{R:255 G:255 B:255 A:255}", "corepackage": "False", "expectedhash": "92B39E54308D2B38C22C7D98C0AE8FFE", "gameversion": "1.15.34.1", "modversion": "2.7", "name": "XCOM Terror From The Abyss", "steamworkshopid": "3428506670"}
  - Dependency: {"SteamAppIds": "", "identifier": "luacsforbarotrauma", "ids": "2559634234,3693624471", "isoptional": "False", "names": "LuaCsForBarotrauma,LuaCsForBarotraumaPlugin", "order": "None"}

### Exact hooks / events

- CSharp Limb::Draw @ CSharp/Shared/CosmeticProstheticPrototype.cs
- CSharp Wearable::TryEquipProsthetic @ CSharp/Shared/CosmeticProstheticPrototype.cs
- CSharp Character::GiveJobItems @ CSharp/Shared/MECProstheticPreinstall.cs
- CSharp GameSession::EndRound @ CSharp/Shared/MECProstheticPreinstall.cs
- CSharp Barotrauma.Items.Components.Wearable::UnequipProsthetic @ CSharp/Shared/RagdollScalePatches.cs
- LuaEvent XCOM_TriggerCodexTeleport @ Lua/Autorun/CodexTeleport.lua
- LuaEvent XCOM_TriggerHunterTeleport @ Lua/Autorun/CodexTeleport.lua
- LuaEvent roundEnd @ Lua/Autorun/CodexTeleport.lua
- LuaEvent think @ Lua/Autorun/CodexTeleport.lua
- LuaEvent item.equip @ Lua/Autorun/Launcher/ShoulderLauncher2.lua
- LuaEvent roundEnd @ Lua/Autorun/Launcher/ShoulderLauncher2.lua
- LuaEvent xcom_shoulder_cannon_update2 @ Lua/Autorun/Launcher/ShoulderLauncher2.lua
- LuaEvent roundEnd @ Lua/Autorun/Missile/NanoMissile.lua
- LuaEvent xcom_nano_swarm_emit @ Lua/Autorun/Missile/NanoMissile.lua
- LuaEvent xcom_nano_swarm_guide @ Lua/Autorun/Missile/NanoMissile.lua
- LuaPatch ControlLocalPlayer:: [Barotrauma.Character] @ Lua/Autorun/ReloadShotGun/AlloyCannon.lua
- LuaEvent 1014PumbInSprite @ Lua/Autorun/ReloadShotGun/AlloyCannon.lua
- LuaEvent 1014PumbOutSprite @ Lua/Autorun/ReloadShotGun/AlloyCannon.lua
- LuaEvent AlloyCannonReload @ Lua/Autorun/ReloadShotGun/AlloyCannon.lua
- LuaEvent AlloyCannonRemoved @ Lua/Autorun/ReloadShotGun/AlloyCannon.lua
- LuaPatch ControlLocalPlayer:: [Barotrauma.Character] @ Lua/Autorun/ReloadShotGun/SPAX12.lua
- LuaEvent 1014PumbInSprite @ Lua/Autorun/ReloadShotGun/SPAX12.lua
- LuaEvent 1014PumbOutSprite @ Lua/Autorun/ReloadShotGun/SPAX12.lua
- LuaEvent SPAX12Reload @ Lua/Autorun/ReloadShotGun/SPAX12.lua
- LuaEvent SPAX12Removed @ Lua/Autorun/ReloadShotGun/SPAX12.lua
- LuaPatch Control:: [Barotrauma.Character] @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- LuaEvent AlloyCannonReload @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- LuaEvent AlloyCannonRemoved @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- LuaEvent SPAX12Reload @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- LuaEvent SPAX12Removed @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- LuaEvent X12HAXReload @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- LuaEvent X12HAXRemoved @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- LuaEvent X2197Reload @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- LuaEvent X2197Removed @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- LuaEvent XCOM2T2shotgunReload @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- LuaEvent XCOM2T2shotgunRemoved @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- LuaEvent XCOM2shotgunReload @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- LuaEvent XCOM2shotgunRemoved @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- LuaEvent XCOMT2shotgunReload @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- LuaEvent XCOMT2shotgunRemoved @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- LuaPatch ControlLocalPlayer:: [Barotrauma.Character] @ Lua/Autorun/ReloadShotGun/X12HAX.lua
- LuaEvent 1014PumbInSprite @ Lua/Autorun/ReloadShotGun/X12HAX.lua
- LuaEvent 1014PumbOutSprite @ Lua/Autorun/ReloadShotGun/X12HAX.lua
- LuaEvent X12HAXReload @ Lua/Autorun/ReloadShotGun/X12HAX.lua
- LuaEvent X12HAXRemoved @ Lua/Autorun/ReloadShotGun/X12HAX.lua
- LuaPatch ControlLocalPlayer:: [Barotrauma.Character] @ Lua/Autorun/ReloadShotGun/X2197.lua
- LuaEvent 1014PumbInSprite @ Lua/Autorun/ReloadShotGun/X2197.lua
- LuaEvent 1014PumbOutSprite @ Lua/Autorun/ReloadShotGun/X2197.lua
- LuaEvent X2197Reload @ Lua/Autorun/ReloadShotGun/X2197.lua
- LuaEvent X2197Removed @ Lua/Autorun/ReloadShotGun/X2197.lua
- LuaPatch ControlLocalPlayer:: [Barotrauma.Character] @ Lua/Autorun/ReloadShotGun/XCOM2T2shotgun.lua
- LuaEvent 1014PumbInSprite @ Lua/Autorun/ReloadShotGun/XCOM2T2shotgun.lua
- LuaEvent 1014PumbOutSprite @ Lua/Autorun/ReloadShotGun/XCOM2T2shotgun.lua
- LuaEvent XCOM2T2shotgunReload @ Lua/Autorun/ReloadShotGun/XCOM2T2shotgun.lua
- LuaEvent XCOMT2shotgunRemoved @ Lua/Autorun/ReloadShotGun/XCOM2T2shotgun.lua
- LuaPatch ControlLocalPlayer:: [Barotrauma.Character] @ Lua/Autorun/ReloadShotGun/XCOM2shotgun.lua
- LuaEvent 1014PumbInSprite @ Lua/Autorun/ReloadShotGun/XCOM2shotgun.lua
- LuaEvent 1014PumbOutSprite @ Lua/Autorun/ReloadShotGun/XCOM2shotgun.lua
- LuaEvent XCOM2shotgunReload @ Lua/Autorun/ReloadShotGun/XCOM2shotgun.lua
- LuaEvent XCOM2shotgunRemoved @ Lua/Autorun/ReloadShotGun/XCOM2shotgun.lua
- LuaEvent item.equip @ Lua/Autorun/XCOM_MEC_Restriction.lua
- LuaEvent character.created @ Lua/Autorun/XCOM_MECisMachine.lua
- LuaEvent client.connected @ Lua/Autorun/XCOM_MECisMachine.lua
- LuaEvent think @ Lua/Autorun/XCOM_MECisMachine.lua
- LuaEvent signalReceived.XCOM_Door1 @ Lua/Autorun/teleport.lua
- LuaEvent signalReceived.XCOM_Door2 @ Lua/Autorun/teleport.lua
- LuaEvent signalReceived.XCOM_door2 @ Lua/Autorun/teleport.lua
- LuaEvent signalReceived.xcom_door1 @ Lua/Autorun/teleport.lua
- LuaEvent think @ Lua/Autorun/teleport.lua
- LuaEvent xcom.alien_jam @ Lua/Autorun/xcom_alien_jam.lua
- LuaEvent xcom.alien_jam_end @ Lua/Autorun/xcom_alien_jam.lua
- LuaPatch Use:: [Barotrauma.Item] @ Lua/Autorun/xcom_weapon_disable.lua
- LuaEvent item.created @ Lua/Autorun/xcom_weapon_disable.lua
- LuaEvent item.removed @ Lua/Autorun/xcom_weapon_disable.lua
- LuaEvent think @ Lua/Autorun/xcom_weapon_disable.lua
- LuaEvent xcom.weapon_disable @ Lua/Autorun/xcom_weapon_disable.lua
- LuaPatch ControlLocalPlayer:: [Barotrauma.Character] @ Lua/Autorun/zoom.lua
- LuaPatch OnPusherCollision:: [Barotrauma.Items.Components.Holdable] @ Lua/Scripts/NoCollisionHoldable.lua
- LuaPatch CalculateMovementPenalty:: [Barotrauma.Character] @ Lua/Scripts/PowerArmorPainSuppression.lua
- LuaPatch GetAimWobble:: [Barotrauma.AnimController] @ Lua/Scripts/PowerArmorPainSuppression.lua
- LuaEvent XCOM_ConvertTag @ Lua/Scripts/Server/init.lua
- LuaPatch get_IsHuman:: [Barotrauma.Character] @ Lua/Scripts/Shared/shared.lua

### Definition candidate tags

- Item: 871
- Affliction: 99
- Talent: 76
- EventSet: 45
- MonsterMission: 22
- npcset: 21
- NpcSet: 5
- Job: 4
- item: 3
- Faction: 2

## Better Submarine Upgrades — 3786423733

- files: 14
- bytes: 1007832
- identifiers: 52
- interesting identifiers: 10
- definition candidates: 9
- explicit definition overrides: 0
- Lua hooks found: 9
- exact Lua patch targets: 0
- Harmony/C# textual patches: 0
- exact C# method targets: 0
- DLLs: 0
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"corepackage": "False", "expectedhash": "C87AAB845890C825DB7DD82319489DFC", "gameversion": "1.13.4.0", "modversion": "1.1.6", "name": "Better Submarine Upgrades - 更好的潜艇升级", "steamworkshopid": "3786423733"}

### Exact hooks / events

- LuaEvent gameStarted @ Lua/Autorun/EnemyUpgradeSync.lua
- LuaEvent mapGenerationFinished @ Lua/Autorun/EnemyUpgradeSync.lua
- LuaEvent roundStart @ Lua/Autorun/EnemyUpgradeSync.lua
- LuaEvent submarineLoaded @ Lua/Autorun/EnemyUpgradeSync.lua
- LuaEvent gameStarted @ Lua/Autorun/NpcSightLinkTurretUpgrade.lua
- LuaEvent mapGenerationFinished @ Lua/Autorun/NpcSightLinkTurretUpgrade.lua
- LuaEvent roundStart @ Lua/Autorun/NpcSightLinkTurretUpgrade.lua
- LuaEvent submarineLoaded @ Lua/Autorun/NpcSightLinkTurretUpgrade.lua
- LuaEvent roundStart @ Lua/Autorun/PlantScanner.lua

### Definition candidate tags

- UpgradeCategory: 9

## Enhanced Pirates reconstructed — 3790825866

- files: 143
- bytes: 14148716
- identifiers: 3155
- interesting identifiers: 2742
- definition candidates: 52
- explicit definition overrides: 0
- Lua hooks found: 57
- exact Lua patch targets: 46
- Harmony/C# textual patches: 0
- exact C# method targets: 3
- DLLs: 0
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"corepackage": "False", "expectedhash": "305C3647EB89F107210985B6F021617F", "gameversion": "1.13.4.0", "modversion": "1.0.1.38", "name": "Enhanced Pirates and Faction Bounty - Reconstructed 增强海盗与派系清剿_重构版", "steamworkshopid": "3790825866"}

### Exact hooks / events

- CSharp Character::ApplyMovementLimits @ CSharp/Server/MovementLimitsPatch.cs
- CSharp Turret::IsValidTarget @ CSharp/Server/TurretPatches.cs
- CSharp Turret::Update @ CSharp/Server/TurretPatches.cs
- LuaPatch Barotrauma.CampaignMode::AddExtraMissions [PirateAI.BlockadeMap.Inject] @ Lua/PirateAI/BlockadeMap.lua
- LuaPatch Barotrauma.CampaignMode::AddExtraMissions [PirateAI.BlockadeMap.InjectBefore] @ Lua/PirateAI/BlockadeMap.lua
- LuaPatch Barotrauma.GUIStyle::GetComponentStyle [PirateAI.BlockadeMap.StyleSwap] @ Lua/PirateAI/BlockadeMap.lua
- LuaPatch Barotrauma.TextManager::Get [PirateAI.BlockadeMap.TooltipSwap] @ Lua/PirateAI/BlockadeMap.lua
- LuaEvent roundStart @ Lua/PirateAI/BlockadeMap.lua
- LuaPatch Barotrauma.Character::ApplyAttack [PirateAI.BossHealthBar.ApplyAttack] @ Lua/PirateAI/BossHealthBar.lua
- LuaPatch Barotrauma.CampaignMode::AddExtraMissions [PirateAI.ClownBall.Inject] @ Lua/PirateAI/ClownBall.lua
- LuaEvent update @ Lua/PirateAI/CommandFallback.lua
- LuaPatch Barotrauma.PirateMission::InitPirates [PirateAI.CrewInject.Before] @ Lua/PirateAI/CrewInject.lua
- LuaPatch Barotrauma.AIObjectiveCombat::GetPriority [PirateAI.Defense.CombatPriority] @ Lua/PirateAI/Defense.lua
- LuaPatch Barotrauma.Character::ApplyMovementLimits [PirateAI.DivingGear.fetchSpeed] @ Lua/PirateAI/DivingGear.lua
- LuaPatch Barotrauma.HumanAIController::NeedsDivingGear [PirateAI.DivingGear.NeedsGear] @ Lua/PirateAI/DivingGear.lua
- LuaPatch Barotrauma.HumanPrefab::InitializeCharacter [PirateAI.EliteCrew.InitializeCharacter] @ Lua/PirateAI/EliteCrew.lua
- LuaPatch Barotrauma.Character::ApplyMovementLimits [PirateAI.EmergencyMobilization.speed] @ Lua/PirateAI/EmergencyMobilization.lua
- LuaEvent roundStart @ Lua/PirateAI/EnemyHullHP.lua
- LuaEvent submarineLoaded @ Lua/PirateAI/EnemyHullHP.lua
- LuaPatch Barotrauma.ShipCommandManager::UpdateNavigation [PirateAI.EnemyScaling.NavAfter] @ Lua/PirateAI/EnemyScaling.lua
- LuaPatch Barotrauma.ShipCommandManager::UpdateNavigation [PirateAI.EnemyScaling.NavBefore] @ Lua/PirateAI/EnemyScaling.lua
- LuaEvent roundStart @ Lua/PirateAI/EnemyScaling.lua
- LuaEvent submarineLoaded @ Lua/PirateAI/EnemyScaling.lua
- LuaPatch Barotrauma.Mission::MissionStateChanged [PirateAI.HuskCultTransport.StateChange] @ Lua/PirateAI/HuskCultTransport.lua
- LuaPatch Barotrauma.AIObjectiveIdle::Act [PirateAI.IdleScheduler.Act] @ Lua/PirateAI/IdleScheduler.lua
- LuaPatch Barotrauma.Items.Components.Turret::IsValidTarget [PirateAI.Intercept.IsValidTarget] @ Lua/PirateAI/Intercept.lua
- LuaPatch Barotrauma.AIObjectiveLoadItem::Act [PirateAI.LoadItems.2] @ Lua/PirateAI/LoadItems.lua
- LuaPatch Barotrauma.AIObjectiveLoadItem::IsValidContainable [PirateAI.LoadItems.1] @ Lua/PirateAI/LoadItems.lua
- LuaEvent roundEnd @ Lua/PirateAI/Main.lua
- LuaPatch Barotrauma.PirateMission::SetLevel [PirateAI.MissionDebug.SetLevel] @ Lua/PirateAI/MissionDebug.lua
- LuaPatch Barotrauma.HumanAIController::IsFriendly [PirateAI.MutatedHuskDisguise.IsFriendly] @ Lua/PirateAI/MutatedHuskDisguise.lua
- LuaPatch Barotrauma.EnemyAIController::UpdateTargets [PirateAI.MutatedHuskDoorBreak.UpdateTargets] @ Lua/PirateAI/MutatedHuskDoorBreak.lua
- LuaPatch Barotrauma.Character::SelectCharacter [PirateAI.MutatedHuskPilferer.Grab] @ Lua/PirateAI/MutatedHuskPilferer.lua
- LuaPatch Barotrauma.AIObjectiveManager::UpdateObjectives [PirateAI.PriorityProbe] @ Lua/PirateAI/PriorityProbe.lua
- LuaPatch Barotrauma.Items.Components.Reactor::NeedMoreFuel [PirateAI.Reactor.3] @ Lua/PirateAI/Reactor.lua
- LuaPatch Barotrauma.Items.Components.Reactor::TooMuchFuel [PirateAI.Reactor.2] @ Lua/PirateAI/Reactor.lua
- LuaPatch Barotrauma.AIObjectiveExtinguishFire::GetPriority [PirateAI.RepairTriage.FirePriority] @ Lua/PirateAI/RepairTriage.lua
- LuaPatch Barotrauma.AIObjectiveFixLeaks::GetTargetPriority [PirateAI.RepairTriage.FixLeaksTargetPriority] @ Lua/PirateAI/RepairTriage.lua
- LuaPatch Barotrauma.AIObjectiveRepairItems::GetTargetPriority [PirateAI.RepairTriage.1] @ Lua/PirateAI/RepairTriage.lua
- LuaPatch Barotrauma.AIObjectiveRescue::GetPriority [PirateAI.RepairTriage.MedicRescue] @ Lua/PirateAI/RepairTriage.lua
- LuaPatch Barotrauma.HumanAIController::IsFriendly [PirateAI.SaveRyan.IsFriendly] @ Lua/PirateAI/SaveRyan.lua
- LuaPatch Barotrauma.Mission::End [PirateAI.SaveRyan.MissionEnd] @ Lua/PirateAI/SaveRyan.lua
- LuaPatch Barotrauma.Mission::ShowMessage [PirateAI.SaveRyan.SuppressSuccessMessage] @ Lua/PirateAI/SaveRyan.lua
- LuaPatch Barotrauma.Character::AddCurrentOrder [PirateAI.ShipCommandTweaks.5] @ Lua/PirateAI/ShipCommandTweaks.lua
- LuaPatch Barotrauma.Character::SetOrder [PirateAI.ShipCommandTweaks.6] @ Lua/PirateAI/ShipCommandTweaks.lua
- LuaPatch Barotrauma.ShipCommandManager::Update [PirateAI.ShipCommandTweaks.1] @ Lua/PirateAI/ShipCommandTweaks.lua
- LuaPatch Barotrauma.ShipIssueWorker::CalculateImportance [PirateAI.ShipCommandTweaks.7] @ Lua/PirateAI/ShipCommandTweaks.lua
- LuaPatch Barotrauma.ShipIssueWorker::CalculateImportance [PirateAI.ShipCommandTweaks.8] @ Lua/PirateAI/ShipCommandTweaks.lua
- LuaPatch Barotrauma.ShipIssueWorker::CalculateImportance [PirateAI.ShipCommandTweaks.9] @ Lua/PirateAI/ShipCommandTweaks.lua
- LuaPatch Barotrauma.ShipIssueWorker::OrderAttendedTo [PirateAI.ShipCommandTweaks.3] @ Lua/PirateAI/ShipCommandTweaks.lua
- LuaPatch Barotrauma.ShipIssueWorker::SetOrder [PirateAI.ShipCommandTweaks.2] @ Lua/PirateAI/ShipCommandTweaks.lua
- LuaPatch Barotrauma.ShipIssueWorker::SetOrder [PirateAI.ShipCommandTweaks.4] @ Lua/PirateAI/ShipCommandTweaks.lua
- LuaPatch Barotrauma.CampaignMode::AddExtraMissions [PirateAI.TestBoss.Inject] @ Lua/PirateAI/TestBoss.lua
- LuaEvent think @ Lua/PirateAI/ThinkBus.lua
- LuaPatch Barotrauma.Items.Components.Turret::CrewAIOperate [PirateAI.TurretGuard.1] @ Lua/PirateAI/TurretGuard.lua
- LuaPatch Barotrauma.Items.Components.Turret::Update [PirateAI.TurretPreSpin.Update] @ Lua/PirateAI/TurretPreSpin.lua
- LuaEvent characterCreated @ Lua/PirateAI/TurretRange.lua
- LuaEvent roundStart @ Lua/PirateAI/TurretRange.lua
- LuaEvent submarineLoaded @ Lua/PirateAI/TurretRange.lua
- LuaPatch Barotrauma.Mission::MissionStateChanged [PirateAI.WaterHunter.StateChange] @ Lua/PirateAI/WaterHunter.lua

### Definition candidate tags

- Item: 35
- Affliction: 6
- npcset: 6
- Talent: 3
- EventSet: 2

## XCOM Alien Intelligence Patch — 3797834409

- files: 62
- bytes: 2416458
- identifiers: 22
- interesting identifiers: 18
- definition candidates: 2
- explicit definition overrides: 0
- Lua hooks found: 0
- exact Lua patch targets: 0
- Harmony/C# textual patches: 12
- exact C# method targets: 15
- DLLs: 14
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"AccentColor": "{R:255 G:255 B:255 A:255}", "corepackage": "False", "expectedhash": "599E9AAD8E501215603D2EFF93160456", "gameversion": "1.15.33.2", "modversion": "1.10", "name": "XCOM Alien Intelligence Patch", "steamworkshopid": "3797834409"}

### Exact hooks / events

- CSharp TLCharacterControlSystem::AfterEnemyAIUpdate @ CSharp/Shared/AlienTeleportFallback.cs
- CSharp TLCharacterControlSystem::TeleportToGuardPosition @ CSharp/Shared/AlienTeleportFallback.cs
- CSharp GameScreen::Update @ CSharp/Shared/NpcCover.cs
- CSharp GameSession::EndRound @ CSharp/Shared/NpcCover.cs
- CSharp Projectile::DoRayCast @ CSharp/Shared/NpcCover.cs
- CSharp Projectile::Launch @ CSharp/Shared/NpcCover.cs
- CSharp Projectile::Update @ CSharp/Shared/NpcCover.cs
- CSharp Submarine::CheckVisibility @ CSharp/Shared/NpcCover.cs
- CSharp Submarine::PickBody @ CSharp/Shared/NpcCover.cs
- CSharp AIObjectiveCombat::Attack @ CSharp/Shared/NpcCoverAI.Aim.cs
- CSharp AIObjectiveCombat::Move @ CSharp/Shared/NpcCoverAI.Aim.cs
- CSharp Submarine::PickBodies @ CSharp/Shared/NpcCoverAI.Aim.cs
- CSharp EnemyAIController::Update @ CSharp/Shared/NpcCoverAI.cs
- CSharp HumanAIController::Update @ CSharp/Shared/NpcCoverAI.cs
- CSharp HumanoidAnimController::UpdateAnim @ CSharp/Shared/NpcCoverAI.cs

### DLLs

- bin/Client/Linux/NpcCoverShare.Client.dll size=40448 sha256=a1cacd48350af540d287b63a771367d392aa19d81d99ec382f39511f5e2ecc08
- bin/Client/Linux/XCOM_LeoExpand.dll size=19968 sha256=5e9b5ac35d4e5f1a1f4f0dde3cb50498c14488ae729513d8c962c3d03dbc4ec9
- bin/Client/OSX/NpcCoverShare.Client.dll size=40448 sha256=a1cacd48350af540d287b63a771367d392aa19d81d99ec382f39511f5e2ecc08
- bin/Client/OSX/XCOM_LeoExpand.dll size=19968 sha256=d92210cfc88068d7b61c064be8b7cc06e1ec9c371504bf9366d75caedaed3e1d
- bin/Client/Windows/AlienAIFallback.Client.dll size=8192 sha256=27f12fc8037fc5d7bfa87b70f0aa1a93754d4f335bc0f3218a97d6dd573718e3
- bin/Client/Windows/NpcCoverShare.Client.dll size=37376 sha256=11fe2cd99ea0d77da13920f43911e005fd1d631858b9ff4a8c20d0432180d968
- bin/Client/Windows/XCOM_LeoExpand.dll size=19968 sha256=aebc179fef62a9033690d13a6d6ba66f6d4cbef0860b90def20f827fb27a7776
- bin/Server/Linux/NpcCoverShare.Server.dll size=40448 sha256=ffa5843f0ca1fa0ecf1bf4ca6305c405040abf2ea66265627d64ec199be5137f
- bin/Server/Linux/XCOM_LeoExpand.dll size=17920 sha256=e1273e2bfab7c6178cae2874784c38df8ebce65b8656b259eb3e04355cb0c8b5
- bin/Server/OSX/NpcCoverShare.Server.dll size=40448 sha256=ffa5843f0ca1fa0ecf1bf4ca6305c405040abf2ea66265627d64ec199be5137f
- bin/Server/OSX/XCOM_LeoExpand.dll size=17920 sha256=36f62d1dfff52141865ca39223875287caaea9c6fc596223c0fa01a8fffc61e0
- bin/Server/Windows/AlienAIFallback.Server.dll size=8192 sha256=1a16fbf5e7a6f115745f4872a482e61796bf3e03e70c7323c64fb1e9ff13716d
- bin/Server/Windows/NpcCoverShare.Server.dll size=37376 sha256=d5436b03b8745a49da02d04ef1b06f0e4e47376a653d4cce6e21296c80afa255
- bin/Server/Windows/XCOM_LeoExpand.dll size=17920 sha256=47d98984f103d7fdfa11d78e2887caf7560504ade56e1cf73eb0b99b3360b826

### Definition candidate tags

- Item: 1
- npcset: 1

## Adaptive Europa — 3810623890

- files: 73
- bytes: 1718221
- identifiers: 40
- interesting identifiers: 35
- definition candidates: 12
- explicit definition overrides: 0
- Lua hooks found: 97
- exact Lua patch targets: 10
- Harmony/C# textual patches: 0
- exact C# method targets: 0
- DLLs: 0
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"AccentColor": "{R:255 G:255 B:255 A:255}", "corepackage": "False", "expectedhash": "04BDC15BCC11C452A380B1EC432EE3FC", "gameversion": "1.15.34.1", "modversion": "0.45.0", "name": "Adaptive Europa", "steamworkshopid": "3810623890"}

### Exact hooks / events

- LuaPatch Barotrauma.GUI::TogglePauseMenu [AdaptiveEuropa.PauseMenu] @ Lua/Autorun/ae_client.lua
- LuaEvent roundEnd @ Lua/Autorun/ae_client.lua
- LuaEvent roundStart @ Lua/Autorun/ae_client.lua
- LuaEvent think @ Lua/Autorun/ae_client.lua
- LuaEvent roundEnd @ Lua/Autorun/main.lua
- LuaEvent roundStart @ Lua/Autorun/main.lua
- LuaEvent AdaptiveEuropa.<name> @ Lua/ae_api.lua
- LuaEvent chatMessage @ Lua/ae_bestiary.lua
- LuaEvent roundStart @ Lua/ae_bestiary.lua
- LuaEvent roundEnd @ Lua/ae_bots.lua
- LuaEvent roundStart @ Lua/ae_bots.lua
- LuaEvent think @ Lua/ae_bots.lua
- LuaEvent character.death @ Lua/ae_cunning.lua
- LuaEvent roundEnd @ Lua/ae_cunning.lua
- LuaEvent roundStart @ Lua/ae_cunning.lua
- LuaEvent think @ Lua/ae_cunning.lua
- LuaEvent character.death @ Lua/ae_director.lua
- LuaEvent roundEnd @ Lua/ae_director.lua
- LuaEvent roundStart @ Lua/ae_director.lua
- LuaEvent think @ Lua/ae_director.lua
- LuaEvent character.death @ Lua/ae_echo.lua
- LuaEvent roundEnd @ Lua/ae_echo.lua
- LuaEvent roundStart @ Lua/ae_echo.lua
- LuaEvent think @ Lua/ae_echo.lua
- LuaEvent character.death @ Lua/ae_influence.lua
- LuaEvent roundEnd @ Lua/ae_influence.lua
- LuaEvent roundStart @ Lua/ae_influence.lua
- LuaPatch Barotrauma.Explosion::Explode [AdaptiveEuropa.Instinct.Blast] @ Lua/ae_instinct.lua
- LuaEvent character.death @ Lua/ae_instinct.lua
- LuaEvent roundEnd @ Lua/ae_instinct.lua
- LuaEvent roundStart @ Lua/ae_instinct.lua
- LuaEvent think @ Lua/ae_instinct.lua
- LuaPatch Barotrauma.EnemyAIController::Update [AdaptiveEuropa.Jammer.Steer] @ Lua/ae_jammer.lua
- LuaPatch Barotrauma.Items.Components.Turret::TryLaunch [AdaptiveEuropa.Jammer.Turrets] @ Lua/ae_jammer.lua
- LuaEvent character.death @ Lua/ae_jammer.lua
- LuaEvent roundEnd @ Lua/ae_jammer.lua
- LuaEvent roundStart @ Lua/ae_jammer.lua
- LuaEvent think @ Lua/ae_jammer.lua
- LuaEvent roundStart @ Lua/ae_journal.lua
- LuaEvent character.death @ Lua/ae_legend.lua
- LuaEvent roundEnd @ Lua/ae_legend.lua
- LuaEvent roundStart @ Lua/ae_legend.lua
- LuaEvent think @ Lua/ae_legend.lua
- LuaEvent item.created @ Lua/ae_lure.lua
- LuaEvent roundEnd @ Lua/ae_lure.lua
- LuaEvent roundStart @ Lua/ae_lure.lua
- LuaEvent think @ Lua/ae_lure.lua
- LuaEvent think @ Lua/ae_memory.lua
- LuaEvent character.damageLimb @ Lua/ae_mind.lua
- LuaEvent character.death @ Lua/ae_mind.lua
- LuaEvent roundEnd @ Lua/ae_mind.lua
- LuaEvent roundStart @ Lua/ae_mind.lua
- LuaEvent think @ Lua/ae_mind.lua
- LuaEvent character.death @ Lua/ae_pirates.lua
- LuaEvent roundEnd @ Lua/ae_pirates.lua
- LuaEvent roundStart @ Lua/ae_pirates.lua
- LuaPatch Barotrauma.EnemyAIController::SelectTarget [AdaptiveEuropa.Raiders.Unseen] @ Lua/ae_raiders.lua
- LuaPatch Barotrauma.HumanAIController::Update [AdaptiveEuropa.Raiders.Swim] @ Lua/ae_raiders.lua
- LuaPatch Barotrauma.Items.Components.Turret::TryLaunch [AdaptiveEuropa.Raiders.Turrets] @ Lua/ae_raiders.lua
- LuaPatch Barotrauma.ShipCommandManager::UpdateNavigation [AdaptiveEuropa.Raiders.Navigation] @ Lua/ae_raiders.lua
- LuaEvent roundEnd @ Lua/ae_raiders.lua
- LuaEvent roundStart @ Lua/ae_raiders.lua
- LuaEvent think @ Lua/ae_raiders.lua
- LuaPatch Barotrauma.HumanAIController::Update [AdaptiveEuropa.Repulse.Swim] @ Lua/ae_repulse.lua
- LuaEvent roundEnd @ Lua/ae_repulse.lua
- LuaEvent roundStart @ Lua/ae_repulse.lua
- LuaEvent think @ Lua/ae_repulse.lua
- LuaEvent roundEnd @ Lua/ae_rescue.lua
- LuaEvent roundStart @ Lua/ae_rescue.lua
- LuaEvent think @ Lua/ae_rescue.lua
- LuaEvent character.damageLimb @ Lua/ae_server.lua
- LuaEvent character.death @ Lua/ae_server.lua
- LuaEvent roundEnd @ Lua/ae_server.lua
- LuaEvent roundStart @ Lua/ae_server.lua
- LuaEvent think @ Lua/ae_server.lua
- LuaEvent chatMessage @ Lua/ae_settings.lua
- LuaEvent client.connected @ Lua/ae_settings.lua
- LuaEvent roundStart @ Lua/ae_sp.lua
- LuaEvent think @ Lua/ae_sp.lua
- LuaEvent character.death @ Lua/ae_tactics.lua
- LuaEvent roundEnd @ Lua/ae_tactics.lua
- LuaEvent roundStart @ Lua/ae_tactics.lua
- LuaEvent think @ Lua/ae_tactics.lua
- LuaPatch Barotrauma.Items.Components.Turret::TryLaunch [AdaptiveEuropa.Thalamus.Turrets] @ Lua/ae_thalamus.lua
- LuaEvent roundEnd @ Lua/ae_thalamus.lua
- LuaEvent roundStart @ Lua/ae_thalamus.lua
- LuaEvent think @ Lua/ae_thalamus.lua
- LuaEvent roundEnd @ Lua/ae_tuning.lua
- LuaEvent roundStart @ Lua/ae_tuning.lua
- LuaEvent character.death @ Lua/ae_wits.lua
- LuaEvent roundEnd @ Lua/ae_wits.lua
- LuaEvent roundStart @ Lua/ae_wits.lua
- LuaEvent think @ Lua/ae_wits.lua
- LuaEvent chatMessage @ Lua/ae_world.lua
- LuaEvent roundEnd @ Lua/ae_world.lua
- LuaEvent roundStart @ Lua/ae_world.lua
- LuaEvent think @ Lua/ae_world.lua

### Definition candidate tags

- Affliction: 7
- Item: 5

