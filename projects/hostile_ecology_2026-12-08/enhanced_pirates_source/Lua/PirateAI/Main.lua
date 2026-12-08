-- 海盗AI增强 - 主控制器
local LoadItems = require("PirateAI.LoadItems")
local Reactor = require("PirateAI.Reactor")
local RepairTriage = require("PirateAI.RepairTriage")
local BallastCleanup = require("PirateAI.BallastCleanup")
local DivingGear = require("PirateAI.DivingGear")
local EquipWeapon = require("PirateAI.EquipWeapon")
local Replenish = require("PirateAI.Replenish")
local EquipItems = require("PirateAI.EquipItems")
local UseTalents = require("PirateAI.UseTalents")
local CombatBehavior = require("PirateAI.CombatBehavior")
local TidyItems = require("PirateAI.TidyItems")
local OxygenSwap = require("PirateAI.OxygenSwap")
local Diagnostics = require("PirateAI.Diagnostics")
local CommandFallback = require("PirateAI.CommandFallback")
local TurretGuard = require("PirateAI.TurretGuard")
local ShipCommandTweaks = require("PirateAI.ShipCommandTweaks")
local AutonomousTurret = require("PirateAI.AutonomousTurret")
local TurretRange = require("PirateAI.TurretRange")
local TurretPreSpin = require("PirateAI.TurretPreSpin")
local Intercept = require("PirateAI.Intercept")
local ForceEnable = require("PirateAI.ForceEnable")
local MissionDebug = require("PirateAI.MissionDebug")
local CrewInject = require("PirateAI.CrewInject")
local IdleScheduler = require("PirateAI.IdleScheduler")
local BlockadeMap = require("PirateAI.BlockadeMap")
local BossHealthBar = require("PirateAI.BossHealthBar")
local ClownBall = require("PirateAI.ClownBall")
local TestBoss = require("PirateAI.TestBoss")
local Defense = require("PirateAI.Defense")
local SelfHeal = require("PirateAI.SelfHeal")
local MedicTriage = require("PirateAI.MedicTriage")
local PriorityProbe = require("PirateAI.PriorityProbe")
local EnemyHullHP = require("PirateAI.EnemyHullHP")
local EnemyScaling = require("PirateAI.EnemyScaling")
local SaveRyan = require("PirateAI.SaveRyan")
local WaterHunter = require("PirateAI.WaterHunter")
local HuskCultTransport = require("PirateAI.HuskCultTransport")
local RandomAppearance = require("PirateAI.RandomAppearance")
local EliteCrew = require("PirateAI.EliteCrew")
local ThinkBus = require("PirateAI.ThinkBus")
local HookBus = require("PirateAI.HookBus")
local Util = require("PirateAI.Util")
local Priorities = require("PirateAI.Priorities")
local Situation = require("PirateAI.Situation")
local EmergencyMobilization = require("PirateAI.EmergencyMobilization")
local SurvivalParams = require("PirateAI.SurvivalParams")
local MutatedHuskDisguise = require("PirateAI.MutatedHuskDisguise")
local MutatedHuskCrouch = require("PirateAI.MutatedHuskCrouch")
local MutatedHuskLoot = require("PirateAI.MutatedHuskLoot")
local MutatedHuskDoorBreak = require("PirateAI.MutatedHuskDoorBreak")
-- 2026-10-18：MutatedHuskGrabLock 已停用（飞扑后直接抱住，不再锁抱 1 秒）
local MutatedHuskPilferer = require("PirateAI.MutatedHuskPilferer")
local PerfProbe = require("PirateAI.PerfProbe")

local Main = {}

