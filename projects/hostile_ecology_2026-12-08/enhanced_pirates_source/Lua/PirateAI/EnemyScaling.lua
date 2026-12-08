-- 海盗AI增强 - 敌艇分档加强（舰种 × Tier）
-- ============================================================================
-- 设计（2026-10-14 定稿 v4）：
--   轴1 舰种（scout 侦察 / attack 攻击 / transport 运输）→ 决定"加哪些机制"
--   轴2 Tier（1/2/3）→ 决定"加多少"
--   现有基线（EnemyHullHP 船壳 ×2、TurretRange 炮塔 AIRange ×2）【完全不动】，
--   本模块只做【额外】加成 ⇒ 零回归风险，不削弱任何现有敌艇。
--   彩蛋（CL-*）/ 玩家潜艇不参与。
--
-- 舰种来源：文件名前缀。SP-S-* / SP_S_* / C_S_* / H_S_* = 侦察；SP-A-* / C-A-* = 攻击；
--   SP-T-* = 运输；另 Typhon / Camel 归运输。
--   佐证：NOTES 记录 SP_S_Bigong_T2 为"侦察舰"、orca 为"侦察艇"；
--        .sub 描述 Wallaby="攻击潜艇…密集火力"、Berilia="木卫二最大的货船之一"。
--   （引擎侧 SubmarineTag 现仅剩 Shuttle/HideInMenus，"运输/侦察/攻击"已非引擎标签。）
--
-- 已核实的关键 API（Mono.Cecil 反射）：
--   Turret.AIRange（属性；炮塔 AI 开火半径，默认 3500）= 复用 TurretRange 的成员名
--   supercapacitor 用 PowerContainer（tag=supercapacitor；capacity=20 / maxrechargespeed=1000）
--   Item.{MaxCondition, Condition}（属性）；Structure.{MaxHealth, Health}（船壳）
--   Skill.Level（属性，无 clamp，本模块自封顶 100）
--   HumanAIController.{enemySpotDistanceInside(默认1000), enemySpotDistanceOutside(默认800)}（私有字段）
--   ShipCommandManager.{NavigationState(属性), steering(字段), EnemySubmarine(属性)}
--   Steering.{AITacticalTarget, AIRamTimer}
--   原版 UpdateNavigation 硬编码：<7000→Aggressive、<40000→Patrol；
--     Aggressive 且 1500~8500 时每 ~17.5s 触发一次 50s 撞击。
-- ============================================================================
local Util = require("PirateAI.Util")
local Diagnostics = require("PirateAI.Diagnostics")
local ThinkBus = require("PirateAI.ThinkBus")

local EnemyScaling = {}
local ENABLED = true
local ENABLE_TACTICS = true     -- 行为段（追击/撞击/脱离）独立开关；关掉即退回"纯数值"

local ROUNDSTART_DELAY_MS = 2000
local SUBLOADED_DELAY_MS = 1500
local CREW_INTERVAL = 1.0       -- 逐角色（技能/感知）幂等应用间隔（秒）
local TACTICS_INTERVAL = 0.5    -- 行为段冷却递减间隔（秒）

-- 低血脱离（仅 scout / boss）
local RETREAT_ENTER = 0.35      -- 船壳耐久比低于此值 → 脱离
local RETREAT_EXIT = 0.50       -- 高于此值 → 回战
local RETREAT_DISTANCE = 8000   -- 脱离时背向玩家拉开的目标距离

-- 主动撞击（仅 attack 的 T3 / boss 的 T2+T3）
local RAM_MIN_DIST, RAM_MAX_DIST = 1200, 10000
local RAM_COOLDOWN = 14         -- 两次撞击的最小间隔（秒；原版约 17.5）
local RAM_DURATION = 50         -- 单次撞击持续时间（原版 50）

-- 远处目标选择（方向 A 变体）：超出 pursueRange 时朝最近的敌对角色移动；
-- 没有任何可用敌对目标且离玩家很远时保持静止。
--   原版 >40000 距离时 NavigationState 保持 Inactive，舵手 worker 直接 return。
local FAR_STATIC_RANGE = 40000
local FAR_STATIC_SQ = FAR_STATIC_RANGE * FAR_STATIC_RANGE

