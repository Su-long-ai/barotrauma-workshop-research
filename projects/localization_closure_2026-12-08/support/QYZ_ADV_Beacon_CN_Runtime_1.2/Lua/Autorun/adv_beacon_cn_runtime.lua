local ADV_SUBS = {
    ["BeaconStation_ADVBS-001"] = true,
    ["BeaconStation_ADVBS-002"] = true,
    ["BeaconStation_ADVBS-003"] = true,
    ["BeaconStation_ADVBS-004"] = true,
    ["BeaconStation_ADVBS-005"] = true,
    ["BeaconStation_ADVBS-006"] = true,
    ["BeaconStation_ADVBS-007"] = true,
    ["BeaconStation_ADVBS-008"] = true,
    ["BeaconStation_ADVBS-009"] = true,
    ["BeaconStation_ADVBS-010"] = true,
    ["BeaconStation_ADVBS-011"] = true,
    ["BeaconStation_ADVBS-012"] = true,
    ["BeaconStation_ADVBS-013"] = true,
    ["BeaconStation_ADVBS-014"] = true,
    ["BeaconStation_ADVBS-015"] = true,
    ["BeaconStation_ADVBS-016"] = true,
    ["BeaconStation_ADVBS-017"] = true,
    ["BeaconStation_ADVBS-018"] = true,
    ["BeaconStation_ADVBS-019"] = true,
    ["BeaconStation_ADVBS-020"] = true,
    ["BeaconStation_ADVBS-021"] = true,
    ["BeaconStation_ADVBS-022"] = true,
    ["BeaconStation_ADVBS-023"] = true,
    ["BeaconStation_ADVBS-024"] = true,
    ["BeaconStation_ADVBS-025"] = true,
    ["BeaconStation_ADVBS-026_bandit"] = true,
    ["BeaconStation_ADVBS-027"] = true,
    ["BeaconStation_ADVBS-028"] = true,
    ["BeaconStation_ADVBS-029"] = true,
    ["BeaconStation_ADVBS-030"] = true,
    ["BeaconStation_ADVBS-031"] = true,
    ["BeaconStation_ADVBS-032"] = true,
    ["BeaconStation_ADVBS-033"] = true,
    ["BeaconStation_ADVBS-034"] = true,
    ["BeaconStation_ADVBS-035"] = true,
    ["BeaconStation_ADVBS-036"] = true,
    ["BeaconStation_ADVBS-037_bandit"] = true,
    ["BeaconStation_ADVBS-038_bandit"] = true,
    ["BeaconStation_ADVBS-039_bandit"] = true,
    ["BeaconStation_ADVBS-040"] = true,
    ["BeaconStation_ADVBS-041"] = true,
    ["BeaconStation_ADVBS-042"] = true,
    ["BeaconStation_ADVBS-043"] = true,
    ["BeaconStation_ADVBS-044"] = true,
    ["BeaconStation_ADVBS-045_bandit"] = true,
    ["BeaconStation_ADVBS-046_bandit"] = true,
    ["BeaconStation_ADVBS-047"] = true,
    ["BeaconStation_ADVBS-048"] = true,
    ["BeaconStation_ADVBS-049"] = true,
    ["BeaconStation_ADVBS-050_bandit"] = true,
    ["BeaconStation_ADVBS-051"] = true,
    ["BeaconStation_ADVBS-052"] = true,
    ["BeaconStation_ADVBS-053"] = true,
    ["BeaconStation_ADVBS-054"] = true,
    ["BeaconStation_ADVBS_A1Shuttle"] = true,
    ["BeaconStation_ADVBS_E1Shuttle"] = true,
    ["BeaconStation_ADVBS_E2Shuttle"] = true,
    ["BeaconStation_ADVBS_E3Shuttle"] = true,
    ["BeaconStation_ADVBS_E4Shuttle"] = true,
    ["BeaconStation_ADVBS_E5Shuttle"] = true,
    ["BeaconStation_ADVBS_S-1_Drone"] = true,
}

