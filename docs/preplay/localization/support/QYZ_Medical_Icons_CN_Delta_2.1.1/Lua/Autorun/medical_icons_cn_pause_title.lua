-- QYZ Medical Icons CN Delta 2.1.1 runtime label bridge
-- Scope: only the Medical Icons pause-menu entry created by Workshop 3748775860.
-- No texture/settings/controller behavior is modified.

if not CLIENT then return end

local BUTTON_TAG = "MedicalIconsMenuButton"
local FALLBACK_TITLE = "医疗图标"
local hook_id = "qyz.medicalicons.cn.pause-title"

local text_manager = nil
local logged_title = nil

local function localized_title()
    if text_manager == nil then
        pcall(function()
            LuaUserData.RegisterType("Barotrauma.TextManager")
            text_manager = LuaUserData.CreateStatic("Barotrauma.TextManager")
        end)
    end
    if text_manager ~= nil then
        local ok, value = pcall(function()
            local localized = text_manager.Get("medicalicons.ui.title")
            if localized == nil then return nil end
            if localized.Value ~= nil then return tostring(localized.Value) end
            return tostring(localized)
        end)
        if ok and value ~= nil and value ~= "" then return value end
    end
    return FALLBACK_TITLE
end

local function patch_pause_entry()
    if GUI == nil or GUI.PauseMenu == nil then return false end
    local button = GUI.PauseMenu.FindChild(BUTTON_TAG, true)
    if button == nil then return false end
    local title = localized_title()
    if tostring(button.Text) ~= title then
        button.Text = title
    end
    if logged_title ~= title then
        print("[QYZ Medical Icons CN] pause-menu title=" .. title)
        logged_title = title
    end
    return true
end

local function schedule_patch()
    Timer.Wait(patch_pause_entry, 50)
    Timer.Wait(patch_pause_entry, 150)
end

Hook.Patch(
    hook_id,
    "Barotrauma.GUI",
    "TogglePauseMenu",
    {},
    function()
        if GUI ~= nil and GUI.PauseMenuOpen then schedule_patch() end
    end,
    Hook.HookMethodType.After
)

Hook.Add("roundStart", hook_id .. ".roundstart", function()
    Timer.Wait(function()
        if GUI ~= nil and GUI.PauseMenuOpen then schedule_patch() end
    end, 250)
end)

Timer.Wait(function()
    if GUI ~= nil and GUI.PauseMenuOpen then schedule_patch() end
end, 500)

print("[QYZ Medical Icons CN] pause-menu title bridge loaded")