function Main.Initialize()
    -- 启动时对集中定义的优先级阶梯做一致性自检（防漂移）
    Priorities.Validate()
    SurvivalParams.Validate()

    -- 2026-10-18：探测 C# 高频补丁是否已加载（CSharp/Server，游戏内 Roslyn 编译）。
    --   成功 → 对应 Lua 模块的每帧钩子让位（避免重复执行）；
    --   失败 → 完整回退到 Lua 实现，行为与改造前一致。
    -- 手动覆盖：C# 确定已加载但探测失败时，把 FORCE_CS_HOTPATH 设为 true 可强制让位。
    local FORCE_CS_HOTPATH = nil   -- true / false / nil(自动探测)
    local CS_HOTPATH = false
    do
        -- 命名空间不能以 Barotrauma.Lua / Barotrauma.Cs / Barotrauma.LuaCs 开头：
        -- SafeLuaUserDataService.CanBeRegistered 对这三个前缀直接返回 false（安全沙箱）。
        -- Barotrauma.PirateAi 属于允许注册的 Barotrauma.* 分支。
        local candidates = {
            "Barotrauma.PirateAi.PirateAiHotPath",
            "Barotrauma.PirateAi.PirateAiHotPath, PirateAI_CSharp_Client",
            "Barotrauma.PirateAi.PirateAiHotPath, PirateAI_CSharp_Server",
        }
        for i = 1, #candidates do
            if pcall(LuaUserData.RegisterType, candidates[i]) then
                CS_HOTPATH = true
                break
            end
        end
    end
    if FORCE_CS_HOTPATH ~= nil then
        CS_HOTPATH = FORCE_CS_HOTPATH == true
    end
    print("[PirateAI] C# 高频补丁: "
        .. (CS_HOTPATH and "已加载（Lua 热路径让位）" or "未加载（使用 Lua 实现）"))

    -- 每个模块单独 pcall 启用：单个 hook 注册失败只影响该模块，
    -- 不会中断后续模块（尤其 CrewInject 人员过滤 / ShipCommandTweaks 炮手调度），避免连坐失效。
    local function safeEnable(name, enableFn)
        local ok, err = pcall(enableFn)
        if not ok then
            print("[PirateAI][ERROR] Enable " .. name .. " 失败: " .. tostring(err))
        end
    end

    -- 局势评估器最先启用：其余模块的决策钩子在运行时读取其缓存（先于 ThinkBus 注册即可）
    safeEnable("Situation", Situation.Enable)
    safeEnable("LoadItems", LoadItems.Enable)
    -- EmergencyMobilization 只有一个 ApplyMovementLimits 钩子，C# 已整体接管
    if not CS_HOTPATH then
        safeEnable("EmergencyMobilization", EmergencyMobilization.Enable)
    end
    safeEnable("Reactor", Reactor.Enable)
    safeEnable("RepairTriage", RepairTriage.Enable)
    safeEnable("BallastCleanup", BallastCleanup.Enable)
    -- C# 接管取装加速钩子；本模块其余逻辑（NeedsDivingGear / FindSafety / idle）仍在 Lua
    safeEnable("DivingGear", function() DivingGear.Enable(CS_HOTPATH) end)
    safeEnable("EquipWeapon", EquipWeapon.Enable)
    safeEnable("Replenish", Replenish.Enable)
    safeEnable("EquipItems", EquipItems.Enable)
    safeEnable("UseTalents", UseTalents.Enable)
    safeEnable("CombatBehavior", CombatBehavior.Enable)
    safeEnable("TidyItems", TidyItems.Enable)
    safeEnable("OxygenSwap", OxygenSwap.Enable)
    safeEnable("Diagnostics", Diagnostics.Enable)
    safeEnable("MissionDebug", MissionDebug.Enable)
    safeEnable("CrewInject", CrewInject.Enable)
    safeEnable("BlockadeMap", BlockadeMap.Enable)
    safeEnable("BossHealthBar", BossHealthBar.Enable)
    safeEnable("ClownBall", ClownBall.Enable)
    safeEnable("TestBoss", TestBoss.Enable)
    safeEnable("CommandFallback", CommandFallback.Enable)
    safeEnable("TurretGuard", TurretGuard.Enable)
    safeEnable("ShipCommandTweaks", ShipCommandTweaks.Enable)
    safeEnable("AutonomousTurret", AutonomousTurret.Enable)
    safeEnable("TurretRange", TurretRange.Enable)
    -- 敌舰 AI 炮塔预旋转/预热（移植自「更像队友 AI」的 PreSpinTurrets）
    -- C# 已接管 Turret.Update 热路径时让位
    if not CS_HOTPATH then
        safeEnable("TurretPreSpin", TurretPreSpin.Enable)
    end
    -- C# 接管 IsValidTarget 判定；拦截扫描（ThinkBus，0.5s）仍在 Lua
    safeEnable("Intercept", function() Intercept.Enable(CS_HOTPATH) end)
    safeEnable("ForceEnable", ForceEnable.Enable)
    safeEnable("Defense", Defense.Enable)
    safeEnable("SelfHeal", SelfHeal.Enable)
    safeEnable("MedicTriage", MedicTriage.Enable)
    safeEnable("PriorityProbe", PriorityProbe.Enable)
    safeEnable("EnemyHullHP", EnemyHullHP.Enable)
    safeEnable("EnemyScaling", EnemyScaling.Enable)
    safeEnable("SaveRyan", SaveRyan.Enable)
    safeEnable("WaterHunter", WaterHunter.Enable)
    -- 画皮实验体运输：敌艇内生成 1 只异变画皮（任务 huskculttransport）
    safeEnable("HuskCultTransport", HuskCultTransport.Enable)
    safeEnable("RandomAppearance", RandomAppearance.Enable)
    -- 预配置 NPC 天赋：spawnnpc 只在 #if SERVER 调 LoadTalents；Mission.CreateHuman 完全不调
    safeEnable("EliteCrew", EliteCrew.Enable)
    -- 异变画皮：画皮服装伪装由 XML 层（huskinfected 忽略规则）承担；本模块仍为 no-op
    -- （2026-10-17 已恢复"穿袍子/仪式灯笼 ⇒ 被画皮无视"的原版行为）
    safeEnable("MutatedHuskDisguise", MutatedHuskDisguise.Enable)
    -- 异变画皮：攻击倒地（失能）的人时改为蹲下攻击
    safeEnable("MutatedHuskCrouch", MutatedHuskCrouch.Enable)
    -- 异变画皮：捡起并穿上人类装备 / 抢 ID 卡（只在有画皮时才扫物品表）
    safeEnable("MutatedHuskLoot", MutatedHuskLoot.Enable)
    -- 异变画皮：巡逻态"房间滞留 ⇒ 主动破门"（补原版"巡逻中不砸门"的缺口）
    safeEnable("MutatedHuskDoorBreak", MutatedHuskDoorBreak.Enable)
    -- 2026-10-18：MutatedHuskGrabLock 已停用（飞扑命中后直接抱住，不再锁抱 1 秒）
    -- 异变扒手画皮：拾取并使用人类枪械（瞄准/装弹）+ 抱住期间抢武器/装备/ID 卡
    safeEnable("MutatedHuskPilferer", MutatedHuskPilferer.Enable)
    -- [性能基准工具] PerfProbe 默认不启用：它会为每个到期任务额外取两次时间并每 30s 打印。
    -- 需要做改前/改后对比时，临时取消下面一行注释（并保留 Reset 里的 PerfProbe.Reset）。
    -- safeEnable("PerfProbe", PerfProbe.Enable)

    -- 周期清理强引用缓存：每 10s 移除已 Removed 的实体 key（长局防内存单调增长）
    safeEnable("CacheSweep", function()
        ThinkBus.Register("PirateAI.CacheSweep", Util.SweepCaches, 10.0)
    end)
    -- 空闲钩子调度器必须最后启用：等各模块先 Register 回调，再统一挂载 Act 钩子
    safeEnable("IdleScheduler", IdleScheduler.Enable)
    -- think 总线最后启用：等各模块先 ThinkBus.Register，再统一挂载单 think 钩子
    safeEnable("ThinkBus", ThinkBus.Enable)
    -- 补丁总线：等各模块 HookBus.Register 登记完毕，再统一挂载各热方法的单一补丁
    safeEnable("HookBus", HookBus.Enable)

    Hook.Add("roundEnd", "PirateAI.RoundEnd", function()
        BallastCleanup.Reset()
        DivingGear.Reset()
        RepairTriage.Reset()
        LoadItems.Reset()
        EquipWeapon.Reset()
        Replenish.Reset()
        EquipItems.Reset()
        UseTalents.Reset()
        CombatBehavior.Reset()
        TidyItems.Reset()
        OxygenSwap.Reset()
        CrewInject.Reset()
        BlockadeMap.Reset()
        BossHealthBar.Reset()
        ClownBall.Reset()
        TestBoss.Reset()
        CommandFallback.Reset()
        TurretGuard.Reset()
        ShipCommandTweaks.Reset()
        AutonomousTurret.Reset()
        TurretRange.Reset()
        TurretPreSpin.Reset()
        Intercept.Reset()
        Reactor.Reset()
        ForceEnable.Reset()
        Defense.Reset()
        SelfHeal.Reset()
        MedicTriage.Reset()
        PriorityProbe.Reset()
        EnemyHullHP.Reset()
        EnemyScaling.Reset()
        SaveRyan.Reset()
        WaterHunter.Reset()
        HuskCultTransport.Reset()
        RandomAppearance.Reset()
        EliteCrew.Reset()
        IdleScheduler.Reset()
        ThinkBus.Reset()
        Situation.Reset()
        EmergencyMobilization.Reset()
        MutatedHuskDisguise.Reset()
        MutatedHuskCrouch.Reset()
        MutatedHuskLoot.Reset()
        MutatedHuskDoorBreak.Reset()
        MutatedHuskPilferer.Reset()
        PerfProbe.Reset()
        HookBus.Reset()
        Util.ClearTimers()
    end)
end

return Main