local EXACT = {
    ["ADV BEACON STATIONS"] = "高级信标站",
    ["The shipyard 67 is proud to announce the release of the \"ARONNAX\", a new explorer class submarine."] = "67号船厂隆重宣布推出全新探索级潜艇“阿罗纳克斯”。",
    ["SYSTEM ONLINE"] = "系统在线",
    ["PUMPS"] = "水泵",
    ["Sector \"45fsd2yn39\" : we lost contact with the excavation site 13. A rescue team is wanted to investigate."] = "区域“45fsd2yn39”：我们与13号发掘场失去联系。现招募救援队前往调查。",
    ["Tleilaxu scientists report moloch activity in sector \"45vf2yu4s88\"."] = "特莱拉苏科学家报告区域“45vf2yu4s88”出现摩洛克活动。",
    ["Loud explosion at the mining station yesterday. 3 miners injured and 2 dead. An investigation is underway."] = "昨日采矿站发生剧烈爆炸，3名矿工受伤、2人死亡。调查正在进行。",
    ["Tomorrow at medical center, The doctor Harleen Quinzel will give a lecture on mental health."] = "明日医疗中心将由哈琳·奎泽尔医生举办心理健康讲座。",
    ["-CORDOUAN-"] = "-科尔杜昂-",
    ["PUMPS ON"] = "水泵开启",
    ["system online..."] = "系统在线……",
    ["EXCAVATION SITE - 13"] = "13号发掘场",
    ["WARNING: DANGEROUS AREA"] = "警告：危险区域",
    ["AXLOTL TANKS ARE READY"] = "美西螈培养舱已就绪",
    ["analyzes in progress......"] = "分析进行中……",
    ["alien ruins access is closed."] = "异星遗迹入口已关闭。",
    ["METHANE"] = "甲烷",
    ["GAS WELL - 9"] = "9号气井",
    ["ON/OFF"] = "开/关",
    ["- LA COUBRE -"] = "-拉库布尔-",
    ["AMMO STORAGE: CLOSED"] = "弹药库：关闭",
    ["DIVING ROOM: CLOSED"] = "潜水室：关闭",
    ["PUMP"] = "水泵",
    ["O² GENERATOR ROOM: CLOSED"] = "氧气发生器室：关闭",
    ["MILITARY STATION - 1"] = "1号军事站",
    ["SYSTEMS"] = "系统",
    ["ONLINE"] = "在线",
    ["MILITARY STATION - 2"] = "2号军事站",
    ["AUTHORIZED PERSONNEL ONLY"] = "仅限授权人员",
    ["SECURITY CAM"] = "安防监控",
    ["LAB-1"] = "实验室-1",
    ["LAB-2"] = "实验室-2",
    ["LAB-3"] = "实验室-3",
    ["EXIT"] = "出口",
    ["LAB-4"] = "实验室-4",
    ["AIRLOCK"] = "气闸",
    ["POWER"] = "功率",
    ["AMBULANCE"] = "救护艇",
    ["WELCOME"] = "欢迎",
    ["Reactor B"] = "反应堆B",
    ["Reactor A Offline"] = "反应堆A离线",
    ["Reactor A"] = "反应堆A",
    ["Power: 3539"] = "功率：3539",
    ["Charge: 3450"] = "电量：3450",
    ["Power: 245"] = "功率：245",
    ["SHUTDOWN"] = "关闭",
    ["REACTOR"] = "反应堆",
    ["Pump Off"] = "水泵关闭",
    ["Reactors Room:"] = "反应堆室：",
    ["Water level: 10%"] = "水位：10%",
    ["Ox. level: 64%"] = "氧气水平：64%",
    ["Reactor B Offline"] = "反应堆B离线",
    ["Warning! High voltage lines outside, be careful."] = "警告！外部有高压线路，请小心。",
    ["Tools"] = "工具",
    ["Orange Line"] = "橙线",
    ["BLUE LINE"] = "蓝线",
    ["EUROPALINES"] = "欧罗巴线路公司",
    ["Blue Line"] = "蓝线",
    ["Snack"] = "零食",
    ["Maintenance"] = "维护",
    ["EUROPALINES STATION 11"] = "欧罗巴线路公司11号站",
    ["PERSONNEL ONLY"] = "仅限工作人员",
    ["AUTHORIZED"] = "已授权",
    ["TECHNICAL ROOM"] = "设备间",
    ["SHUTTLE DOCKED"] = "穿梭艇已对接",
    ["STATION 11"] = "11号站",
    ["Welcome on board."] = "欢迎登艇。",
    ["POWER: 1207kW"] = "功率：1207 kW",
    ["FUEL: 100%"] = "燃料：100%",
    ["SPEED: 12 km/h"] = "速度：12 km/h",
    ["BATTERIES: 100%"] = "电池：100%",
    ["OXYGEN: 100%"] = "氧气：100%",
    ["DEPTH: 1053m || 33km/h"] = "深度：1053 m || 33 km/h",
    ["RED LINE"] = "红线",
    ["GREEN LINE"] = "绿线",
    ["Red Line"] = "红线",
    ["Green Line"] = "绿线",
    ["Duty Free"] = "免税店",
    ["EUROPALINES SATION 12"] = "欧罗巴线路公司12号站",
    ["STATION 12"] = "12号站",
    ["NEXT SHUTTLE IN 30 MIN"] = "下一班穿梭艇30分钟后到达",
    ["EUROPALINES STATION 15"] = "欧罗巴线路公司15号站",
    ["STATION 15"] = "15号站",
    ["NEXT SHUTTLE IN 48 MIN"] = "下一班穿梭艇48分钟后到达",
    ["ORANGE LINE"] = "橙线",
    ["EUROPALINES STATION 3"] = "欧罗巴线路公司3号站",
    ["STATION 3"] = "3号站",
    ["ORANGE LINE: NEXT SHUTTLE IN 30 MIN..."] = "橙线：下一班穿梭艇30分钟后到达……",
    ["EUROPALINES STATION 8"] = "欧罗巴线路公司8号站",
    ["STATION 8"] = "8号站",
    ["EUROPALINES STATION 9"] = "欧罗巴线路公司9号站",
    ["STATION 9"] = "9号站",
    ["NEXT SHUTTLE IN 17 MIN"] = "下一班穿梭艇17分钟后到达",
    ["<<<--- Pump off.◣◣◣◣"] = "<<<--- 水泵关闭。◣◣◣◣",
    ["ICE RESEARCH LAB"] = "冰层研究实验室",
    ["REACTOR:"] = "反应堆：",
    ["Laser controls..."] = "激光控制……",
    ["C-14 dating in progress...◣◣◣◣"] = "C-14年代测定进行中……◣◣◣◣",
    ["Outside temp.: -22 °C"] = "外部温度：-22 °C",
    ["Depth: 3728m"] = "深度：3728 m",
    ["receiving a signal..."] = "正在接收信号……",
    ["16-bit"] = "16位",
    ["19.7 MHz"] = "频率：19.7 MHz",
    ["DORMS"] = "宿舍",
    ["ARMORY"] = "军械库",
    ["COMMAND ROOM"] = "指挥室",
    ["SHOWERS"] = "淋浴间",
    ["CANTEEN"] = "食堂",
    ["CHARGE: 67%"] = "电量：67%",
    ["STATUT: ONLINE"] = "状态：在线",
    ["CHARGE: 44%"] = "电量：44%",
    ["SYSTEM STATUS"] = "系统状态",
    ["REACTOR: ONLINE"] = "反应堆：在线",
    ["SONAR: ONLINE"] = "声呐：在线",
    ["LOCKED"] = "已锁定",
    ["INCOMING TRANSMISSION ON CHANNEL 4..."] = "4号频道收到传入通讯……",
    ["WEAPONS: ONLINE"] = "武器系统：在线",
    ["DAILY MENU"] = "今日菜单",
    ["- Moloch' burger"] = "- 摩洛克汉堡",
    ["- french fries"] = "- 炸薯条",
    ["- donut"] = "- 甜甜圈",
    ["- seaweed salad"] = "- 海藻沙拉",
    ["OXYGEN: 98%"] = "氧气：98%",
    ["PUMPS: OFFLINE"] = "水泵：离线",
    ["Union Aerospace Corporation"] = "联合航空航天公司",
    ["UAC"] = "联合航空航天公司",
    ["WEAPONS RESEARCH LAB"] = "武器研究实验室",
    ["Backup in progress....."] = "正在备份……",
    ["Test protocol 3B-18 launched....."] = "3B-18测试协议已启动……",
    ["Data analysis completed."] = "数据分析完成。",
    ["Power:"] = "功率：",
    ["SYSTEM ONLINE..."] = "系统在线……",
    ["PUMPING STATION N°4"] = "4号泵站",
    ["PWR: 2305 kW"] = "功率：2305 kW",
    ["PRESSURE: 17 bar"] = "压力：17 bar",
    ["OFF"] = "关闭",
    ["INDUSTRIES"] = "工业",
    ["WEYLAND"] = "维兰",
    ["OFFICES"] = "办公室",
    ["\"Building a better future.\""] = "“建设更美好的未来。”",
    ["SYSTEM"] = "系统",
    ["WAYLAND INDUSTRIES"] = "维兰工业",
    ["statut: online"] = "状态：在线",
    ["power: 1258 kW"] = "功率：1258 kW",
    ["P1: OFF"] = "P1：关闭",
    ["P2: OFF"] = "P2：关闭",
    ["WARNING! Indigenous life detected..."] = "警告！检测到本地生命体……",
    ["Initialization boot  sequence....."] = "初始化启动序列……",
    ["Reactor statut: online."] = "反应堆状态：在线。",
    ["Sensors: online."] = "传感器：在线。",
    ["Oxygen: 100%."] = "氧气：100%。",
    ["Boot sequence sucessfull."] = "启动序列成功。",
    ["Systems online."] = "系统在线。",
    ["NEXPHARMA"] = "奈克斯制药",
    ["\"Preserving the health of the people\""] = "“守护大众健康”",
    ["GENETICS LAB"] = "基因实验室",
    ["Private"] = "非公开区域",
    ["VODKA"] = "伏特加",
    ["RHUM"] = "朗姆酒",
    ["Credit!"] = "赊账！",
    ["Ladies"] = "女卫生间",
    ["Gentlemen"] = "男卫生间",
    ["No weapon allowed!"] = "禁止携带武器！",
    ["WISKEY"] = "威士忌",
    ["Moloch"] = "摩洛克",
    ["Beer"] = "啤酒",
    ["ADV"] = "高级信标",
    ["e@#3!y;k*74sqs-$=XMjd%..."] = "[乱码数据]……",
    ["data error..."] = "数据错误……",
    ["synch error..."] = "同步错误……",
    ["Defense sytem: Offline"] = "防御系统：离线",
    ["WATER: 100%"] = "水位：100%",
    ["OXYGEN"] = "氧气",
    ["Sy$t3m h@çked......"] = "系统遭入侵……",
    ["Target Search......Ok"] = "目标搜索……正常",
    ["Data Analysis........Ok"] = "数据分析……正常",
    ["Incoming data...."] = "正在接收数据……",
    ["DIVING"] = "潜水",
    ["SUIT"] = "潜水服",
    ["STATION"] = "站点",
    ["REACTOR A"] = "反应堆A",
    ["REACTOR B"] = "反应堆B",
    ["POWER: 12414 kW"] = "功率：12414 kW",
    ["EXPERIMENTAL"] = "实验",
    ["WARNING: HIGH ENERGY !"] = "警告：高能量！",
    ["XLIII"] = "四十三",
    ["CRANE ONLINE..."] = "起重机在线……",
    ["POWER: 1447kW"] = "功率：1447 kW",
    ["ENGINEERING: CLOSED"] = "工程区：关闭",
    ["SONAR"] = "声呐",
    ["STATUTS"] = "状态",
    ["MONITOR"] = "监视器",
    ["WATER:"] = "水位：",
    ["Incoming signal:"] = "传入信号：",
    ["Water:"] = "水位：",
    ["SUPPLY"] = "补给",
    ["Researching data..."] = "正在研究数据……",
    ["All data deleted..."] = "所有数据已删除……",
    ["Data found..."] = "发现数据……",
    ["GIFT"] = "礼品",
    ["CONTROL"] = "控制",
    ["Order: n°36 in progress."] = "36号订单处理中。",
    ["KITCHEN"] = "厨房",
    ["DISCOUNT"] = "折扣",
    ["2 Moloch maxi menu ordered -> 1 free r.."] = "订购2份摩洛克超值套餐 → 赠送1份……",
    ["Best choice"] = "最佳选择",
    ["on Europa"] = "木卫二之选",
    ["MORBUSINE"] = "莫布辛",
    ["Special OFFER"] = "特别优惠",
    ["MALL"] = "商场",
    ["KURY"] = "库里",
    ["TECHNICAL AREA AUTHORIZED PERSONNEL ONLY"] = "设备区：仅限授权人员",
    ["WATER LEVEL"] = "水位",
    ["OFFICERS"] = "军官区",
    ["ADVBS - 51"] = "高级信标站-51",
    ["# SYSTEM ONLINE...."] = "# 系统在线……",
    ["# POWER:"] = "# 功率：",
    ["DRONE"] = "无人机",
    ["OFFLINE"] = "离线",
    ["UNDOCKED"] = "未对接",
    ["STATUT:"] = "状态：",
    ["# OXYGEN:"] = "# 氧气：",
    ["WARNING"] = "警告",
    ["WARNING !"] = "警告！",
    ["AIR CONTAMINATION"] = "空气污染",
    ["CONTROLLED ATMOSPHERE"] = "受控大气环境",
    ["EXPERIMENTAL GREENHOUSE"] = "实验温室",
    ["ADVBS - 53"] = "高级信标站-53",
    ["ADVBS-54"] = "高级信标站-54",
    ["DUCT BLOCK:"] = "风管堵塞：",
    ["DUCT BLOCK"] = "风管堵塞",
    ["JONCTION BOX"] = "接线盒",
    ["OPEN"] = "开启",
    ["CLOSED"] = "关闭",
}

