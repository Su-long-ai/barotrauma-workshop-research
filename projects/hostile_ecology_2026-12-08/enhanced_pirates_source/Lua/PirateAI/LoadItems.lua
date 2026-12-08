-- 海盗AI增强 - 更智能装填（电池/氧气罐/武器备弹）
-- =====================================================================================
-- 2026-10-18 移植自「更像队友 AI」的 smarter_load_weapon_support / smarter_load_ammo_groups：
--   ① 武器兼容弹药标识：从武器 prefab 的 XML 里取
--        「//ItemContainer//Containable 的标识」∩「//RangedWeapon//RequiredItem 的标识」
--      ⇒ 得到该武器真正能用的弹种集合（支持多弹种武器），按 ItemPrefab 缓存。
--   ② 等效组数：一格里的弹药按「堆叠数 / maxStack」计，单发弹药按「耐久 / 100」计；
--      原实现只数"槽位个数"，会把 1 发满耐久与 1 叠满弹都算作 1 组。
-- =====================================================================================
local Util = require("PirateAI.Util")
local IdleScheduler = require("PirateAI.IdleScheduler")

local LoadItems = {}

-- 注册需要的字段/属性
-- 注：公有成员（如 GetObjective、Wander、HasItem 等）由 LuaCsPatcher 默认直接暴露，
-- 无需也禁止 MakeXxxAccessible 注册；仅 subObjectives 等非公有成员需在此补充。
-- 用 pcall 包裹，任一注册失败都不中断加载。
do
    pcall(function()
        local Field = LuaUserData.MakeFieldAccessible
        local Prop = LuaUserData.MakePropertyAccessible
        local Method = LuaUserData.MakeMethodAccessible

        Util.EnsureRegistered("System.Collections.Generic.List`1[[Barotrauma.AIObjective]]")

        local objective = Util.EnsureRegistered("Barotrauma.AIObjective")
        if objective then
            Field(objective, "subObjectives")
            Prop(objective, "Abandon")
        end

        local idle = Util.EnsureRegistered("Barotrauma.AIObjectiveIdle")
        if idle then Method(idle, "Wander") end

        local itemDesc = Util.EnsureRegistered("Barotrauma.Item")
        if itemDesc then Field(itemDesc, "container") end

        local charDesc = Util.EnsureRegistered("Barotrauma.Character")
        if charDesc then Method(charDesc, "HasItem") end

        local loadItem = Util.EnsureRegistered("Barotrauma.AIObjectiveLoadItem")
        if loadItem then
            Prop(loadItem, "TargetContainerTags")
            Field(loadItem, "targetItem")
            Field(loadItem, "ignoredItems")
            Method(loadItem, "CanEquip")
        end

        local containItem = Descriptors["Barotrauma.AIObjectiveContainItem"]
        if containItem then Field(containItem, "item") end

        -- 2026-10-18 新增：弹药解析与等效组数所需
        local invDesc = Util.EnsureRegistered("Barotrauma.Inventory")
        if invDesc then
            Method(invDesc, "GetItemAt")
            Method(invDesc, "GetItemsAt")
            Method(invDesc, "IsInLimbSlot")
            Prop(invDesc, "Capacity")
        end
        local prefabDesc = Util.EnsureRegistered("Barotrauma.ItemPrefab")
        if prefabDesc then
            Method(prefabDesc, "GetMaxStackSize")
        end
        -- 武器 prefab 的 XML 遍历（ConfigElement → XElement）
        Util.EnsureRegistered("Barotrauma.ContentXElement")
    end)
end

-- 装填类型定义：{物品标签, 可容纳标签, 补给容器标签, 最低耐久}
local LOAD_TYPES = {
    battery = {
        itemTag = Identifier("mobilebattery"),
        containableTag = Identifier("mobilebattery"),
        refillerTag = Identifier("batterycellrecharger"),
        minCondition = 20
    },
    oxygen = {
        itemTag = Identifier("refillableoxygensource"),
        containableTag = Identifier("oxygensource"),
        refillerTag = Identifier("oxygentankrefiller"),
        minCondition = 20
    }
}

