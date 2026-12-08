-- 海盗AI增强 - 入口脚本
-- 2026-10-18：加入 ModConfig.xml 后，LuaCs 可能同时走「清单登记」与「Autorun 扫描」两条路径。
-- 这里做一次性保护，避免 Main.Initialize() 重复执行导致 Hook.Patch 重复注册。
if PirateAI_ModInitialized then return end
PirateAI_ModInitialized = true

require("PirateAI.Main").Initialize()