local TOTAL_PATCHED = 0

local function normalizeSource(value)
    local v = tostring(value or "")
    v = string.gsub(v, "\r", " ")
    v = string.gsub(v, "\n", " ")
    v = string.gsub(v, "\194\160", " ")
    v = string.gsub(v, "\226\128\139", "")
    v = string.gsub(v, "^%s+", "")
    v = string.gsub(v, "%s+$", "")
    v = string.gsub(v, "%s+", " ")
    return v
end

local NORMALIZED_EXACT = {}
for source, replacement in pairs(EXACT) do
    NORMALIZED_EXACT[normalizeSource(source)] = replacement
end

local function hexBytes(value)
    local v = tostring(value or "")
    local out = {}
    for i = 1, math.min(#v, 160) do
        out[#out + 1] = string.format("%02X", string.byte(v, i))
    end
    return table.concat(out, "")
end

local function isScoped(item)
    if item == nil or item.Submarine == nil or item.Submarine.Info == nil then return false end
    local name = tostring(item.Submarine.Info.Name)
    return ADV_SUBS[name] == true
end

local function dynamic(text)
    if text == nil then return nil end
    local v = normalizeSource(text)
    local x

    x = string.match(v, "^POWER:%s*(.+)$")
    if x then return "功率：" .. x end
    x = string.match(v, "^Power:%s*(.+)$")
    if x then return "功率：" .. x end
    x = string.match(v, "^power:%s*(.+)$")
    if x then return "功率：" .. x end
    x = string.match(v, "^PWR:%s*(.+)$")
    if x then return "功率：" .. x end
    x = string.match(v, "^# POWER:%s*(.*)$")
    if x then return "# 功率：" .. x end

    x = string.match(v, "^CHARGE:%s*(.+)$")
    if x then return "电量：" .. x end
    x = string.match(v, "^Charge:%s*(.+)$")
    if x then return "电量：" .. x end
    x = string.match(v, "^FUEL:%s*(.+)$")
    if x then return "燃料：" .. x end
    x = string.match(v, "^SPEED:%s*(.+)$")
    if x then return "速度：" .. x end
    x = string.match(v, "^BATTERIES:%s*(.+)$")
    if x then return "电池：" .. x end
    x = string.match(v, "^OXYGEN:%s*(.+)$")
    if x then return "氧气：" .. x end
    x = string.match(v, "^Oxygen:%s*(.+)$")
    if x then return "氧气：" .. x end
    x = string.match(v, "^# OXYGEN:%s*(.*)$")
    if x then return "# 氧气：" .. x end
    x = string.match(v, "^DEPTH:%s*(.+)$")
    if x then return "深度：" .. x end
    x = string.match(v, "^Depth:%s*(.+)$")
    if x then return "深度：" .. x end
    x = string.match(v, "^WATER:%s*(.+)$")
    if x then return "水位：" .. x end
    x = string.match(v, "^Water:%s*(.+)$")
    if x then return "水位：" .. x end
    x = string.match(v, "^Water level:%s*(.+)$")
    if x then return "水位：" .. x end
    x = string.match(v, "^Ox%. level:%s*(.+)$")
    if x then return "氧气水平：" .. x end
    x = string.match(v, "^PRESSURE:%s*(.+)$")
    if x then return "压力：" .. x end
    x = string.match(v, "^Outside temp%.:%s*(.+)$")
    if x then return "外部温度：" .. x end
    if string.match(v, "^<<<%-%-%- Pump off%.") then
        return "<<<--- 水泵关闭。"
    end
    if string.match(v, "^C%-14 dating in progress") then
        return "C-14年代测定进行中……"
    end
    x = string.match(v, "^NEXT SHUTTLE IN%s+(.+)%s+MIN$")
    if x then return "下一班穿梭艇" .. x .. "分钟后到达" end

    local destination, minutes = string.match(v, "^ORANGE LINE:%s*NEXT SHUTTLE TO%s+\\\"([^\\\"]+)\\\"%s+IN%s+(%d+)%s+MIN%.%.%.$")
    if destination and minutes then
        if destination == "KRYTOGORSK CITY" then destination = "克里托戈尔斯克城" end
        return "橙线：下一班前往“" .. destination .. "”的穿梭艇将在" .. minutes .. "分钟后到达……"
    end
    return nil
end

local function translate(text)
    if text == nil then return nil end
    local raw = tostring(text)
    local normalized = normalizeSource(raw)
    if normalized == "[CurrentBiomeName]" then return nil end
    return EXACT[raw] or EXACT[normalized] or NORMALIZED_EXACT[normalized] or dynamic(normalized)
end

local function patchItem(item)
    if not isScoped(item) then return false end
    local label = item:GetComponentString("ItemLabel")
    if label == nil then return false end
    local replacement = translate(label.Text)
    if replacement == nil or replacement == tostring(label.Text) then return false end
    label.Text = replacement
    TOTAL_PATCHED = TOTAL_PATCHED + 1
    return true
end

local function countUnresolved()
    local unresolved = 0
    local samples = {}
    local sampleHex = {}
    for _, item in pairs(Item.ItemList) do
        if isScoped(item) then
            local label = item:GetComponentString("ItemLabel")
            if label ~= nil then
                local raw = tostring(label.Text)
                local normalized = normalizeSource(raw)
                if normalized ~= "[CurrentBiomeName]" and string.find(normalized, "[A-Za-z][A-Za-z][A-Za-z][A-Za-z]") ~= nil then
                    unresolved = unresolved + 1
                    if #samples < 12 then
                        table.insert(samples, normalized)
                        table.insert(sampleHex, hexBytes(raw))
                    end
                end
            end
        end
    end
    print("[QYZ ADV CN] unresolved ItemLabel count=" .. tostring(unresolved))
    if #samples > 0 then
        print("[QYZ ADV CN] unresolved samples=" .. table.concat(samples, " || "))
        print("[QYZ ADV CN] unresolved hex=" .. table.concat(sampleHex, " || "))
    end
    return unresolved
end

local function patchAll(audit)
    local changed = 0
    for _, item in pairs(Item.ItemList) do
        if patchItem(item) then changed = changed + 1 end
    end
    print("[QYZ ADV CN] patched ItemLabel count=" .. tostring(changed) .. " cumulative=" .. tostring(TOTAL_PATCHED))
    if audit then countUnresolved() end
end

print("[QYZ ADV CN] runtime support v1.2 loaded")
Hook.Add("roundStart", "qyz.adv.cn.roundstart", function()
    -- Beacon labels can be created and then rewritten by signal components during round startup.
    -- Use bounded startup sweeps instead of a permanent polling loop.
    Timer.Wait(function() patchAll(false) end, 250)
    Timer.Wait(function() patchAll(false) end, 1500)
    Timer.Wait(function() patchAll(false) end, 4000)
    Timer.Wait(function() patchAll(false) end, 7000)
    Timer.Wait(function() patchAll(true) end, 10000)
end)
Hook.Add("item.created", "qyz.adv.cn.itemcreated", function(item)
    Timer.Wait(function() patchItem(item) end, 1)
end)
Hook.Add("signalReceived", "qyz.adv.cn.signal", function(signal, connection)
    if connection == nil or connection.Item == nil then return end
    if tostring(connection.Name) ~= "set_text" then return end
    Timer.Wait(function() patchItem(connection.Item) end, 1)
end)
)
    if destination and minutes then
        if destination == "KRYTOGORSK CITY" then destination = "克里托戈尔斯克城" end
        return "橙线：下一班前往“" .. destination .. "”的穿梭艇将在" .. minutes .. "分钟后到达……"
    end
    return nil
end

local function translate(text)
    if text == nil then return nil end
    local raw = tostring(text)
    local normalized = normalizeSource(raw)
    if normalized == "[CurrentBiomeName]" then return nil end
    return EXACT[raw] or EXACT[normalized] or NORMALIZED_EXACT[normalized] or dynamic(normalized)
end

local function patchItem(item)
    if not isScoped(item) then return false end
    local label = item:GetComponentString("ItemLabel")
    if label == nil then return false end
    local replacement = translate(label.Text)
    if replacement == nil or replacement == tostring(label.Text) then return false end
    label.Text = replacement
    TOTAL_PATCHED = TOTAL_PATCHED + 1
    return true
end

local function countUnresolved()
    local unresolved = 0
    local samples = {}
    local sampleHex = {}
    for _, item in pairs(Item.ItemList) do
        if isScoped(item) then
            local label = item:GetComponentString("ItemLabel")
            if label ~= nil then
                local raw = tostring(label.Text)
                local normalized = normalizeSource(raw)
                if normalized ~= "[CurrentBiomeName]" and string.find(normalized, "[A-Za-z][A-Za-z][A-Za-z][A-Za-z]") ~= nil then
                    unresolved = unresolved + 1
                    if #samples < 12 then
                        table.insert(samples, normalized)
                        table.insert(sampleHex, hexBytes(raw))
                    end
                end
            end
        end
    end
    print("[QYZ ADV CN] unresolved ItemLabel count=" .. tostring(unresolved))
    if #samples > 0 then
        print("[QYZ ADV CN] unresolved samples=" .. table.concat(samples, " || "))
        print("[QYZ ADV CN] unresolved hex=" .. table.concat(sampleHex, " || "))
    end
    return unresolved
end

local function patchAll(audit)
    local changed = 0
    for _, item in pairs(Item.ItemList) do
        if patchItem(item) then changed = changed + 1 end
    end
    print("[QYZ ADV CN] patched ItemLabel count=" .. tostring(changed) .. " cumulative=" .. tostring(TOTAL_PATCHED))
    if audit then countUnresolved() end
end

print("[QYZ ADV CN] runtime support loaded")
Hook.Add("roundStart", "qyz.adv.cn.roundstart", function()
    -- Beacon labels can be created and then rewritten by signal components during round startup.
    -- Use bounded startup sweeps instead of a permanent polling loop.
    Timer.Wait(function() patchAll(false) end, 250)
    Timer.Wait(function() patchAll(false) end, 1500)
    Timer.Wait(function() patchAll(false) end, 4000)
    Timer.Wait(function() patchAll(false) end, 7000)
    Timer.Wait(function() patchAll(true) end, 10000)
end)
Hook.Add("item.created", "qyz.adv.cn.itemcreated", function(item)
    Timer.Wait(function() patchItem(item) end, 1)
end)
Hook.Add("signalReceived", "qyz.adv.cn.signal", function(signal, connection)
    if connection == nil or connection.Item == nil then return end
    if tostring(connection.Name) ~= "set_text" then return end
    Timer.Wait(function() patchItem(connection.Item) end, 1)
end)
