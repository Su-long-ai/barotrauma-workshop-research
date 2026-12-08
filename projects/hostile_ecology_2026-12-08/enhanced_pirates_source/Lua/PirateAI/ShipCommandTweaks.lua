-- 海盗AI增强 - 指挥官调度调整（仅作用于敌舰上的敌对 NPC）
--
-- 设计原则（2026-10-17 重设计）：
--   订单为准、操作状态为辅、原版换炮为主、只加滞回。
--
-- 1) 调度间隔 1.5 秒（原版 6 秒）。"该不该上炮/上哪门炮"的判定交给原版引擎，
--    本模块不再覆盖炮位重要性，也不再自己实现换炮状态机。
-- 2) 掌舵优先船长：steer 订单改派给指挥官，船长稳定掌舵/指挥。
-- 3) 炮手常驻：OrderAttendedTo 以 Character.CurrentOrders 中的 operateweapons 订单为准。
--    在途 / 临时装弹 / 临时堵漏不会导致炮位被误判为空缺，避免原版反复撤单/重派。
-- 4) 战斗保底：200m 内有真实敌人时，已分配炮位的 importance 不低于 12；
--    正在操作且 4 秒内有射界内目标时 importance ×1.5，形成"防抢 + 换炮滞回"。
-- 5) 不再拦截炮位/非炮位订单：炮位换人交给原版 AllowEasySwitching；
--    炮手是否离开炮位由 RepairTriage 的优先级阶梯（炮位 900）负责。
-- 6) 假 emergency 修复（瑞恩宠物）保留：避免非战斗角色把全舰炮位 importance 清零。
local Util = require("PirateAI.Util")
local Diagnostics = require("PirateAI.Diagnostics")
local TurretGuard = require("PirateAI.TurretGuard")

local ShipCommandTweaks = {}

local SCHEDULE_INTERVAL = 1.5  -- 指挥官调度触发间隔（原版 6 秒）

-- 炮手常驻 / 防抢滞回（2026-10-17）
local TURRET_MIN_IMPORTANCE = 12          -- 战斗待命时已分配炮位的最低 importance（原版阈值 10）
local TURRET_STANDBY_RANGE = 20000        -- 战斗待命范围：200m（原版 Sonar.DefaultSonarRange = 10000）
local TURRET_STANDBY_RANGE_SQ = TURRET_STANDBY_RANGE * TURRET_STANDBY_RANGE
local TURRET_ENGAGE_RECENT = 4.0          -- “最近有射界内目标”的窗口（秒）
local TURRET_ENGAGED_MULT = 1.5           -- 已交战炮位的 importance 加成（防抢 + 换炮滞回）
local NON_SECURITY_RESERVATION = 15.0     -- 非安全官炮手离位后仍保留订单的宽限（秒）
local ASSIGN_TRAVEL_TIMEOUT = 35.0        -- 新派炮位的在途超时（秒）；防止路径失败永久占位

-- 换炮承诺 / 防横跳（2026-10-17）
local TURRET_COMMIT_WINDOW = 12.0         -- 新派炮位的“在途承诺”窗口（秒）
local TURRET_COMMIT_MULT = 1.4            -- 在途承诺期内的 importance 加成
local TURRET_SWITCH_COOLDOWN = 4.0        -- 换炮后的在途保护期（秒）；期间不再改派
local TURRET_SWITCH_BUFFER = 5.0          -- 旧炮仍可打时，新炮 importance 至少高出此值才换
local TURRET_DRY_TIME = 3.0               -- 旧炮连续打不到目标的判定窗口（秒）；超过即可换

-- 【修复 2026-10-14】CalculateImportance 的 Before 置位 / After 消费（用后即清，防泄漏）
local clearedEmergency = {}

-- 安全官职业（OrderAttendedTo 的订单保留宽限对安全官更长）
local SECURITY_JOB = Identifier("securityofficer")
local function isSecurityOfficer(character)
    return Util.GetJobId(character) == SECURITY_JOB
end

