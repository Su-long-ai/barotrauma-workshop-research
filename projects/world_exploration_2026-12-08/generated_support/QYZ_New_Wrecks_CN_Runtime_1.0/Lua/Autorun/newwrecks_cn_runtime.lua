local LABELS = {
    ["Orca2_WreckedM"] = {
        ["Ballast Level"] = "压载水位"
    },
    ["Typhon2_Wrecked2"] = {
        ["ERROR!"] = "错误！"
    },
    ["Berilia_Wrecked2"] = {
        ["error"] = "错误",
        ["dialogbleeding"] = "出血"
    },
    ["50L1-TUD3_Wrecked"] = {
        ["Battery"] = "电池",
        ["Reactor"] = "反应堆",
        ["Discharge Coil"] = "放电线圈",
        ["Made By: Kaileris"] = "制作：Kaileris",
        ["follow the clown"] = "跟随小丑"
    },
    ["Camel_Wrecked2"] = {
        ["Toggle signal in"] = "切换信号输入",
        [">There's been reports of a..."] = ">有报告称这里有……"
    },
    ["Orca_Wrecked1.1"] = {
        ["ERROR"] = "错误"
    },
    ["Remora_WreckedM"] = {
        ["lights"] = "灯光"
    },
    ["Luoti-S_Wrecked"] = {
        ["BLINK"] = "闪烁",
        ["EXTERIOR LIGHTS"] = "外部照明",
        ["OFF"] = "关闭"
    },
    ["Azimuth_Wrecked2"] = {
        ["NOBODY IS COMING TO SAVE US"] = "没人会来救我们",
        ["atleast they wont maul me alive..."] = "至少他们不会把活着的我撕碎……"
    },
    ["R-29_Wrecked2"] = {
        ["showlighting"] = "显示照明",
        ["dialogcombatretreating"] = "撤退中"
    },
    ["Structure_Wrecked"] = {
        ["Welcome to s---"] = "欢迎来到这鬼地方——"
    },
    ["Typhon_Wrecked1.1"] = {
        ["ERROR!"] = "错误！"
    },
    ["Dugong_Wrecked1.1"] = {
        ["HANDLE WITH CARE"] = "小心轻放",
        ["EXPLOSIVES"] = "爆炸物"
    },
    ["Winterhalter_Wrecked"] = {
        ["error"] = "错误"
    },
    ["Typhon_Wrecked1.2"] = {
        ["ERROR!"] = "错误！"
    }
}

local function patchLabels()
    local changed = 0
    for _, item in pairs(Item.ItemList) do
        local sub = item.Submarine
        if sub ~= nil and sub.Info ~= nil then
            local byText = LABELS[tostring(sub.Info.Name)]
            if byText ~= nil then
                local label = item:GetComponentString("ItemLabel")
                if label ~= nil then
                    local replacement = byText[tostring(label.Text)]
                    if replacement ~= nil then
                        label.Text = replacement
                        changed = changed + 1
                    end
                end
            end
        end
    end
    print("[QYZ New Wrecks CN] patched ItemLabel count=" .. tostring(changed))
end

print("[QYZ New Wrecks CN] runtime support loaded")
Hook.Add("roundStart", "qyz.newwrecks.cn.roundstart", patchLabels)