-- ===== 数值档（数组下标 = Tier 1/2/3）=====
-- 所有倍率均为【额外】加成，叠加在现有基线（船壳 ×2 / AIRange ×2）之上。
local PROFILES = {
    transport = {
        hullHP        = { 1.15, 1.25, 1.35 },  -- 船壳 MaxHealth/Health
        partCondition = { 1.20, 1.35, 1.50 },  -- 关键部件 MaxCondition/Condition
        skills        = { 5, 10, 15 },
        skillIds      = { "mechanical", "electrical" },
    },
    scout = {
        turretRange   = { 1.10, 1.15, 1.15 },  -- AIRange 额外倍率（小幅；T3 总倍率 = 基线2.0×1.15 = 2.3）
        spotDistance  = { 1.30, 1.50, 1.80 },  -- 反登舰感知距离
        skills        = { 5, 10, 15 },
        skillIds      = { "helm", "weapons" },
        pursueRange   = { 7000, 10000, 12000 },-- 进战（Aggressive）距离
        retreat       = { false, true, true }, -- 低血脱离
    },
    attack = {
        turretRange   = { 1.15, 1.30, 1.15 },  -- AIRange 额外倍率（T3 总倍率 = 基线2.0×1.15 = 2.3）
        capacitor     = { 1.30, 1.60, 2.00 },  -- 炮塔电容 Capacity/Charge/MaxRechargeSpeed
        skills        = { 5, 10, 15 },
        skillIds      = { "weapons" },
        pursueRange   = { 7000, 10000, 12000 },
        ram           = { false, false, true },-- 仅 T3 主动撞击
    },
    boss = {                                   -- Boss：全都要
        hullHP        = { 1.20, 1.30, 1.40 },
        partCondition = { 1.20, 1.35, 1.50 },
        turretRange   = { 1.15, 1.30, 1.15 },
        capacitor     = { 1.30, 1.60, 2.00 },
        spotDistance  = { 1.30, 1.50, 1.80 },
        skills        = { 10, 15, 20 },
        skillIds      = { "weapons", "mechanical", "electrical", "helm", "medical" },
        pursueRange   = { 8000, 11000, 13000 },
        retreat       = { false, true, true },
        ram           = { false, true, true },
    },
}

-- 关键部件 tag 白名单（与 RepairTriage 的 criticalTags 对齐）
local CRITICAL_TAGS = {
    reactor = true, pump = true, junctionbox = true, engine = true,
    steering = true, navterminal = true, oxygengenerator = true, supercapacitor = true,
}

-- ===== 注册成员访问 =====
do
    local function reg(t, kind, name)
        local d = Util.EnsureRegistered(t)
        if d == nil then return end
        if kind == "f" then pcall(LuaUserData.MakeFieldAccessible, d, name)
        elseif kind == "p" then pcall(LuaUserData.MakePropertyAccessible, d, name)
        else pcall(LuaUserData.MakeMethodAccessible, d, name) end
    end
    reg("Barotrauma.Submarine", "m", "GetItems")
    reg("Barotrauma.Submarine", "m", "GetHulls")
    reg("Barotrauma.Hull", "p", "Structure")
    reg("Barotrauma.Structure", "p", "MaxHealth")
    reg("Barotrauma.Structure", "p", "Health")
    reg("Barotrauma.Item", "p", "MaxCondition")
    reg("Barotrauma.Item", "p", "Condition")
    reg("Barotrauma.Item", "m", "GetComponent")
    reg("Barotrauma.Items.Components.Turret", "p", "AIRange")
    reg("Barotrauma.Items.Components.PowerContainer", "p", "Capacity")
    reg("Barotrauma.Items.Components.PowerContainer", "p", "Charge")
    reg("Barotrauma.Items.Components.PowerContainer", "p", "MaxRechargeSpeed")
    reg("Barotrauma.ShipCommandManager", "p", "NavigationState")
    reg("Barotrauma.ShipCommandManager", "p", "EnemySubmarine")
    reg("Barotrauma.ShipCommandManager", "p", "CommandedSubmarine")
    reg("Barotrauma.ShipCommandManager", "f", "steering")
    reg("Barotrauma.Items.Components.Steering", "p", "AITacticalTarget")
    reg("Barotrauma.Items.Components.Steering", "p", "AIRamTimer")
    reg("Barotrauma.HumanAIController", "f", "enemySpotDistanceInside")
    reg("Barotrauma.HumanAIController", "f", "enemySpotDistanceOutside")
    -- 1.13.4：CharacterInfo 没有 Skills 属性；技能在 CharacterInfo.Job.GetSkills() 上
    reg("Barotrauma.CharacterInfo", "f", "Job")
    reg("Barotrauma.Job", "m", "GetSkills")
    reg("Barotrauma.Skill", "f", "Identifier")
    reg("Barotrauma.Skill", "p", "Level")
