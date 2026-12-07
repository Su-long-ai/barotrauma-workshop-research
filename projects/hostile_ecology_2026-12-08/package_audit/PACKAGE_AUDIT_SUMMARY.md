# Hostile Ecology Package Audit Summary

## AVP-Aliens — 2510534927

- files: 466
- bytes: 30771727
- identifiers: 5070
- interesting identifiers: 3930
- overrides: 0
- Lua hooks found: 0
- Harmony/C# textual patches found: 0
- DLLs: 0
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"AccentColor": "{R:147 G:112 B:219 A:255}", "corepackage": "False", "expectedhash": "0B51448F6791A12B77E99EB3055B7AD0", "gameversion": "1.15.34.1", "modversion": "1.0.109", "name": "AVP-Aliens", "steamworkshopid": "2510534927"}

### Interesting identifier tags

- EventSet: 2614
- Affliction: 571
- Item: 324
- item: 257
- Eventset: 94
- affliction: 36
- MonsterMission: 23
- Character: 9
- LocationType: 2

## AVP-Predators — 2542258497

- files: 183
- bytes: 11899944
- identifiers: 1932
- interesting identifiers: 1677
- overrides: 0
- Lua hooks found: 0
- Harmony/C# textual patches found: 0
- DLLs: 0
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"corepackage": "False", "expectedhash": "D00D391DC2AB56545D31A5D6CA43475F", "gameversion": "1.11.5.0", "modversion": "1.0.34", "name": "AVP-Predators", "steamworkshopid": "2542258497"}

### Interesting identifier tags

- Item: 781
- EventSet: 561
- Affliction: 191
- item: 88
- Eventset: 31
- Character: 16
- npcset: 5
- MonsterMission: 2
- job: 1
- LocationType: 1

## Anomalous Artefacts — 3169653196

- files: 231
- bytes: 28823662
- identifiers: 3314
- interesting identifiers: 2505
- overrides: 0
- Lua hooks found: 0
- Harmony/C# textual patches found: 0
- DLLs: 0
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"corepackage": "False", "expectedhash": "8649E3569220C3CE5609CCF6DD93B99A", "gameversion": "1.13.5.0", "modversion": "1.0.53", "name": "Anomalous Artefacts", "steamworkshopid": "3169653196"}

### Interesting identifier tags

- Item: 1567
- Affliction: 878
- Character: 43
- affliction: 12
- LocationType: 3
- MonsterMission: 1
- npcset: 1

## XCOM:TFTA — 3428506670

- files: 2251
- bytes: 286586109
- identifiers: 11971
- interesting identifiers: 7530
- overrides: 0
- Lua hooks found: 90
- Harmony/C# textual patches found: 7
- DLLs: 0
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"AccentColor": "{R:255 G:255 B:255 A:255}", "corepackage": "False", "expectedhash": "92B39E54308D2B38C22C7D98C0AE8FFE", "gameversion": "1.15.34.1", "modversion": "2.7", "name": "XCOM Terror From The Abyss", "steamworkshopid": "3428506670"}
  - Dependency: {"SteamAppIds": "", "identifier": "luacsforbarotrauma", "ids": "2559634234,3693624471", "isoptional": "False", "names": "LuaCsForBarotrauma,LuaCsForBarotraumaPlugin", "order": "None"}

### Text-visible hook / patch targets