-- 注册所需内部类型与成员
do
    local sm = Util.EnsureRegistered("Barotrauma.ShipCommandManager")
    if sm then
        pcall(LuaUserData.MakeFieldAccessible, sm, "decisionTimer")
        -- 【修复 2026-10-14】"艇内是否有真入侵者"判定所需：指挥官 / 指挥艇 / 敌情清单
        -- character 是公有字段；CommandedSubmarine 是属性
        pcall(LuaUserData.MakeFieldAccessible, sm, "character")
        pcall(LuaUserData.MakeFieldAccessible, sm, "EnemyCharacters")
        pcall(LuaUserData.MakePropertyAccessible, sm, "CommandedSubmarine")
        -- 2026-10-17：OrderAttendedTo 精确复刻原版“能否接单”判定
        pcall(LuaUserData.MakeMethodAccessible, sm, "AbleToTakeOrder")
    end

    local siw = Util.EnsureRegistered("Barotrauma.ShipIssueWorker")
    if siw then
        pcall(LuaUserData.MakeMethodAccessible, siw, "SetOrder")
        pcall(LuaUserData.MakePropertyAccessible, siw, "SuggestedOrder")
        pcall(LuaUserData.MakePropertyAccessible, siw, "CurrentOrder")
        pcall(LuaUserData.MakeFieldAccessible, siw, "shipCommandManager")
        pcall(LuaUserData.MakePropertyAccessible, siw, "Importance")
        -- 【修复 2026-10-14】兜底需写"真实私有字段" importance（属性写入不可靠），并读炮位
        pcall(LuaUserData.MakeFieldAccessible, siw, "importance")
        pcall(LuaUserData.MakePropertyAccessible, siw, "TargetItem")
        pcall(LuaUserData.MakePropertyAccessible, siw, "TargetItemComponent")
        -- 2026-10-17：OrderAttendedTo / importance 规则所需
        pcall(LuaUserData.MakePropertyAccessible, siw, "OrderedCharacter")
        pcall(LuaUserData.MakePropertyAccessible, siw, "Active")
        pcall(Util.EnsureRegistered, "Barotrauma.ShipIssueWorkerOperateWeapons")
        pcall(Util.EnsureRegistered, "Barotrauma.ShipIssueWorkerItem")
    end

    -- 【修复 2026-10-14】判定"艇内非战斗角色"所需（宠物/护送对象）
    --  注：IsPet 在 C# 里是属性（get_IsPet），必须用 MakePropertyAccessible + `c.IsPet` 读取
    local charDesc = Util.EnsureRegistered("Barotrauma.Character")
    if charDesc then
        pcall(LuaUserData.MakePropertyAccessible, charDesc, "IsPet")
        pcall(LuaUserData.MakePropertyAccessible, charDesc, "IsEscorted")
        pcall(LuaUserData.MakePropertyAccessible, charDesc, "Submarine")
    end

    -- 命令上炮距离扩展所需的注册
    local siwItem = Util.EnsureRegistered("Barotrauma.ShipIssueWorkerItem")
    if siwItem then
        pcall(LuaUserData.MakePropertyAccessible, siwItem, "TargetItem")
    end
    local siwo = Util.EnsureRegistered("Barotrauma.ShipIssueWorkerOperateWeapons")
    if siwo then
        pcall(LuaUserData.MakeMethodAccessible, siwo, "GetTargetingImportance")
    end
    local sonar = Util.EnsureRegistered("Barotrauma.Items.Components.Sonar")
    if sonar then
        pcall(LuaUserData.MakePropertyAccessible, sonar, "Range")
    end
    local turret = Util.EnsureRegistered("Barotrauma.Items.Components.Turret")
    if turret then
        pcall(LuaUserData.MakeMethodAccessible, turret, "IsWithinAimingRadius")
        pcall(LuaUserData.MakeMethodAccessible, turret, "HasPowerToShoot")
        pcall(LuaUserData.MakePropertyAccessible, turret, "Item")   -- 【修复 2026-10-14】兜底读炮位 Item 用
    end
    local v2 = Descriptors["Microsoft.Xna.Framework.Vector2"]
    if v2 then
        pcall(LuaUserData.MakeMethodAccessible, v2, "LengthSquared")
    end

    local order = Util.EnsureRegistered("Barotrauma.Order")
    if order then
        pcall(LuaUserData.MakeFieldAccessible, order, "Prefab")
    end

    -- 武器技能读取所需
    Util.EnsureRegistered("Barotrauma.SkillIdentifier")
    Util.EnsureRegistered("Barotrauma.Skill")

    -- 【临时探针 v2】敌情识别诊断：IsActive / IsFriendly 静态方法
    local humanAI = Util.EnsureRegistered("Barotrauma.HumanAIController")
    if humanAI then
        pcall(LuaUserData.MakeMethodAccessible, humanAI, "IsActive")
        pcall(LuaUserData.MakeMethodAccessible, humanAI, "IsFriendly")
    end
end