local activeLoadTypes = {}

-- 武器备弹常量
local minimumAmmoStacks = 2
local ammoCheckInterval = 3.0

-- =====================================================================================
-- ① 武器兼容弹药标识（prefab 级，带缓存）
-- =====================================================================================
local weaponAmmoCache = {}   -- [ItemPrefab] = { identifiers } | false

-- 读取元素上的 identifiers/identifier/tags/tag/items/item 属性，追加到 out
local ATTR_KEYS = { "identifiers", "identifier", "tags", "tag", "items", "item" }
local function collectIdentifiers(elem, out)
    for i = 1, #ATTR_KEYS do
        local arr = nil
        pcall(function() arr = elem:GetAttributeIdentifierArray(ATTR_KEYS[i]) end)
        if arr ~= nil then
            pcall(function()
                for id in arr do out[#out + 1] = id end
            end)
        end
    end
end

-- 递归扫描武器 prefab：收集 Containable 标识 与 RangedWeapon 子树下的 RequiredItem 标识
local function scanWeaponTree(elem, state, inRanged, depth)
    if elem == nil or depth > 10 then return end

    local name = nil
    pcall(function() name = tostring(elem.Name):lower() end)
    if name == nil or name == "" then return end

    local thisRanged = inRanged or name == "rangedweapon"

    if name == "containable" then
        local ids = {}
        collectIdentifiers(elem, ids)
        for i = 1, #ids do state.containable[ids[i]] = true end
    elseif (name == "requireditem" or name == "requireditems") and inRanged then
        local ids = {}
        collectIdentifiers(elem, ids)
        for i = 1, #ids do state.required[ids[i]] = true end
    end

    pcall(function()
        for child in elem:GetChildElements() do
            scanWeaponTree(child, state, thisRanged, depth + 1)
        end
    end)
end

-- 解析武器 prefab → 兼容弹药标识数组；解析失败或无交集返回 nil
local function parseWeaponAmmo(prefab)
    local root = nil
    pcall(function()
        local ce = prefab.ConfigElement
        if ce ~= nil then root = ce.Element end
    end)
    if root == nil then return nil end

    local state = { containable = {}, required = {} }
    pcall(scanWeaponTree, root, state, false, 0)

    local result = {}
    for id in pairs(state.required) do
        if state.containable[id] then result[#result + 1] = id end
    end
    if #result == 0 then return nil end
    return result
end

local function getWeaponAmmoIdentifiers(weapon)
    local prefab = nil
    pcall(function() prefab = weapon.Prefab end)
    if prefab == nil then return nil end

    local cached = weaponAmmoCache[prefab]
    if cached ~= nil then
        return cached == false and nil or cached
    end

    local parsed = parseWeaponAmmo(prefab)
    weaponAmmoCache[prefab] = parsed or false
    return parsed
end

-- 弹药是否属于该武器的兼容集合（按 identifier 或 tag 匹配）
local function matchesAmmo(item, allowed)
    local matched = false
    pcall(function()
        local id = item.Prefab.Identifier
        for i = 1, #allowed do
            if id == allowed[i] or item.HasTag(allowed[i]) then
                matched = true
                return
            end
        end
    end)
    return matched
end

-- =====================================================================================
-- ② 等效组数
-- =====================================================================================
local function ammoGroupCount(inventory, ammoType)
    local groups = 0
    local capacity = 0
    pcall(function() capacity = inventory.Capacity end)

    for slot = 0, capacity - 1 do
        local item = nil
        pcall(function() item = inventory:GetItemAt(slot) end)
        if item ~= nil and item.Condition > 0 then
            local inAny = false
            pcall(function() inAny = inventory:IsInLimbSlot(item, InvSlotType.Any) == true end)
            local sameId = false
            pcall(function() sameId = item.Prefab.Identifier == ammoType end)

            if inAny and sameId then
                -- 该格内同类弹药的总数
                local stacked = 0
                pcall(function()
                    for stackItem in inventory:GetItemsAt(slot) do
                        if stackItem.Prefab.Identifier == ammoType and stackItem.Condition > 0 then
                            stacked = stacked + 1
                        end
                    end
                end)
                if stacked < 1 then stacked = 1 end

                local maxStack = 1
                pcall(function() maxStack = tonumber(item.Prefab:GetMaxStackSize(inventory)) or 1 end)

                if maxStack > 1 then
                    groups = groups + stacked / maxStack
                else
                    groups = groups + item.ConditionPercentage / 100
                end
            end
        end
    end
    return groups
end

-- =====================================================================================
-- ③ 找出「需要补弹」的武器
-- =====================================================================================
local function findCurrentAmmoType(weapon, inventory, allowed)
    -- 武器自身弹仓优先
    local weaponInv = nil
    pcall(function() weaponInv = weapon.OwnInventory end)
    if weaponInv ~= nil then
        local found = nil
        pcall(function()
            for item in weaponInv:GetAllItems(true) do
                if item.Condition > 0 and matchesAmmo(item, allowed) then
                    found = item.Prefab.Identifier
                    return
                end
            end
        end)
        if found ~= nil then return found end
    end

    -- 其次角色背包 Any 槽位
    local capacity = 0
    pcall(function() capacity = inventory.Capacity end)
    for slot = 0, capacity - 1 do
        local item = nil
        pcall(function() item = inventory:GetItemAt(slot) end)
        if item ~= nil and item.Condition > 0 then
            local inAny, ok = false, false
            pcall(function()
                inAny = inventory:IsInLimbSlot(item, InvSlotType.Any) == true
                ok = matchesAmmo(item, allowed)
            end)
            if inAny and ok then return item.Prefab.Identifier end
        end
    end
    return nil
end

-- 返回 { searchIds = {...}, ammoType = Identifier } 或 nil
local function findAmmoToRestock(character)
    local inventory = nil
    pcall(function() inventory = character.Inventory end)
    if inventory == nil then return nil end

    local weapons = {}
    pcall(function()
        for item in inventory:GetAllItems(true) do
            if item.GetComponent(Components.RangedWeapon) ~= nil then
                weapons[#weapons + 1] = item
            end
        end
    end)

    for i = 1, #weapons do
        local weapon = weapons[i]
        local allowed = getWeaponAmmoIdentifiers(weapon)
        if allowed ~= nil then
            local ammoType = findCurrentAmmoType(weapon, inventory, allowed)
            local groups = 0
            if ammoType ~= nil then
                groups = ammoGroupCount(inventory, ammoType)
            end
            if groups < minimumAmmoStacks then
                return {
                    -- 已有弹种 → 只找该弹种；否则按整个兼容集合找
                    searchIds = ammoType ~= nil and { ammoType } or allowed,
                    ammoType = ammoType,
                }
            end
        end
    end
    return nil
end

-- 创建补弹目标并加入父目标
-- 2026-10-18 修复：Lua table 无法匹配 AIObjectiveGetItem 的 IEnumerable<Identifier> 重载
--   （错误：function call doesn't match any overload）。改用单个 Identifier 的 7 参数重载；
--   多候选时取第一个（已有弹种时 searchIds 本来就只有 1 个元素）。
local function RestockAmmo(character, parentObjective, searchIds)
    local targetId = searchIds ~= nil and searchIds[1] or nil
    local manager = parentObjective ~= nil and parentObjective.objectiveManager or nil
    if targetId == nil or manager == nil then return end
    local getItemObj = AIObjectiveGetItem(
        character,
        targetId,
        manager,
        false,
        false,
        1,
        false
    )
    getItemObj.AllowStealing = false
    getItemObj.AllowDangerousPressure = false
    getItemObj.AllowToFindDivingGear = false
    getItemObj.Equip = false
    getItemObj.SpeakIfFails = false
    getItemObj.TakeWholeStack = true
    getItemObj.SourceObjective = parentObjective
    pcall(function() parentObjective.subObjectives.Add(getItemObj) end)
end

-- 检查背包武器备弹，不足则补弹
local function CheckWeaponAmmo(character, parentObjective)
    if character == nil then return end
    if not Util.TimedCheck(character, "weaponAmmo", ammoCheckInterval) then return end

    local need = nil
    pcall(function() need = findAmmoToRestock(character) end)
    if need == nil then return end
    RestockAmmo(character, parentObjective, need.searchIds)
end

function LoadItems.Enable()
    -- 默认启用电池 + 氧气装填
    activeLoadTypes.battery = LOAD_TYPES.battery
    activeLoadTypes.oxygen = LOAD_TYPES.oxygen

    -- 电池/氧气：装填时优先选择低电量/低氧物品
    Hook.Patch("PirateAI.LoadItems.1", "Barotrauma.AIObjectiveLoadItem", "IsValidContainable", nil,
    function(instance, ptable)
        if not Util.FastEnemyCheck(instance.character) then return end

        for _, loadData in pairs(activeLoadTypes) do
            if Util.Contains(instance.TargetContainerTags, loadData.refillerTag) then
                ptable.PreventExecution = true
                return Util.MatchItem(instance.character, ptable["item"], nil, nil,
                function(character, item)
                    if Util.Contains(instance.ignoredItems, item) or
                        Util.ParentItemsHaveDontTakeItemsTag(item)
                    then
                        return false
                    end

                    local container = item.container

                    if container and
                        container.HasTag(loadData.refillerTag) and
                        Util.PoweredItemHasNeededPower(container)
                    then
                        return false
                    end

                    if not item.IsFullCondition and
                        not (item.ConditionIncreasedRecently and
                            (character.HasItem(item) or instance.CanEquip(item, false)))
                    then
                        return true
                    end
                    return false
                end)
            end
        end
    end, Hook.HookMethodType.Before)

    -- 电池/氧气：targetItem 为空时主动寻找低电量/低氧物品
    Hook.Patch("PirateAI.LoadItems.2", "Barotrauma.AIObjectiveLoadItem", "Act", nil,
    function(instance, ptable)
        if not Util.FastEnemyCheck(instance.character) then return end

        for _, loadData in pairs(activeLoadTypes) do
            if Util.Contains(instance.TargetContainerTags, loadData.refillerTag) then
                local character = instance.character
                local item = instance.targetItem

                if item == nil then
                    ptable.PreventExecution = true

                    item = Util.FindItem(character, Item.ItemList, loadData.itemTag, {0, loadData.minCondition},
                    function(character, item)
                        if Util.Contains(instance.ignoredItems, item) or
                            item.ConditionPercentage >= loadData.minCondition or
                            Util.ParentItemsHaveDontTakeItemsTag(item) or
                            item.ConditionIncreasedRecently
                        then
                            return false
                        end

                        local container = item.Container

                        return not (container and
                            container.HasTag(loadData.refillerTag) and
                            Util.PoweredItemHasNeededPower(container))
                    end)

                    if item == nil then
                        instance.Abandon = true
                    end

                    instance.targetItem = item
                    pcall(function() instance.objectiveManager.GetObjective(AIObjectiveIdle).Wander(ptable["deltaTime"]) end)
                end
                break
            end
        end
    end, Hook.HookMethodType.Before)

    -- 武器备弹：空闲时检查并补弹（由 IdleScheduler 统一调度）
    IdleScheduler.Register("loadItemsAmmo", function(instance, ptable)
        CheckWeaponAmmo(instance.character, instance)
    end)
end

-- 回合结束清理：武器→弹药标识缓存以 ItemPrefab 为 key（预制件跨局通常持久，
-- 但缓存的是"解析结果"，清掉无副作用且避免极端情况下滞留）
function LoadItems.Reset()
    weaponAmmoCache = {}
end

return LoadItems