- C# canPutTarget,
                        postfix: new HarmonyMethod(
                            typeof(CosmeticProstheticPrototypePlugin @ CSharp/Shared/CosmeticProstheticPrototype.cs
- C# drawTarget,
                        prefix: new HarmonyMethod(
                            typeof(CosmeticProstheticPrototypePlugin @ CSharp/Shared/CosmeticProstheticPrototype.cs
- C# intactTarget,
                        prefix: new HarmonyMethod(
                            typeof(CosmeticProstheticPrototypePlugin @ CSharp/Shared/CosmeticProstheticPrototype.cs
- C# target,
                    postfix: new HarmonyMethod(
                        typeof(CosmeticProstheticPrototypePlugin @ CSharp/Shared/CosmeticProstheticPrototype.cs
- C# AccessTools.Method(typeof(Character @ CSharp/Shared/MECProstheticPreinstall.cs
- C# AccessTools.Method(typeof(GameSession @ CSharp/Shared/MECProstheticPreinstall.cs
- C# target, postfix: new HarmonyMethod(postfix @ CSharp/Shared/WearableDrawOrder.cs
- Lua XCOM_TriggerCodexTeleport @ Lua/Autorun/CodexTeleport.lua
- Lua XCOM_TriggerHunterTeleport @ Lua/Autorun/CodexTeleport.lua
- Lua roundEnd @ Lua/Autorun/CodexTeleport.lua
- Lua think @ Lua/Autorun/CodexTeleport.lua
- Lua item.equip @ Lua/Autorun/Launcher/ShoulderLauncher2.lua
- Lua roundEnd @ Lua/Autorun/Launcher/ShoulderLauncher2.lua
- Lua xcom_shoulder_cannon_update2 @ Lua/Autorun/Launcher/ShoulderLauncher2.lua
- Lua roundEnd @ Lua/Autorun/Missile/NanoMissile.lua
- Lua xcom_nano_swarm_emit @ Lua/Autorun/Missile/NanoMissile.lua
- Lua xcom_nano_swarm_guide @ Lua/Autorun/Missile/NanoMissile.lua
- Lua 1014PumbInSprite @ Lua/Autorun/ReloadShotGun/AlloyCannon.lua
- Lua 1014PumbOutSprite @ Lua/Autorun/ReloadShotGun/AlloyCannon.lua
- Lua AlloyCannonReload @ Lua/Autorun/ReloadShotGun/AlloyCannon.lua
- Lua AlloyCannonRemoved @ Lua/Autorun/ReloadShotGun/AlloyCannon.lua
- Lua Barotrauma.Character @ Lua/Autorun/ReloadShotGun/AlloyCannon.lua
- Lua Barotrauma.Character::ControlLocalPlayer @ Lua/Autorun/ReloadShotGun/AlloyCannon.lua
- Lua 1014PumbInSprite @ Lua/Autorun/ReloadShotGun/SPAX12.lua
- Lua 1014PumbOutSprite @ Lua/Autorun/ReloadShotGun/SPAX12.lua
- Lua Barotrauma.Character @ Lua/Autorun/ReloadShotGun/SPAX12.lua
- Lua Barotrauma.Character::ControlLocalPlayer @ Lua/Autorun/ReloadShotGun/SPAX12.lua
- Lua SPAX12Reload @ Lua/Autorun/ReloadShotGun/SPAX12.lua
- Lua SPAX12Removed @ Lua/Autorun/ReloadShotGun/SPAX12.lua
- Lua AlloyCannonReload @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua AlloyCannonRemoved @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua Barotrauma.Character @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua Barotrauma.Character::Control @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua SPAX12Reload @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua SPAX12Removed @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua X12HAXReload @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua X12HAXRemoved @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua X2197Reload @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua X2197Removed @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua XCOM2T2shotgunReload @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua XCOM2T2shotgunRemoved @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua XCOM2shotgunReload @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua XCOM2shotgunRemoved @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua XCOMT2shotgunReload @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua XCOMT2shotgunRemoved @ Lua/Autorun/ReloadShotGun/ServerSync.lua
- Lua 1014PumbInSprite @ Lua/Autorun/ReloadShotGun/X12HAX.lua
- Lua 1014PumbOutSprite @ Lua/Autorun/ReloadShotGun/X12HAX.lua
- Lua Barotrauma.Character @ Lua/Autorun/ReloadShotGun/X12HAX.lua
- Lua Barotrauma.Character::ControlLocalPlayer @ Lua/Autorun/ReloadShotGun/X12HAX.lua
- Lua X12HAXReload @ Lua/Autorun/ReloadShotGun/X12HAX.lua
- Lua X12HAXRemoved @ Lua/Autorun/ReloadShotGun/X12HAX.lua
- Lua 1014PumbInSprite @ Lua/Autorun/ReloadShotGun/X2197.lua
- Lua 1014PumbOutSprite @ Lua/Autorun/ReloadShotGun/X2197.lua
- Lua Barotrauma.Character @ Lua/Autorun/ReloadShotGun/X2197.lua
- Lua Barotrauma.Character::ControlLocalPlayer @ Lua/Autorun/ReloadShotGun/X2197.lua
- Lua X2197Reload @ Lua/Autorun/ReloadShotGun/X2197.lua
- Lua X2197Removed @ Lua/Autorun/ReloadShotGun/X2197.lua
- Lua 1014PumbInSprite @ Lua/Autorun/ReloadShotGun/XCOM2T2shotgun.lua
- Lua 1014PumbOutSprite @ Lua/Autorun/ReloadShotGun/XCOM2T2shotgun.lua
- Lua Barotrauma.Character @ Lua/Autorun/ReloadShotGun/XCOM2T2shotgun.lua
- Lua Barotrauma.Character::ControlLocalPlayer @ Lua/Autorun/ReloadShotGun/XCOM2T2shotgun.lua
- Lua XCOM2T2shotgunReload @ Lua/Autorun/ReloadShotGun/XCOM2T2shotgun.lua
- Lua XCOMT2shotgunRemoved @ Lua/Autorun/ReloadShotGun/XCOM2T2shotgun.lua
- Lua 1014PumbInSprite @ Lua/Autorun/ReloadShotGun/XCOM2shotgun.lua
- Lua 1014PumbOutSprite @ Lua/Autorun/ReloadShotGun/XCOM2shotgun.lua
- Lua Barotrauma.Character @ Lua/Autorun/ReloadShotGun/XCOM2shotgun.lua
- Lua Barotrauma.Character::ControlLocalPlayer @ Lua/Autorun/ReloadShotGun/XCOM2shotgun.lua
- Lua XCOM2shotgunReload @ Lua/Autorun/ReloadShotGun/XCOM2shotgun.lua
- Lua XCOM2shotgunRemoved @ Lua/Autorun/ReloadShotGun/XCOM2shotgun.lua
- Lua item.equip @ Lua/Autorun/XCOM_MEC_Restriction.lua
- Lua character.created @ Lua/Autorun/XCOM_MECisMachine.lua
- Lua client.connected @ Lua/Autorun/XCOM_MECisMachine.lua
- Lua think @ Lua/Autorun/XCOM_MECisMachine.lua
- Lua signalReceived.XCOM_Door1 @ Lua/Autorun/teleport.lua
- Lua signalReceived.XCOM_Door2 @ Lua/Autorun/teleport.lua
- Lua signalReceived.XCOM_door2 @ Lua/Autorun/teleport.lua
- Lua signalReceived.xcom_door1 @ Lua/Autorun/teleport.lua
- Lua think @ Lua/Autorun/teleport.lua
- Lua xcom.alien_jam @ Lua/Autorun/xcom_alien_jam.lua
- Lua xcom.alien_jam_end @ Lua/Autorun/xcom_alien_jam.lua
- Lua Barotrauma.Item @ Lua/Autorun/xcom_weapon_disable.lua
- Lua Barotrauma.Item::Use @ Lua/Autorun/xcom_weapon_disable.lua
- Lua item.created @ Lua/Autorun/xcom_weapon_disable.lua
- Lua item.removed @ Lua/Autorun/xcom_weapon_disable.lua
- Lua think @ Lua/Autorun/xcom_weapon_disable.lua
- Lua xcom.weapon_disable @ Lua/Autorun/xcom_weapon_disable.lua
- Lua Barotrauma.Character @ Lua/Autorun/zoom.lua
- Lua Barotrauma.Character::ControlLocalPlayer @ Lua/Autorun/zoom.lua
- Lua Barotrauma.Items.Components.Holdable @ Lua/Scripts/NoCollisionHoldable.lua
- Lua Barotrauma.Items.Components.Holdable::OnPusherCollision @ Lua/Scripts/NoCollisionHoldable.lua
- Lua Barotrauma.AnimController @ Lua/Scripts/PowerArmorPainSuppression.lua
- Lua Barotrauma.AnimController::GetAimWobble @ Lua/Scripts/PowerArmorPainSuppression.lua
- Lua Barotrauma.Character @ Lua/Scripts/PowerArmorPainSuppression.lua
- Lua Barotrauma.Character::CalculateMovementPenalty @ Lua/Scripts/PowerArmorPainSuppression.lua
- Lua XCOM_ConvertTag @ Lua/Scripts/Server/init.lua
- Lua Barotrauma.Character @ Lua/Scripts/Shared/shared.lua
- Lua Barotrauma.Character::get_IsHuman @ Lua/Scripts/Shared/shared.lua

### Interesting identifier tags

- Item: 3446
- Affliction: 2130
- Character: 1611
- EventSet: 89
- LocationType: 82
- Talent: 76
- MonsterMission: 22
- npcset: 21
- talent: 19
- item: 9
- job: 8
- affliction: 6
- NpcSet: 5
- Job: 4
- Faction: 2

## Better Submarine Upgrades — 3786423733

- files: 14
- bytes: 1007832
- identifiers: 52
- interesting identifiers: 10
- overrides: 0
- Lua hooks found: 9
- Harmony/C# textual patches found: 0
- DLLs: 0
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"corepackage": "False", "expectedhash": "C87AAB845890C825DB7DD82319489DFC", "gameversion": "1.13.4.0", "modversion": "1.1.6", "name": "Better Submarine Upgrades - 更好的潜艇升级", "steamworkshopid": "3786423733"}

### Text-visible hook / patch targets

- Lua gameStarted @ Lua/Autorun/EnemyUpgradeSync.lua
- Lua mapGenerationFinished @ Lua/Autorun/EnemyUpgradeSync.lua
- Lua roundStart @ Lua/Autorun/EnemyUpgradeSync.lua
- Lua submarineLoaded @ Lua/Autorun/EnemyUpgradeSync.lua
- Lua gameStarted @ Lua/Autorun/NpcSightLinkTurretUpgrade.lua
- Lua mapGenerationFinished @ Lua/Autorun/NpcSightLinkTurretUpgrade.lua
- Lua roundStart @ Lua/Autorun/NpcSightLinkTurretUpgrade.lua
- Lua submarineLoaded @ Lua/Autorun/NpcSightLinkTurretUpgrade.lua
- Lua roundStart @ Lua/Autorun/PlantScanner.lua

### Interesting identifier tags

- UpgradeCategory: 10

## Enhanced Pirates reconstructed — 3790825866

- files: 143
- bytes: 14148716
- identifiers: 3155
- interesting identifiers: 2717
- overrides: 0
- Lua hooks found: 103
- Harmony/C# textual patches found: 0
- DLLs: 0
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"corepackage": "False", "expectedhash": "305C3647EB89F107210985B6F021617F", "gameversion": "1.13.4.0", "modversion": "1.0.1.38", "name": "Enhanced Pirates and Faction Bounty - Reconstructed 增强海盗与派系清剿_重构版", "steamworkshopid": "3790825866"}

### Text-visible hook / patch targets

- Lua PirateAI.BlockadeMap.Inject @ Lua/PirateAI/BlockadeMap.lua
- Lua PirateAI.BlockadeMap.Inject::Barotrauma.CampaignMode @ Lua/PirateAI/BlockadeMap.lua
- Lua PirateAI.BlockadeMap.InjectBefore @ Lua/PirateAI/BlockadeMap.lua
- Lua PirateAI.BlockadeMap.InjectBefore::Barotrauma.CampaignMode @ Lua/PirateAI/BlockadeMap.lua
- Lua PirateAI.BlockadeMap.StyleSwap @ Lua/PirateAI/BlockadeMap.lua
- Lua PirateAI.BlockadeMap.StyleSwap::Barotrauma.GUIStyle @ Lua/PirateAI/BlockadeMap.lua
- Lua PirateAI.BlockadeMap.TooltipSwap @ Lua/PirateAI/BlockadeMap.lua
- Lua PirateAI.BlockadeMap.TooltipSwap::Barotrauma.TextManager @ Lua/PirateAI/BlockadeMap.lua
- Lua roundStart @ Lua/PirateAI/BlockadeMap.lua
- Lua PirateAI.BossHealthBar.ApplyAttack @ Lua/PirateAI/BossHealthBar.lua
- Lua PirateAI.BossHealthBar.ApplyAttack::Barotrauma.Character @ Lua/PirateAI/BossHealthBar.lua
- Lua PirateAI.ClownBall.Inject @ Lua/PirateAI/ClownBall.lua
- Lua PirateAI.ClownBall.Inject::Barotrauma.CampaignMode @ Lua/PirateAI/ClownBall.lua
- Lua update @ Lua/PirateAI/CommandFallback.lua
- Lua PirateAI.CrewInject.Before @ Lua/PirateAI/CrewInject.lua
- Lua PirateAI.CrewInject.Before::Barotrauma.PirateMission @ Lua/PirateAI/CrewInject.lua
- Lua PirateAI.Defense.CombatPriority @ Lua/PirateAI/Defense.lua
- Lua PirateAI.Defense.CombatPriority::Barotrauma.AIObjectiveCombat @ Lua/PirateAI/Defense.lua
- Lua PirateAI.DivingGear.NeedsGear @ Lua/PirateAI/DivingGear.lua
- Lua PirateAI.DivingGear.NeedsGear::Barotrauma.HumanAIController @ Lua/PirateAI/DivingGear.lua
- Lua PirateAI.DivingGear.fetchSpeed @ Lua/PirateAI/DivingGear.lua
- Lua PirateAI.DivingGear.fetchSpeed::Barotrauma.Character @ Lua/PirateAI/DivingGear.lua
- Lua PirateAI.EliteCrew.InitializeCharacter @ Lua/PirateAI/EliteCrew.lua
- Lua PirateAI.EliteCrew.InitializeCharacter::Barotrauma.HumanPrefab @ Lua/PirateAI/EliteCrew.lua
- Lua PirateAI.EmergencyMobilization.speed @ Lua/PirateAI/EmergencyMobilization.lua
- Lua PirateAI.EmergencyMobilization.speed::Barotrauma.Character @ Lua/PirateAI/EmergencyMobilization.lua
- Lua roundStart @ Lua/PirateAI/EnemyHullHP.lua
- Lua submarineLoaded @ Lua/PirateAI/EnemyHullHP.lua
- Lua PirateAI.EnemyScaling.NavAfter @ Lua/PirateAI/EnemyScaling.lua
- Lua PirateAI.EnemyScaling.NavAfter::Barotrauma.ShipCommandManager @ Lua/PirateAI/EnemyScaling.lua
- Lua PirateAI.EnemyScaling.NavBefore @ Lua/PirateAI/EnemyScaling.lua
- Lua PirateAI.EnemyScaling.NavBefore::Barotrauma.ShipCommandManager @ Lua/PirateAI/EnemyScaling.lua
- Lua roundStart @ Lua/PirateAI/EnemyScaling.lua
- Lua submarineLoaded @ Lua/PirateAI/EnemyScaling.lua
- Lua PirateAI.HuskCultTransport.StateChange @ Lua/PirateAI/HuskCultTransport.lua
- Lua PirateAI.HuskCultTransport.StateChange::Barotrauma.Mission @ Lua/PirateAI/HuskCultTransport.lua
- Lua PirateAI.IdleScheduler.Act @ Lua/PirateAI/IdleScheduler.lua
- Lua PirateAI.IdleScheduler.Act::Barotrauma.AIObjectiveIdle @ Lua/PirateAI/IdleScheduler.lua
- Lua PirateAI.Intercept.IsValidTarget @ Lua/PirateAI/Intercept.lua
- Lua PirateAI.Intercept.IsValidTarget::Barotrauma.Items.Components.Turret @ Lua/PirateAI/Intercept.lua
- Lua PirateAI.LoadItems.1 @ Lua/PirateAI/LoadItems.lua
- Lua PirateAI.LoadItems.1::Barotrauma.AIObjectiveLoadItem @ Lua/PirateAI/LoadItems.lua
- Lua PirateAI.LoadItems.2 @ Lua/PirateAI/LoadItems.lua
- Lua PirateAI.LoadItems.2::Barotrauma.AIObjectiveLoadItem @ Lua/PirateAI/LoadItems.lua
- Lua roundEnd @ Lua/PirateAI/Main.lua
- Lua PirateAI.MissionDebug.SetLevel @ Lua/PirateAI/MissionDebug.lua
- Lua PirateAI.MissionDebug.SetLevel::Barotrauma.PirateMission @ Lua/PirateAI/MissionDebug.lua
- Lua PirateAI.MutatedHuskDisguise.IsFriendly @ Lua/PirateAI/MutatedHuskDisguise.lua
- Lua PirateAI.MutatedHuskDisguise.IsFriendly::Barotrauma.HumanAIController @ Lua/PirateAI/MutatedHuskDisguise.lua
- Lua PirateAI.MutatedHuskDoorBreak.UpdateTargets @ Lua/PirateAI/MutatedHuskDoorBreak.lua
- Lua PirateAI.MutatedHuskDoorBreak.UpdateTargets::Barotrauma.EnemyAIController @ Lua/PirateAI/MutatedHuskDoorBreak.lua
- Lua PirateAI.MutatedHuskPilferer.Grab @ Lua/PirateAI/MutatedHuskPilferer.lua
- Lua PirateAI.MutatedHuskPilferer.Grab::Barotrauma.Character @ Lua/PirateAI/MutatedHuskPilferer.lua
- Lua PirateAI.PriorityProbe @ Lua/PirateAI/PriorityProbe.lua
- Lua PirateAI.PriorityProbe::Barotrauma.AIObjectiveManager @ Lua/PirateAI/PriorityProbe.lua
- Lua PirateAI.Reactor.2 @ Lua/PirateAI/Reactor.lua
- Lua PirateAI.Reactor.2::Barotrauma.Items.Components.Reactor @ Lua/PirateAI/Reactor.lua
- Lua PirateAI.Reactor.3 @ Lua/PirateAI/Reactor.lua
- Lua PirateAI.Reactor.3::Barotrauma.Items.Components.Reactor @ Lua/PirateAI/Reactor.lua
- Lua PirateAI.RepairTriage.1 @ Lua/PirateAI/RepairTriage.lua
- Lua PirateAI.RepairTriage.1::Barotrauma.AIObjectiveRepairItems @ Lua/PirateAI/RepairTriage.lua
- Lua PirateAI.RepairTriage.FirePriority @ Lua/PirateAI/RepairTriage.lua
- Lua PirateAI.RepairTriage.FirePriority::Barotrauma.AIObjectiveExtinguishFire @ Lua/PirateAI/RepairTriage.lua
- Lua PirateAI.RepairTriage.FixLeaksTargetPriority @ Lua/PirateAI/RepairTriage.lua
- Lua PirateAI.RepairTriage.FixLeaksTargetPriority::Barotrauma.AIObjectiveFixLeaks @ Lua/PirateAI/RepairTriage.lua
- Lua PirateAI.RepairTriage.MedicRescue @ Lua/PirateAI/RepairTriage.lua
- Lua PirateAI.RepairTriage.MedicRescue::Barotrauma.AIObjectiveRescue @ Lua/PirateAI/RepairTriage.lua
- Lua PirateAI.SaveRyan.IsFriendly @ Lua/PirateAI/SaveRyan.lua
- Lua PirateAI.SaveRyan.IsFriendly::Barotrauma.HumanAIController @ Lua/PirateAI/SaveRyan.lua
- Lua PirateAI.SaveRyan.MissionEnd @ Lua/PirateAI/SaveRyan.lua
- Lua PirateAI.SaveRyan.MissionEnd::Barotrauma.Mission @ Lua/PirateAI/SaveRyan.lua
- Lua PirateAI.SaveRyan.SuppressSuccessMessage @ Lua/PirateAI/SaveRyan.lua
- Lua PirateAI.SaveRyan.SuppressSuccessMessage::Barotrauma.Mission @ Lua/PirateAI/SaveRyan.lua
- Lua PirateAI.ShipCommandTweaks.1 @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.1::Barotrauma.ShipCommandManager @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.2 @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.2::Barotrauma.ShipIssueWorker @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.3 @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.3::Barotrauma.ShipIssueWorker @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.4 @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.4::Barotrauma.ShipIssueWorker @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.5 @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.5::Barotrauma.Character @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.6 @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.6::Barotrauma.Character @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.7 @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.7::Barotrauma.ShipIssueWorker @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.8 @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.8::Barotrauma.ShipIssueWorker @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.9 @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.ShipCommandTweaks.9::Barotrauma.ShipIssueWorker @ Lua/PirateAI/ShipCommandTweaks.lua
- Lua PirateAI.TestBoss.Inject @ Lua/PirateAI/TestBoss.lua
- Lua PirateAI.TestBoss.Inject::Barotrauma.CampaignMode @ Lua/PirateAI/TestBoss.lua
- Lua think @ Lua/PirateAI/ThinkBus.lua
- Lua PirateAI.TurretGuard.1 @ Lua/PirateAI/TurretGuard.lua
- Lua PirateAI.TurretGuard.1::Barotrauma.Items.Components.Turret @ Lua/PirateAI/TurretGuard.lua
- Lua PirateAI.TurretPreSpin.Update @ Lua/PirateAI/TurretPreSpin.lua
- Lua PirateAI.TurretPreSpin.Update::Barotrauma.Items.Components.Turret @ Lua/PirateAI/TurretPreSpin.lua
- Lua characterCreated @ Lua/PirateAI/TurretRange.lua
- Lua roundStart @ Lua/PirateAI/TurretRange.lua
- Lua submarineLoaded @ Lua/PirateAI/TurretRange.lua
- Lua PirateAI.WaterHunter.StateChange @ Lua/PirateAI/WaterHunter.lua
- Lua PirateAI.WaterHunter.StateChange::Barotrauma.Mission @ Lua/PirateAI/WaterHunter.lua

### Interesting identifier tags

- Item: 1773
- talent: 411
- Character: 379
- Affliction: 88
- job: 53
- npcset: 6
- EventSet: 4
- Talent: 3

## XCOM Alien Intelligence Patch — 3797834409

- files: 62
- bytes: 2416458
- identifiers: 22
- interesting identifiers: 18
- overrides: 0
- Lua hooks found: 0
- Harmony/C# textual patches found: 12
- DLLs: 14
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"AccentColor": "{R:255 G:255 B:255 A:255}", "corepackage": "False", "expectedhash": "599E9AAD8E501215603D2EFF93160456", "gameversion": "1.15.33.2", "modversion": "1.10", "name": "XCOM Alien Intelligence Patch", "steamworkshopid": "3797834409"}

### Text-visible hook / patch targets

- C# afterUpdate,
                postfix: new HarmonyMethod(
                    typeof(AlienTeleportFallbackPlugin @ CSharp/Shared/AlienTeleportFallback.cs
- C# teleport,
                prefix: new HarmonyMethod(
                    typeof(AlienTeleportFallbackPlugin @ CSharp/Shared/AlienTeleportFallback.cs
- C# AccessTools.Method(typeof(GameScreen @ CSharp/Shared/NpcCover.cs
- C# AccessTools.Method(typeof(GameSession @ CSharp/Shared/NpcCover.cs
- C# AccessTools.Method(typeof(Projectile @ CSharp/Shared/NpcCover.cs
- C# AccessTools.Method(typeof(Submarine @ CSharp/Shared/NpcCover.cs
- C# raycast, postfix: new HarmonyMethod(GetType( @ CSharp/Shared/NpcCover.cs
- C# AccessTools.Method(typeof(AIObjectiveCombat @ CSharp/Shared/NpcCoverAI.Aim.cs
- C# AccessTools.Method(typeof(Submarine @ CSharp/Shared/NpcCoverAI.Aim.cs
- C# AccessTools.Method(typeof(EnemyAIController @ CSharp/Shared/NpcCoverAI.cs
- C# AccessTools.Method(typeof(HumanAIController @ CSharp/Shared/NpcCoverAI.cs
- C# AccessTools.Method(typeof(HumanoidAnimController @ CSharp/Shared/NpcCoverAI.cs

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

### Interesting identifier tags

- Item: 17
- npcset: 1

## Adaptive Europa — 3810623890

- files: 73
- bytes: 1718221
- identifiers: 40
- interesting identifiers: 35
- overrides: 0
- Lua hooks found: 107
- Harmony/C# textual patches found: 0
- DLLs: 0
- XML parse errors: 0

### Package manifests

- filelist.xml attrs={"AccentColor": "{R:255 G:255 B:255 A:255}", "corepackage": "False", "expectedhash": "04BDC15BCC11C452A380B1EC432EE3FC", "gameversion": "1.15.34.1", "modversion": "0.45.0", "name": "Adaptive Europa", "steamworkshopid": "3810623890"}

### Text-visible hook / patch targets

- Lua AdaptiveEuropa.PauseMenu @ Lua/Autorun/ae_client.lua
- Lua AdaptiveEuropa.PauseMenu::Barotrauma.GUI @ Lua/Autorun/ae_client.lua
- Lua roundEnd @ Lua/Autorun/ae_client.lua
- Lua roundStart @ Lua/Autorun/ae_client.lua
- Lua think @ Lua/Autorun/ae_client.lua
- Lua roundEnd @ Lua/Autorun/main.lua
- Lua roundStart @ Lua/Autorun/main.lua
- Lua AdaptiveEuropa.<name> @ Lua/ae_api.lua
- Lua chatMessage @ Lua/ae_bestiary.lua
- Lua roundStart @ Lua/ae_bestiary.lua
- Lua roundEnd @ Lua/ae_bots.lua
- Lua roundStart @ Lua/ae_bots.lua
- Lua think @ Lua/ae_bots.lua
- Lua character.death @ Lua/ae_cunning.lua
- Lua roundEnd @ Lua/ae_cunning.lua
- Lua roundStart @ Lua/ae_cunning.lua
- Lua think @ Lua/ae_cunning.lua
- Lua character.death @ Lua/ae_director.lua
- Lua roundEnd @ Lua/ae_director.lua
- Lua roundStart @ Lua/ae_director.lua
- Lua think @ Lua/ae_director.lua
- Lua character.death @ Lua/ae_echo.lua
- Lua roundEnd @ Lua/ae_echo.lua
- Lua roundStart @ Lua/ae_echo.lua
- Lua think @ Lua/ae_echo.lua
- Lua character.death @ Lua/ae_influence.lua
- Lua roundEnd @ Lua/ae_influence.lua
- Lua roundStart @ Lua/ae_influence.lua
- Lua AdaptiveEuropa.Instinct.Blast @ Lua/ae_instinct.lua
- Lua AdaptiveEuropa.Instinct.Blast::Barotrauma.Explosion @ Lua/ae_instinct.lua
- Lua character.death @ Lua/ae_instinct.lua
- Lua roundEnd @ Lua/ae_instinct.lua
- Lua roundStart @ Lua/ae_instinct.lua
- Lua think @ Lua/ae_instinct.lua
- Lua AdaptiveEuropa.Jammer.Steer @ Lua/ae_jammer.lua
- Lua AdaptiveEuropa.Jammer.Steer::Barotrauma.EnemyAIController @ Lua/ae_jammer.lua
- Lua AdaptiveEuropa.Jammer.Turrets @ Lua/ae_jammer.lua
- Lua AdaptiveEuropa.Jammer.Turrets::Barotrauma.Items.Components.Turret @ Lua/ae_jammer.lua
- Lua character.death @ Lua/ae_jammer.lua
- Lua roundEnd @ Lua/ae_jammer.lua
- Lua roundStart @ Lua/ae_jammer.lua
- Lua think @ Lua/ae_jammer.lua
- Lua roundStart @ Lua/ae_journal.lua
- Lua character.death @ Lua/ae_legend.lua
- Lua roundEnd @ Lua/ae_legend.lua
- Lua roundStart @ Lua/ae_legend.lua
- Lua think @ Lua/ae_legend.lua
- Lua item.created @ Lua/ae_lure.lua
- Lua roundEnd @ Lua/ae_lure.lua
- Lua roundStart @ Lua/ae_lure.lua
- Lua think @ Lua/ae_lure.lua
- Lua think @ Lua/ae_memory.lua
- Lua character.damageLimb @ Lua/ae_mind.lua
- Lua character.death @ Lua/ae_mind.lua
- Lua roundEnd @ Lua/ae_mind.lua
- Lua roundStart @ Lua/ae_mind.lua
- Lua think @ Lua/ae_mind.lua
- Lua character.death @ Lua/ae_pirates.lua
- Lua roundEnd @ Lua/ae_pirates.lua
- Lua roundStart @ Lua/ae_pirates.lua
- Lua AdaptiveEuropa.Raiders.Navigation @ Lua/ae_raiders.lua
- Lua AdaptiveEuropa.Raiders.Navigation::Barotrauma.ShipCommandManager @ Lua/ae_raiders.lua
- Lua AdaptiveEuropa.Raiders.Swim @ Lua/ae_raiders.lua
- Lua AdaptiveEuropa.Raiders.Swim::Barotrauma.HumanAIController @ Lua/ae_raiders.lua
- Lua AdaptiveEuropa.Raiders.Turrets @ Lua/ae_raiders.lua
- Lua AdaptiveEuropa.Raiders.Turrets::Barotrauma.Items.Components.Turret @ Lua/ae_raiders.lua
- Lua AdaptiveEuropa.Raiders.Unseen @ Lua/ae_raiders.lua
- Lua AdaptiveEuropa.Raiders.Unseen::Barotrauma.EnemyAIController @ Lua/ae_raiders.lua
- Lua roundEnd @ Lua/ae_raiders.lua
- Lua roundStart @ Lua/ae_raiders.lua
- Lua think @ Lua/ae_raiders.lua
- Lua AdaptiveEuropa.Repulse.Swim @ Lua/ae_repulse.lua
- Lua AdaptiveEuropa.Repulse.Swim::Barotrauma.HumanAIController @ Lua/ae_repulse.lua
- Lua roundEnd @ Lua/ae_repulse.lua
- Lua roundStart @ Lua/ae_repulse.lua
- Lua think @ Lua/ae_repulse.lua
- Lua roundEnd @ Lua/ae_rescue.lua
- Lua roundStart @ Lua/ae_rescue.lua
- Lua think @ Lua/ae_rescue.lua
- Lua character.damageLimb @ Lua/ae_server.lua
- Lua character.death @ Lua/ae_server.lua
- Lua roundEnd @ Lua/ae_server.lua
- Lua roundStart @ Lua/ae_server.lua
- Lua think @ Lua/ae_server.lua
- Lua chatMessage @ Lua/ae_settings.lua
- Lua client.connected @ Lua/ae_settings.lua
- Lua roundStart @ Lua/ae_sp.lua
- Lua think @ Lua/ae_sp.lua
- Lua character.death @ Lua/ae_tactics.lua
- Lua roundEnd @ Lua/ae_tactics.lua
- Lua roundStart @ Lua/ae_tactics.lua
- Lua think @ Lua/ae_tactics.lua
- Lua AdaptiveEuropa.Thalamus.Turrets @ Lua/ae_thalamus.lua
- Lua AdaptiveEuropa.Thalamus.Turrets::Barotrauma.Items.Components.Turret @ Lua/ae_thalamus.lua
- Lua roundEnd @ Lua/ae_thalamus.lua
- Lua roundStart @ Lua/ae_thalamus.lua
- Lua think @ Lua/ae_thalamus.lua
- Lua roundEnd @ Lua/ae_tuning.lua
- Lua roundStart @ Lua/ae_tuning.lua
- Lua character.death @ Lua/ae_wits.lua
- Lua roundEnd @ Lua/ae_wits.lua
- Lua roundStart @ Lua/ae_wits.lua
- Lua think @ Lua/ae_wits.lua
- Lua chatMessage @ Lua/ae_world.lua
- Lua roundEnd @ Lua/ae_world.lua
- Lua roundStart @ Lua/ae_world.lua
- Lua think @ Lua/ae_world.lua

### Interesting identifier tags

- Character: 15
- Affliction: 9
- Item: 6
- affliction: 5