local replaying = false      -- 重放 SetOrder 时的防重入标志

-- 立即派发（用于 steer 改派）：直接调用 SetOrder，跳过本模块的 Before 钩子。
local function applyDispatch(worker, character)
    if worker == nil or character == nil then return end
    replaying = true
    pcall(function() worker:SetOrder(character) end)
    replaying = false
end

-- 该炮 200m 内是否有真实敌人（用于战斗待命保底）
local function enemyWithinRange(sm, turretItem, rangeSq)
    if sm == nil or turretItem == nil then return false end
    local enemies = nil
    pcall(function() enemies = sm.EnemyCharacters end)
    if enemies == nil then return false end
    local found = false
    pcall(function()
        for e in enemies do
            if e ~= nil and not e.IsDead and not e.IsIncapacitated then
                local dx = e.WorldPosition.X - turretItem.WorldPosition.X
                local dy = e.WorldPosition.Y - turretItem.WorldPosition.Y
                if dx * dx + dy * dy <= rangeSq then
                    found = true
                    break
                end
            end
        end
    end)
    return found
end

-- 【修复 2026-10-14】判定"指挥艇内是否存在【真正的】入侵者"。
-- 背景（源码级根因）：
--   ShipCommandManager.UpdateCommandDecision 的敌我分类是
--     if (IsFriendly(cmd, c, true, false) && c.AIController is HumanAIController) { 友军 }
--     else { EnemyCharacters.Add(c); if (c.Submarine == CommandedSubmarine) enemyOnboard = true; }
--   即：只要是"非友军 或 非 HumanAIController"的角色在指挥艇内，就会把全舰置为 emergency。
--   "拯救大兵瑞恩"任务里的瑞恩是 psilotoad（宠物，AIController 非 HumanAIController），
--   又被刻意生成在敌艇内部 ⇒ 无论 TeamID / IsFriendly 钩子 / InDetectable / IsEscorted 都落 else 分支
--   ⇒ enemyOnboard = true ⇒ ShipIssueWorker.CalculateImportance(bool isEmergency) 在
--     `isEmergency && StopDuringEmergency`（operateweapons 基类恒 true）处【早退返回 0】
--   ⇒ 每门炮的 worker Importance ≡ 0 ⇒ UpdateCommandDecision 对每个
--     `Importance <= 0 && OrderAttendedTo(0)` 的炮位 worker 下发 OrderPrefab.Dismissal 撤单
--   ⇒ CurrentOrder = null ⇒ GetCurrentObjective() 回落 AIObjectiveIdle(1) ⇒ 炮手下炮；
--     且 enemyOnboard 恒真 ⇒ 永不再派 ⇒ "打几炮就下炮、并且不再上炮"。
-- 判据：把"友军 / 宠物 / 护送对象"排除在 emergency 之外；真实登舰敌人（非友军且非上述）仍走原版弃炮语义。
local function hasRealIntruderOnboard(sm)
    if sm == nil then return false end
    local cmd, commandedSub, chars = nil, nil, nil
    pcall(function()
        cmd = sm.character
        commandedSub = sm.CommandedSubmarine
        chars = sm.EnemyCharacters
    end)
    if cmd == nil or commandedSub == nil or chars == nil then return false end
    local found = false
    pcall(function()
        for c in chars do
            if c ~= nil then
                local sameSub = false
                pcall(function() sameSub = (c.Submarine == commandedSub) end)
                if sameSub then
                    local friendly, pet, escorted = false, false, false
                    pcall(function() friendly = HumanAIController.IsFriendly(cmd, c, true, false) == true end)
                    pcall(function() pet = c.IsPet == true end)
                    pcall(function() escorted = c.IsEscorted == true end)
                    if not friendly and not pet and not escorted then
                        found = true
                        break
                    end
                end
            end
        end
    end)
    return found
end