end

-- ===== 状态 =====
local doneSub = {}        -- sub -> true（艇级数值只做一次）
local doneCrew = {}       -- character -> true（逐角色只做一次）
local retreating = {}     -- sub -> true（当前处于脱离）
local ramCd = {}          -- sub -> 撞击冷却剩余（秒）
-- 性能缓存（navBefore/navAfter 是每帧钩子，必须避免每帧做字符串拆分/遍历 hull）
local classCache = {}     -- sub -> { role, tier, ti }（舰种与档位恒定）
local ratioCache = {}     -- sub -> { v, t }（船壳耐久比，秒级缓存）
local RATIO_CACHE_AGE = 1.0

-- ===== 工具 =====
-- 2026-10-18：实现已收敛到 Util.IsEnemySub（Defense/TurretRange/Intercept 共用同一口径）
local function isEnemySub(sub)
    return Util.IsEnemySub(sub)
end

-- 舰种判定 → (role, tier)；返回 nil 表示"不参与加强"
local function classifySub(sub)
    if sub == nil then return nil, 1 end
    local name, tier = "?", 1
    pcall(function()
        if sub.Info ~= nil then
            name = tostring(sub.Info.Name or "?")
            tier = tonumber(sub.Info.Tier) or 1
        end
    end)
    local low = name:lower()
    if low:sub(1, 3) == "cl-" or low:find("clown", 1, true) then return nil, tier end  -- 彩蛋跳过
    if tier >= 4 then return "boss", tier end                                        -- 军刀主教M1 = tier 4
    local segs = {}
    for seg in string.gmatch(name, "[^%-_]+") do segs[#segs + 1] = seg end
    local second = (segs[2] or ""):lower()
    if second == "s" then return "scout", tier end
    if second == "a" then return "attack", tier end
    if second == "t" then return "transport", tier end
    -- 兜底：Typhon2 / Camel（cargo 8 / 60）归运输
    if low:find("typhon", 1, true) or low:find("camel", 1, true) then return "transport", tier end
    return nil, tier
end

local function tierIndex(tier)
    local t = tonumber(tier) or 1
    if t < 1 then t = 1 end
    if t > 3 then t = 3 end
    return t
end

-- 舰种 + 档位（缓存：对同一艘艇结果恒定）
local function classified(sub)
    local e = classCache[sub]
    if e ~= nil then return e.role, e.tier, e.ti end
    local role, tier = classifySub(sub)
    e = { role = role, tier = tier, ti = tierIndex(tier) }
    classCache[sub] = e
    return e.role, e.tier, e.ti
end

-- 敌艇船壳总耐久比（ΣHealth / ΣMaxHealth）
local function hullConditionRatio(sub)
    local h, m = 0, 0
    pcall(function()
        for hull in sub:GetHulls(true) do
            local st = hull.Structure
            if st ~= nil then
                local hh = tonumber(st.Health) or 0
                local mm = tonumber(st.MaxHealth) or 0
                if mm > 0 then h = h + hh; m = m + mm end
            end
        end
    end)
    if m <= 0 then return 1 end
    return h / m
end

-- 船壳耐久比（秒级缓存：navBefore 每帧调用，不能每帧遍历所有 hull）
local function subRatio(sub)
    local now = Util.FrameTime()
    local e = ratioCache[sub]
    if e ~= nil and (now - e.t) < RATIO_CACHE_AGE then return e.v end
    local v = hullConditionRatio(sub)
    ratioCache[sub] = { v = v, t = now }
    return v
end

local function distSqBetween(a, b)
    local d = -1
    pcall(function() d = (a.WorldPosition - b.WorldPosition):LengthSquared() end)
    return d
end

-- ===== 数值段（艇级，一次性）=====
local function applyNumbers(sub, role, prof, ti)
    if doneSub[sub] then return 0 end
    local applied = 0
    local mHull  = prof.hullHP        and prof.hullHP[ti]
    local mPart  = prof.partCondition and prof.partCondition[ti]
    local mRange = prof.turretRange   and prof.turretRange[ti]
    local mCap   = prof.capacitor     and prof.capacitor[ti]

    -- ① 船壳额外加成
    if mHull ~= nil then
        pcall(function()
            for hull in sub:GetHulls(true) do
                local st = hull.Structure
                if st ~= nil then
                    local mm = tonumber(st.MaxHealth) or 0
                    local hh = tonumber(st.Health) or 0
                    if mm > 0 then
                        st.MaxHealth = mm * mHull
                        st.Health = hh * mHull
                        applied = applied + 1
                    end
                end
            end
        end)
    end

    -- ② 逐物品：关键部件耐久 / 炮塔射程 / 炮塔电容
    local TurretComp = Components.Turret
    local PowerComp  = Components.PowerContainer
    pcall(function()
        for item in sub:GetItems(false) do
            if item ~= nil and not item.Removed then
                local prefab = item.Prefab
                -- 关键部件耐久
                if mPart ~= nil and prefab ~= nil then
                    local isCritical = false
                    pcall(function()
                        for tag in prefab.Tags do
                            if CRITICAL_TAGS[tostring(tag)] then isCritical = true; break end
                        end
                    end)
                    if isCritical then
                        local mc = tonumber(item.MaxCondition) or 0
                        local c = tonumber(item.Condition) or 0
                        if mc > 0 then
                            item.MaxCondition = mc * mPart
                            item.Condition = c * mPart
                            applied = applied + 1
                        end
                    end
                end
                -- 炮塔射程（Turret.AIRange）
                if mRange ~= nil and TurretComp ~= nil then
                    local turret = item.GetComponent(TurretComp)
                    if turret ~= nil then
                        local cur = tonumber(turret.AIRange) or 0
                        if cur > 0 then
                            turret.AIRange = cur * mRange
                            applied = applied + 1
                        end
                    end
                end
                -- 炮塔电容（tag=supercapacitor，用 PowerContainer）
                if mCap ~= nil and PowerComp ~= nil and prefab ~= nil then
                    local isCap = false
                    pcall(function()
                        for tag in prefab.Tags do
                            if tostring(tag) == "supercapacitor" then isCap = true; break end
                        end
                    end)
                    if isCap then
                        local pc = item.GetComponent(PowerComp)
                        if pc ~= nil then
                            local cap = tonumber(pc.Capacity) or 0
                            local chg = tonumber(pc.Charge) or 0
                            local mrs = tonumber(pc.MaxRechargeSpeed) or 0
                            if cap > 0 then pc.Capacity = cap * mCap end
                            if chg > 0 then pc.Charge = chg * mCap end
                            if mrs > 0 then pc.MaxRechargeSpeed = mrs * mCap end
                            applied = applied + 1
                        end
                    end
                end
            end
        end
    end)

    doneSub[sub] = true
    Diagnostics.Info("[PirateAI][EnemyScaling] " .. tostring(sub.Info and sub.Info.Name or "?")
        .. " → " .. tostring(role) .. " T" .. ti .. "，数值加固 " .. applied .. " 项")
    return applied
end

local function applyNumbersToSub(sub)
    if not isEnemySub(sub) then return end
    local role, _, ti = classified(sub)
    if role == nil then return end
    applyNumbers(sub, role, PROFILES[role], ti)
end

local function applyNumbersAllLoaded()
    pcall(function()
        for sub in Submarine.Loaded do applyNumbersToSub(sub) end
    end)
end

-- ===== 逐角色段（技能 / 反登舰感知，幂等）=====
local function applyCrew(character, prof, ti)
    if character == nil or doneCrew[character] then return end
    doneCrew[character] = true

    -- 技能加成（Skill.Level 无 clamp，本模块自封顶 100）
    local add = prof.skills and prof.skills[ti]
    if add ~= nil and add > 0 and prof.skillIds ~= nil then
        pcall(function()
            local info = character.Info
            if info == nil or info.Job == nil then return end
            for s in info.Job:GetSkills() do
                if s ~= nil then
                    local id = tostring(s.Identifier or "")
                    for i = 1, #prof.skillIds do
                        if id == prof.skillIds[i] then
                            local lv = tonumber(s.Level) or 0
                            s.Level = math.min(100, lv + add)
                            break
                        end
                    end
                end
            end
        end)
    end

    -- 反登舰感知（scout / boss）
    local k = prof.spotDistance and prof.spotDistance[ti]
    if k ~= nil and k > 1 then
        pcall(function()
            local ai = character.AIController
            if ai == nil then return end
            local a = tonumber(ai.enemySpotDistanceInside)
            local b = tonumber(ai.enemySpotDistanceOutside)
            if a ~= nil and a > 0 then ai.enemySpotDistanceInside = a * k end
            if b ~= nil and b > 0 then ai.enemySpotDistanceOutside = b * k end
        end)
    end
end

local function crewTick()
    pcall(function()
        for c in Character.CharacterList do
            if c ~= nil and not c.IsDead and not c.Removed
                and Util.FastEnemyCheck(c) and not doneCrew[c] then
                local sub = nil
                pcall(function() sub = c.Submarine end)
                if sub ~= nil then
                    local role, _, ti = classified(sub)
                    if role ~= nil then applyCrew(c, PROFILES[role], ti) end
                end
            end
        end
    end)
end

-- ===== 行为段：追击 / 脱离（Before）；撞击（After）=====
local function navBefore(instance, ptable)
    if not ENABLE_TACTICS or instance == nil then return end
    local sub, steering, enemy = nil, nil, nil
    pcall(function()
        sub = instance.CommandedSubmarine
        steering = instance.steering
        enemy = instance.EnemySubmarine
    end)
    if sub == nil or steering == nil or not isEnemySub(sub) then return end
    local role, _, ti = classified(sub)
    if role == nil then return end
    local prof = PROFILES[role]

    -- 脱离（scout / boss）：完全接管本帧导航，背向玩家拉开距离
    local canRetreat = prof.retreat and prof.retreat[ti]
    if canRetreat then
        local ratio = subRatio(sub)
        if retreating[sub] then
            if ratio > RETREAT_EXIT then
                retreating[sub] = nil
                Diagnostics.Info("[PirateAI][EnemyScaling] " .. tostring(sub.Info and sub.Info.Name or "?")
                    .. " 船壳回到 " .. string.format("%.0f%%", ratio * 100) .. " → 回战")
            end
        elseif ratio < RETREAT_ENTER then
            retreating[sub] = true
            Diagnostics.Info("[PirateAI][EnemyScaling] " .. tostring(sub.Info and sub.Info.Name or "?")
                .. " 船壳仅 " .. string.format("%.0f%%", ratio * 100) .. " → 脱离")
        end
        if retreating[sub] then
            if enemy ~= nil and steering ~= nil then
                pcall(function()
                    local dx = sub.WorldPosition.X - enemy.WorldPosition.X
                    local dy = sub.WorldPosition.Y - enemy.WorldPosition.Y
                    local len = math.sqrt(dx * dx + dy * dy)
                    if len > 0 then
                        steering.AITacticalTarget = Vector2(
                            sub.WorldPosition.X + dx / len * RETREAT_DISTANCE,
                            sub.WorldPosition.Y + dy / len * RETREAT_DISTANCE)
                    end
                    steering.AIRamTimer = 0
                end)
            end
            ptable.PreventExecution = true   -- 抢下原版导航（含其 Aggressive 分支把目标指回玩家）
            return
        end
    end

    -- 追击（scout / attack / boss）：按档位提前进战
    --   原版只在 NavigationState != Aggressive 时才改状态 ⇒ 我们设成 Aggressive 后不会被回退（= 咬住不放）
    --   方向 A 变体：超出 pursueRange 时不再保持 Inactive，而是朝“最近的敌对角色”移动；
    --   如果没有可用敌对目标且离玩家超过 FAR_STATIC_RANGE，则保持静止。
    local pr = prof.pursueRange and prof.pursueRange[ti]
    if pr ~= nil and enemy ~= nil then
        pcall(function()
            local d2 = distSqBetween(sub, enemy)
            if d2 >= 0 and d2 <= (pr * pr) then
                instance.NavigationState = 2   -- Aggressive
                return
            end

            -- 超出追击范围：从 ShipCommandManager.EnemyCharacters 里找最近的敌对角色。
            local nearest, nearestD2 = nil, -1
            local enemies = nil
            pcall(function() enemies = instance.EnemyCharacters end)
            if enemies ~= nil then
                pcall(function()
                    for c in enemies do
                        if c ~= nil and not c.IsDead and not c.Removed and not c.IsIncapacitated
                            and c.Submarine ~= sub
                        then
                            local cd2 = distSqBetween(sub, c)
                            if cd2 >= 0 and (nearestD2 < 0 or cd2 < nearestD2) then
                                nearest, nearestD2 = c, cd2
                            end
                        end
                    end
                end)
            end

            if nearest ~= nil then
                -- 有敌对目标：Patrol + 目标位置（不能用 Aggressive，否则原版会把目标改回 EnemySubmarine）。
                instance.NavigationState = 1
                steering.AITacticalTarget = nearest.WorldPosition
            elseif d2 > FAR_STATIC_SQ then
                -- 没有可用目标，且离玩家很远：原地待命。
                instance.NavigationState = 0
                steering.AITacticalTarget = sub.WorldPosition
            end
            -- 没有目标但玩家不算太远：不接管，交给原版 Patrol/Aggressive。
        end)
    end
end

local function navAfter(instance, ptable)
    if not ENABLE_TACTICS or instance == nil then return end
    local sub, steering, enemy = nil, nil, nil
    pcall(function()
        sub = instance.CommandedSubmarine
        steering = instance.steering
        enemy = instance.EnemySubmarine
    end)
    if sub == nil or steering == nil or enemy == nil then return end
    if not isEnemySub(sub) then return end
    if retreating[sub] then return end
    local role, _, ti = classified(sub)
    if role == nil then return end
    local prof = PROFILES[role]
    if not (prof.ram and prof.ram[ti]) then return end

    -- 撞击：按档位缩短间隔、放宽距离（原版 1500~8500 / 17.5s）
    pcall(function()
        local cd = ramCd[sub]
        if cd ~= nil and cd > 0 then return end
        local d2 = distSqBetween(sub, enemy)
        if d2 < 0 then return end
        if d2 > (RAM_MAX_DIST * RAM_MAX_DIST) or d2 < (RAM_MIN_DIST * RAM_MIN_DIST) then return end
        local cur = tonumber(steering.AIRamTimer) or 0
        if cur > 0 then return end
        steering.AIRamTimer = RAM_DURATION
        ramCd[sub] = RAM_COOLDOWN
    end)
end

local lastT = nil
local function tacticsTick()
    local now = Util.FrameTime()
    local dt = (lastT ~= nil) and (now - lastT) or TACTICS_INTERVAL
    lastT = now
    for sub, cd in pairs(ramCd) do
        local n = cd - dt
        if n <= 0 then ramCd[sub] = nil else ramCd[sub] = n end
    end
end

function EnemyScaling.Enable()
    if not ENABLED then return end

    -- ① 敌舰加载（遭遇中途刷出）后延迟应用
    Hook.Add("submarineLoaded", "PirateAI.EnemyScaling.SubLoaded", function(sub)
        if sub == nil then return end
        Timer.Wait(function() applyNumbersToSub(sub) end, SUBLOADED_DELAY_MS)
    end)

    -- ② 回合开始后延迟全量兜底扫描（防漏网 / Info 未就绪）
    Hook.Add("roundStart", "PirateAI.EnemyScaling.RoundStart", function()
        Timer.Wait(function()
            applyNumbersAllLoaded()
            Timer.Wait(applyNumbersAllLoaded, SUBLOADED_DELAY_MS)
        end, ROUNDSTART_DELAY_MS)
    end)

    -- ③ 行为段：接管导航（追击 / 脱离）与撞击
    if ENABLE_TACTICS then
        local okB, errB = pcall(function()
            Hook.Patch("PirateAI.EnemyScaling.NavBefore", "Barotrauma.ShipCommandManager",
                "UpdateNavigation", { "System.Single" }, navBefore, Hook.HookMethodType.Before)
        end)
        local okA, errA = pcall(function()
            Hook.Patch("PirateAI.EnemyScaling.NavAfter", "Barotrauma.ShipCommandManager",
                "UpdateNavigation", { "System.Single" }, navAfter, Hook.HookMethodType.After)
        end)
        if not okB or not okA then
            Diagnostics.LogError("[PirateAI][EnemyScaling] UpdateNavigation hook 注册失败: "
                .. tostring(errB) .. " / " .. tostring(errA))
        end
        ThinkBus.Register("PirateAI.EnemyScaling.Tactics", tacticsTick, TACTICS_INTERVAL)
        Diagnostics.Info("[PirateAI] EnemyScaling: 行为段已启用（追击/撞击/脱离）")
    else
        Diagnostics.Info("[PirateAI] EnemyScaling: 行为段已关闭（仅数值）")
    end

    -- ④ 逐角色（技能 / 反登舰感知）
    ThinkBus.Register("PirateAI.EnemyScaling.Crew", crewTick, CREW_INTERVAL)

    Diagnostics.Info("[PirateAI] EnemyScaling enabled (舰种×Tier；基线不动，仅额外加成)")
end

function EnemyScaling.Reset()
    retreating = {}
    ramCd = {}
    ratioCache = {}
    lastT = nil
    -- doneSub / doneCrew / classCache 有意跨局保留（与 TurretRange.baseAirRange 同策略）：
    -- 实例若跨局持久，避免重复加成；新实例会自动重新处理。
end

return EnemyScaling