function ShipCommandTweaks.Enable()
    -- 调度间隔 1.5 秒：每帧把 decisionTimer 上限钳制到 1.5 秒（原版重置为 6 秒左右）
    -- ⚠️ 用 Before：确保"修复订单 mo"发生在 UpdateCommandDecision（算优先级/派单）之前，消除时序抖动。
    Hook.Patch("PirateAI.ShipCommandTweaks.1", "Barotrauma.ShipCommandManager", "Update", nil,
    function(instance, ptable)
        if not Util.FastEnemyCheck(instance.character) then return end
        if instance.decisionTimer > SCHEDULE_INTERVAL then
            instance.decisionTimer = SCHEDULE_INTERVAL
        end
        -- 【修复 2026-10-13】实测：敌舰 AI 的 operateweapons 订单 ManualPriority 恒为 0
        --   → 原版 AIObjectiveManager.GetOrderPriority(该订单)=0 → 炮位目标优先级=Clamp(devotion+0,0,0)=0
        --   → 被"堵漏(8.78)/空闲(1)"顶掉 → 炮手离炮（"打几炮就下炮"）。
        --   这里在数据层强制把炮位订单设为最高手动优先级，确保订单目标优先级 > 0（不依赖钩子返回值）。
        pcall(function()
            local ch = instance.character
            if ch == nil then return end
            local o = ch:GetCurrentOrderWithTopPriority()
            if o ~= nil and o.Prefab ~= nil
                and tostring(o.Prefab.Identifier) == "operateweapons"
            then
                local mp = tonumber(o.ManualPriority)
                if mp == nil or mp <= 0 then
                    o.ManualPriority = 3   -- = CharacterInfo.HighestManualOrderPriority（反射实测常量 3）
                end
            end
        end)
        -- 【修复 2026-10-13】遍历该指挥官管理的"每一门炮的订单"，把 mo<=0 的规范为 3。
        --   起因：曾观察到"最高订单 mo>0，但某门炮的订单 mo<=0"（订单入口与 GetCurrentOrderWithTopPriority 都碰不到它）；
        --   这里按"worker → 订单"一一对应关系直接定位并修正。
        pcall(function()
            local sm = instance
            if sm.ShipIssueWorkers == nil then return end
            for w in sm.ShipIssueWorkers do
                local isWeapons = false
                pcall(function() isWeapons = LuaUserData.IsTargetType(w, "Barotrauma.ShipIssueWorkerOperateWeapons") end)
                if isWeapons then
                    local wo = nil
                    pcall(function() wo = w.CurrentOrder end)
                    if wo ~= nil and wo.Prefab ~= nil
                        and tostring(wo.Prefab.Identifier) == "operateweapons" then
                        local mp = tonumber(wo.ManualPriority)
                        if mp == nil or mp <= 0 then wo.ManualPriority = 3 end
                    end
                end
            end
        end)
    end, Hook.HookMethodType.Before)

    -- ① 炮手常驻：以“角色当前订单列表里是否仍持有这门炮的 operateweapons 订单”为准。
    --    原版语义要求“最高优先订单 == worker.CurrentOrder”，但炮手临时去堵漏/装弹时
    --    炮位订单会被降级到 MP=2/1，原版会把炮位误判为空缺并反复撤单/重派。
    --    这里改为“订单仍在 = 岗位仍被持有”，在途/临时离位不会丢炮位。
    Hook.Patch("PirateAI.ShipCommandTweaks.3", "Barotrauma.ShipIssueWorker", "OrderAttendedTo", nil,
    function(instance, ptable)
        if not LuaUserData.IsTargetType(instance, "Barotrauma.ShipIssueWorkerOperateWeapons") then return end
        local character = instance.OrderedCharacter
        if character == nil then return end
        if character.IsDead then
            TurretGuard.ClearAssigned(character)
            ptable.PreventExecution = true
            return false
        end

        -- 与原版一致的“能否接单”判定；方法不可用时退回手动判断
        local sm = nil
        pcall(function() sm = instance.shipCommandManager end)
        local able = false
        pcall(function() able = sm:AbleToTakeOrder(character) == true end)
        if not able and sm ~= nil then
            pcall(function()
                able = (not character.IsIncapacitated) and (not character.LockHands)
                    and character.Submarine == sm.CommandedSubmarine
            end)
        end
        local active = false
        pcall(function() active = HumanAIController.IsActive(character) == true end)
        if not active then
            -- 静态方法读取失败时退回同义字段判断
            pcall(function()
                active = character.Enabled == true and character.IsUnconscious ~= true
            end)
        end
        if not active or not able then
            TurretGuard.ClearAssigned(character)
            ptable.PreventExecution = true
            return false
        end

        local turretItem = instance.TargetItem
        if turretItem == nil then
            TurretGuard.ClearAssigned(character)
            ptable.PreventExecution = true
            return false
        end
        -- 炮损坏：释放，让炮手去修船/换炮
        local condition = 0
        pcall(function() condition = tonumber(turretItem.Condition) or 0 end)
        if condition <= 0 then
            TurretGuard.ClearAssigned(character)
            ptable.PreventExecution = true
            return false
        end

        local order = TurretGuard.GetTurretOrder(character, turretItem)
        if order == nil then
            -- 兜底：若 Order.TargetEntity 反射读取失败，退回原版“最高优先订单 == worker.CurrentOrder”判定。
            -- 只在订单仍是最高优先时生效；已降级/已撤销的订单不会被误保留。
            pcall(function()
                local current = instance.CurrentOrder
                local top = character:GetCurrentOrderWithTopPriority()
                if current ~= nil and top == current then order = current end
            end)
        end
        if order == nil then
            TurretGuard.ClearAssigned(character)
            ptable.PreventExecution = true
            return false
        end

        local turret = nil
        pcall(function() turret = instance.TargetItemComponent end)
        if turret == nil then
            pcall(function() turret = turretItem.GetComponent(Components.Turret) end)
        end

        local near = TurretGuard.IsOperating(character, turret)
        if not near then
            pcall(function()
                local dx = turretItem.WorldPosition.X - character.WorldPosition.X
                local dy = turretItem.WorldPosition.Y - character.WorldPosition.Y
                near = (dx * dx + dy * dy) <= (500 * 500)
            end)
        end

        -- 在途超时：新派到一门炮后给 35 秒走到位；路径失败/卡住时释放，避免永久占位。
        -- 同一门炮只在首次/换目标时记录时间，不会因为反复调用而续期。
        local travelOk = true
        if turret ~= nil then
            if TurretGuard.GetAssignedTurret(character) ~= turret
                or TurretGuard.GetAssignedOrder(character) ~= order
            then
                TurretGuard.MarkAssigned(character, turret, order)
            end
            travelOk = TurretGuard.TimeSinceAssigned(character) <= ASSIGN_TRAVEL_TIMEOUT
        end

        local mp = 0
        pcall(function() mp = tonumber(order.ManualPriority) or 0 end)
        local sinceOp = TurretGuard.TimeSinceOperated(character)
        local keep = false
        if isSecurityOfficer(character) then
            -- 安全官：在炮位附近 / 30 秒内操作过 / 新近派单且在途超时内 -> 保留
            keep = near or (sinceOp <= 30.0) or ((mp >= 2) and travelOk)
        else
            -- 非安全官：在炮位附近 / 15 秒内操作过 / 刚派单(MP=3)且在途超时内 -> 保留；
            -- 其余释放，避免维修工被炮位长期占住
            keep = near or (sinceOp <= NON_SECURITY_RESERVATION) or ((mp >= 3) and travelOk)
        end
        ptable.PreventExecution = true
        return keep
    end, Hook.HookMethodType.Before)

    -- 岗位派发：保留“掌舵优先船长”，并为炮位加换炮硬闸门。
    -- 2026-10-17 重设计：
    --   - 炮位换人交给原版 ShipIssueWorkerOperateWeapons.AllowEasySwitching；
    --   - 防横跳由本钩子的“在途保护 + importance 缓冲”负责；
    --   - 炮手是否离炮由 RepairTriage 的炮位优先级(900)负责。
    Hook.Patch("PirateAI.ShipCommandTweaks.2", "Barotrauma.ShipIssueWorker", "SetOrder", nil,
    function(instance, ptable)
        if replaying then return end
        local character = ptable["orderedCharacter"]
        if not Util.FastEnemyCheck(character) then return end

        -- ===== 换炮硬闸门（2026-10-17）=====
        -- 原版 AllowEasySwitching + CurrentRedundancy(0.8) 会让两门 importance 接近、
        -- 或都封顶 100 的炮每个决策周期（1.5 秒）互抢同一名炮手。这里在订单层加两道闸：
        --   ① 刚换过炮的 4 秒在途保护期内不再改派；
        --   ② 旧炮仍能打到目标时，新炮 importance 必须至少高 5 分才允许换。
        local isWeapons = false
        pcall(function() isWeapons = LuaUserData.IsTargetType(instance, "Barotrauma.ShipIssueWorkerOperateWeapons") end)
        if isWeapons then
            local newItem = nil
            pcall(function() newItem = instance.TargetItem end)
            if newItem ~= nil then
                local oldItem = TurretGuard.GetOtherTurretItem(character, newItem)
                if oldItem ~= nil then
                    local oldTurret = nil
                    local oldUsable = false
                    pcall(function()
                        oldTurret = oldItem.GetComponent(Components.Turret)
                        oldUsable = oldItem.Condition > 0
                    end)
                    if oldUsable and oldTurret ~= nil then
                        local block = false
                        if TurretGuard.GetCommittedTurret(character) == oldItem
                            and TurretGuard.TimeSinceCommit(character) <= TURRET_SWITCH_COOLDOWN
                        then
                            block = true   -- 刚换过炮：给在途窗口，不再改派
                        elseif not TurretGuard.IsTurretDry(oldTurret, TURRET_DRY_TIME) then
                            local newImp = tonumber(instance.Importance) or 0
                            local oldImp = 0
                            local sm = nil
                            pcall(function() sm = instance.shipCommandManager end)
                            if sm ~= nil and sm.ShipIssueWorkers ~= nil then
                                pcall(function()
                                    for w in sm.ShipIssueWorkers do
                                        if w.TargetItem == oldItem then
                                            oldImp = tonumber(w.Importance) or 0
                                            break
                                        end
                                    end
                                end)
                            end
                            if newImp < oldImp + TURRET_SWITCH_BUFFER then
                                block = true
                            end
                        end
                        if block then
                            ptable.PreventExecution = true
                            return false
                        end
                    end
                end
                -- 真正的新派发/换炮：立即记录承诺（同一门炮重复 SetOrder 不续期）
                if TurretGuard.GetTurretOrder(character, newItem) == nil then
                    TurretGuard.MarkCommit(character, newItem)
                end
            end
        end

        local orderId = ""
        pcall(function()
            orderId = tostring(instance.SuggestedOrder and instance.SuggestedOrder.Prefab and instance.SuggestedOrder.Prefab.Identifier or "")
        end)

        -- 掌舵优先指挥官（船长）：船长应掌舵/指挥，掌舵订单只派给船长（船长阵亡才由其他人顶上）
        if orderId == "steer" then
            local commander = nil
            pcall(function()
                local sm = instance.shipCommandManager
                if sm ~= nil then commander = sm.character end
            end)
            if commander ~= nil and commander ~= character
                and not commander.IsDead and not commander.IsIncapacitated
            then
                ptable.PreventExecution = true
                applyDispatch(instance, commander)
            end
        end
    end, Hook.HookMethodType.Before)

    -- 【修复 2026-10-13】炮位订单 ManualPriority 必须 > 0，否则 AIObjectiveManager.GetOrderPriority=0
    --   → 炮位目标优先级=0 → 被"堵漏/空闲"顶掉 → 炮手离炮。此处在"订单刚被设置"时立即修正，
    --   覆盖每一张炮位订单（不依赖它是不是"最高订单"，也不受时序影响）。
    Hook.Patch("PirateAI.ShipCommandTweaks.4", "Barotrauma.ShipIssueWorker", "SetOrder", nil,
    function(instance, ptable)
        pcall(function()
            local o = instance.CurrentOrder
            if o ~= nil and o.Prefab ~= nil
                and tostring(o.Prefab.Identifier) == "operateweapons"
            then
                local mp = tonumber(o.ManualPriority)
                if mp == nil or mp <= 0 then o.ManualPriority = 3 end   -- = HighestManualOrderPriority
            end
        end)
    end, Hook.HookMethodType.After)

    -- 【修复·源头兜底 2026-10-13】原版 Character.AddCurrentOrder 内部有"升降级"逻辑：
    --   新订单的 ManualPriority 会参与重排其它订单的 mo。任何 mo<=0 的订单（如 CommandFallback 里
    --   直接 Order(...) 构造、未设 mo 的 steer 单）都会打乱/拖低炮位订单的 mo → 炮位优先级 0 → 下炮。
    --   故在"加入之前"把 mo 规范为 HighestManualOrderPriority(=3)。参数名已反射确认：AddCurrentOrder(Order newOrder)。
    pcall(function()
        Hook.Patch("PirateAI.ShipCommandTweaks.5", "Barotrauma.Character", "AddCurrentOrder", nil,
        function(instance, ptable)
            local o = ptable ~= nil and ptable["newOrder"] or nil
            if o == nil then return end
            pcall(function()
                local mp = tonumber(o.ManualPriority)
                if mp == nil or mp <= 0 then
                    o.ManualPriority = 3
                end
            end)
        end, Hook.HookMethodType.Before)
    end)

    -- 【修复·唯一入口兜底 2026-10-13】订单进入角色的唯一入口 = Character.SetOrder(Order, bool, bool, bool)。
    --   此处在"设置之前"把 mo<=0 的订单规范为 3，避免其打乱其它订单 mo（参数名未知，故遍历 ptable 取 Order）。
    pcall(function()
        Hook.Patch("PirateAI.ShipCommandTweaks.6", "Barotrauma.Character", "SetOrder", nil,
        function(instance, ptable)
            if instance == nil then return end
            local o = nil
            pcall(function()
                for _, v in pairs(ptable) do
                    if v ~= nil and LuaUserData.IsTargetType(v, "Barotrauma.Order") then o = v; break end
                end
            end)
            if o == nil then return end
            pcall(function()
                local mp = tonumber(o.ManualPriority)
                if mp == nil or mp <= 0 then o.ManualPriority = 3 end
            end)
        end, Hook.HookMethodType.Before)
    end)

    -- ===== 【修复 2026-10-14】炮手"打几炮就下炮、并且不再上炮"的真正根因 =====
    -- 见 hasRealIntruderOnboard 上方的根因说明（"拯救大兵瑞恩"的瑞恩在敌艇内触发全舰 emergency）。
    -- ① 主修：把"非战斗角色（宠物/护送对象）造成的 emergency"清掉，参数名已反射确认 = isEmergency。
    Hook.Patch("PirateAI.ShipCommandTweaks.7", "Barotrauma.ShipIssueWorker", "CalculateImportance", nil,
    function(instance, ptable)
        if instance == nil or ptable == nil then return end
        if ptable["isEmergency"] ~= true then return end
        local sm = nil
        pcall(function() sm = instance.shipCommandManager end)
        if sm == nil then return end
        if not Util.FastEnemyCheck(sm.character) then return end
        if hasRealIntruderOnboard(sm) then return end
        ptable["isEmergency"] = false
        clearedEmergency[instance] = true
    end, Hook.HookMethodType.Before)

    -- ② 兜底：万一 LuaCs 未把改后的入参写回原方法（Importance 仍为 0），直接写【真实私有字段】importance。
    --    写真实字段是本模组已验证可行的手段（炮位订单 mo=3 就是这么修好的）。
    Hook.Patch("PirateAI.ShipCommandTweaks.8", "Barotrauma.ShipIssueWorker", "CalculateImportance", nil,
    function(instance, ptable)
        if instance == nil or clearedEmergency[instance] ~= true then return end
        clearedEmergency[instance] = nil
        local isWeapons = false
        pcall(function() isWeapons = LuaUserData.IsTargetType(instance, "Barotrauma.ShipIssueWorkerOperateWeapons") end)
        if not isWeapons then return end
        local imp = 0
        pcall(function() imp = tonumber(instance.importance) or 0 end)
        if imp > 0 then return end
        local usable = false
        pcall(function()
            local t = instance.TargetItemComponent
            if t ~= nil and LuaUserData.IsTargetType(t, "Barotrauma.Items.Components.Turret") then
                usable = (t.Item ~= nil and t.Item.Condition > 0)
            end
        end)
        if usable then pcall(function() instance.importance = 10 end) end
    end, Hook.HookMethodType.After)

    -- ③ 【2026-10-17】炮手常驻 / 防抢滞回（只作用于炮位 worker）
    --    A. 已分配炮位 + 200m 内有真实敌人 -> importance 下限 12（原版阈值 10）
    --       => 敌人在 100~200m 接近时炮手也不被撤单，提前站在炮位上。
    --    B. 正在操作 + 4 秒内有射界内目标 -> importance ×1.5
    --       => 原版 AllowEasySwitching 的候选人比较里，已交战炮位不会被同等重要的炮抢走；
    --          当前炮 4 秒打不到目标时加成消失，原版可正常换炮（单炮手仍会换炮）。
    Hook.Patch("PirateAI.ShipCommandTweaks.9", "Barotrauma.ShipIssueWorker", "CalculateImportance", nil,
    function(instance, ptable)
        if instance == nil then return end
        local isWeapons = false
        pcall(function() isWeapons = LuaUserData.IsTargetType(instance, "Barotrauma.ShipIssueWorkerOperateWeapons") end)
        if not isWeapons then return end
        local active = true
        pcall(function() active = instance.Active ~= false end)
        if not active then return end

        local sm = nil
        pcall(function() sm = instance.shipCommandManager end)
        if sm == nil then return end
        -- 真有入侵者登舰时不保炮：此时原版会把炮位 importance 清零，让船员迎战
        if hasRealIntruderOnboard(sm) then return end

        local turret = nil
        pcall(function() turret = instance.TargetItemComponent end)
        if turret == nil or not LuaUserData.IsTargetType(turret, "Barotrauma.Items.Components.Turret") then return end
        local turretItem = nil
        local condition = 0
        pcall(function()
            turretItem = turret.Item
            if turretItem ~= nil then condition = tonumber(turretItem.Condition) or 0 end
        end)
        if turretItem == nil or condition <= 0 then return end

        local oc = nil
        pcall(function() oc = instance.OrderedCharacter end)
        if oc == nil then return end
        local dead = false
        pcall(function() dead = oc.IsDead == true end)
        if dead then return end
        -- HumanAIController.IsActive 在某些 LuaCs 版本/已被移除的角色上会抛错；
        -- 这里与 OrderAttendedTo 钩子同口径：失败时退回字段判断，避免整个 CalculateImportance 报错。
        local active = false
        pcall(function() active = HumanAIController.IsActive(oc) == true end)
        if not active then
            pcall(function()
                active = oc.Enabled == true and oc.IsUnconscious ~= true
            end)
        end
        if not active then return end
        -- 只有“订单仍在这门炮上”的炮手才享受保底/加成
        if TurretGuard.GetTurretOrder(oc, turretItem) == nil then return end

        local imp = 0
        pcall(function() imp = tonumber(instance.importance) or 0 end)

        -- A. 战斗待命保底
        if imp < TURRET_MIN_IMPORTANCE
            and enemyWithinRange(sm, turretItem, TURRET_STANDBY_RANGE_SQ)
        then
            imp = TURRET_MIN_IMPORTANCE
            pcall(function() instance.importance = imp end)
        end

        -- B. 防抢 / 换炮滞回
        --    ① 正在操作且 4 秒内有射界内目标 → ×1.5（交战承诺）
        --    ② 已派发但在途/未到位，12 秒内且 200m 内有敌人 → ×1.4（在途承诺）
        --       没有这一条时，换炮途中旧炮会立刻变成最高空缺，下一周期被抢回 → 1.5 秒横跳。
        local operating = TurretGuard.IsOperating(oc, turret)
        local engagedRecently = TurretGuard.TimeSinceEngageable(turret) <= TURRET_ENGAGE_RECENT
        if operating and engagedRecently then
            imp = math.min(100, imp * TURRET_ENGAGED_MULT)
            pcall(function() instance.importance = imp end)
        elseif TurretGuard.GetCommittedTurret(oc) == turretItem
            and TurretGuard.TimeSinceCommit(oc) <= TURRET_COMMIT_WINDOW
            and enemyWithinRange(sm, turretItem, TURRET_STANDBY_RANGE_SQ)
        then
            imp = math.min(100, imp * TURRET_COMMIT_MULT)
            pcall(function() instance.importance = imp end)
        end
    end, Hook.HookMethodType.After)

    -- 启动日志：确认内部类注册与 Hook 是否挂载成功
    local sm = Descriptors["Barotrauma.ShipCommandManager"]
    local siw = Descriptors["Barotrauma.ShipIssueWorker"]
    Diagnostics.Info("[PirateAI] ShipCommandTweaks enabled (schedule=" .. SCHEDULE_INTERVAL
        .. "s, turretStandby=" .. TURRET_STANDBY_RANGE
        .. ", engageRecent=" .. TURRET_ENGAGE_RECENT
        .. "s, switchBuffer=" .. TURRET_SWITCH_BUFFER
        .. ", switchCooldown=" .. TURRET_SWITCH_COOLDOWN
        .. "s, commitWindow=" .. TURRET_COMMIT_WINDOW
        .. "s) ShipCommandManager=" .. tostring(sm ~= nil)
        .. " ShipIssueWorker=" .. tostring(siw ~= nil))
end

-- 供 AutonomousTurret 自主上炮调用：以"重放"方式直接派发（跳过本模块拦截逻辑）
function ShipCommandTweaks.DispatchDirect(worker, character)
    if worker == nil or character == nil then return false end
    local ok = false
    replaying = true
    ok = pcall(function() worker:SetOrder(character) end)
    replaying = false
    -- 自主派炮绕过了 SetOrder 钩子，这里补记“在途承诺”，
    -- 让 CalculateImportance 的 ×1.4 在走到炮位前也生效。
    if ok then
        local item = nil
        pcall(function() item = worker.TargetItem end)
        if item ~= nil then TurretGuard.MarkCommit(character, item) end
    end
    return ok
end

function ShipCommandTweaks.Reset()
    clearedEmergency = {}
    replaying = false
end

return ShipCommandTweaks
