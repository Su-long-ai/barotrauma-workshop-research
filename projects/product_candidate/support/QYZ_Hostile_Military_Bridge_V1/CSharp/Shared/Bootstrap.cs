using System;
using System.IO;
using System.Linq;
using System.Text;
using System.Runtime.CompilerServices;

public static class QyzEnhancedPiratesBootstrap
{
    private static readonly Encoding Utf8NoBom = new UTF8Encoding(false);

    [ModuleInitializer]
    public static void Initialize()
    {
        var ep = ContentPackageManager.EnabledPackages.All.FirstOrDefault(
            p => p.Name.StartsWith("Enhanced Pirates and Faction Bounty", StringComparison.OrdinalIgnoreCase));
        if (ep == null) throw new InvalidOperationException("QYZ Hostile Bridge: Enhanced Pirates package is not enabled.");

        var root = ep.Dir;
        if (string.IsNullOrWhiteSpace(root) || !Directory.Exists(root))
            throw new InvalidOperationException("QYZ Hostile Bridge: Enhanced Pirates directory is unavailable.");

        PatchBase11534(root);
        PatchCombinedStack(root);
        File.WriteAllText(Path.Combine(root, "QYZ_EP_BRIDGE_APPLIED_V1.txt"),
            "QYZ Hostile Military Bridge V1\nTarget=Barotrauma 1.15.34.1\n", Utf8NoBom);
        Console.WriteLine("[QYZ Hostile Bridge] Enhanced Pirates 1.15.34.1 compatibility applied before EP compilation.");
    }

    private static string Lines(params string[] xs) => string.Join("\n", xs) + "\n";

    private static int Count(string text, string token)
    {
        if (string.IsNullOrEmpty(token)) return 0;
        int n = 0, p = 0;
        while ((p = text.IndexOf(token, p, StringComparison.Ordinal)) >= 0) { n++; p += token.Length; }
        return n;
    }

    private static string Read(string path) =>
        File.ReadAllText(path, Encoding.UTF8).Replace("\r\n", "\n");

    private static void Write(string path, string text) =>
        File.WriteAllText(path, text, Utf8NoBom);

    private static void Patch(string root, string rel, string oldText, string newText, int expected)
    {
        var path = Path.Combine(root, rel.Replace('/', Path.DirectorySeparatorChar));
        if (!File.Exists(path)) throw new FileNotFoundException("QYZ Hostile Bridge missing target", path);
        var text = Read(path);
        var oldCount = Count(text, oldText);
        var newCount = Count(text, newText);
        if (oldCount == expected)
        {
            text = text.Replace(oldText, newText, StringComparison.Ordinal);
            Write(path, text);
            return;
        }
        if (oldCount == 0 && newCount >= expected) return;
        throw new InvalidOperationException($"QYZ Hostile Bridge source drift in {rel}: old={oldCount}, new={newCount}, expected={expected}");
    }

    private static void ReplaceAny(string root, string rel, string oldText, string newText, bool required)
    {
        var path = Path.Combine(root, rel.Replace('/', Path.DirectorySeparatorChar));
        if (!File.Exists(path)) throw new FileNotFoundException("QYZ Hostile Bridge missing target", path);
        var text = Read(path);
        var oldCount = Count(text, oldText);
        if (oldCount > 0)
        {
            Write(path, text.Replace(oldText, newText, StringComparison.Ordinal));
            return;
        }
        if (Count(text, newText) > 0 || !required) return;
        throw new InvalidOperationException($"QYZ Hostile Bridge source drift in {rel}: neither old nor new token found");
    }

    private static void PatchBase11534(string root)
    {
        Patch(root, "Lua/PirateAI/BlockadeMap.lua",
            "    Util.EnsureRegistered(\"Barotrauma.GUIStyle\")\n",
            "    if CLIENT then Util.EnsureRegistered(\"Barotrauma.GUIStyle\") end\n", 1);

        Patch(root, "Lua/PirateAI/BlockadeMap.lua",
            "    local guiStyleDesc = Util.EnsureRegistered(\"Barotrauma.GUIStyle\")\n",
            "    local guiStyleDesc = CLIENT and Util.EnsureRegistered(\"Barotrauma.GUIStyle\") or nil\n", 1);

        Patch(root, "Lua/PirateAI/BlockadeMap.lua",
            Lines(
                "    local styleOk, styleErr = pcall(function()",
                "        Hook.Patch(\"PirateAI.BlockadeMap.StyleSwap\", \"Barotrauma.GUIStyle\", \"GetComponentStyle\",",
                "            { \"System.String\" },",
                "            function(instance, ptable)",
                "                local name = ptable ~= nil and ptable[\"styleName\"] or nil",
                "                -- 2026-10-18：UI 每帧查询，先做零分配的字符串比较（原实现每次都 tostring）",
                "                if name == \"HuntingGrounds\" then",
                "                    -- 注意：GUIStyle 全局在 LuaCs 中为 nil，改用 GUI.GUIStyle（已验证可用的静态引用）",
                "                    local lockStyle = GUI.GUIStyle.GetComponentStyle(\"LockedLocationConnection\")",
                "                    if lockStyle ~= nil then",
                "                        ptable.PreventExecution = true",
                "                        return lockStyle",
                "                    end",
                "                end",
                "            end,",
                "            Hook.HookMethodType.Before)",
                "    end)",
                "    if styleOk then",
                "        Diagnostics.Info(\"[PirateAI][BlockadeMap] GetComponentStyle hook 注册成功（猎场图标→锁图标）\")",
                "    else",
                "        print(\"[PirateAI][BlockadeMap] GetComponentStyle hook 注册失败: \" .. tostring(styleErr))",
                "    end"),
            Lines(
                "    if CLIENT then",
                "        local styleOk, styleErr = pcall(function()",
                "            Hook.Patch(\"PirateAI.BlockadeMap.StyleSwap\", \"Barotrauma.GUIStyle\", \"GetComponentStyle\",",
                "                { \"System.String\" },",
                "                function(instance, ptable)",
                "                    local name = ptable ~= nil and ptable[\"styleName\"] or nil",
                "                    -- 2026-10-18：UI 每帧查询，先做零分配的字符串比较（原实现每次都 tostring）",
                "                    if name == \"HuntingGrounds\" then",
                "                        local lockStyle = GUI.GUIStyle.GetComponentStyle(\"LockedLocationConnection\")",
                "                        if lockStyle ~= nil then",
                "                            ptable.PreventExecution = true",
                "                            return lockStyle",
                "                        end",
                "                    end",
                "                end,",
                "                Hook.HookMethodType.Before)",
                "        end)",
                "        if styleOk then",
                "            Diagnostics.Info(\"[PirateAI][BlockadeMap] GetComponentStyle hook 注册成功（猎场图标→锁图标）\")",
                "        else",
                "            print(\"[PirateAI][BlockadeMap] GetComponentStyle hook 注册失败: \" .. tostring(styleErr))",
                "        end",
                "    end"), 1);

        Patch(root, "Lua/PirateAI/CrewInject.lua", "\"Barotrauma.PirateMission\"", "\"Barotrauma.SubmarineEncounterMission\"", 2);
        Patch(root, "Lua/PirateAI/CrewInject.lua", "\"InitPirates\"", "\"StartMissionSpecific\"", 1);
        Patch(root, "Lua/PirateAI/SaveRyan.lua", "\"Barotrauma.PirateMission\"", "\"Barotrauma.SubmarineEncounterMission\"", 1);
        Patch(root, "Lua/PirateAI/BlockadeMap.lua", "\"Barotrauma.PirateMission\"", "\"Barotrauma.SubmarineEncounterMission\"", 1);

        Patch(root, "CSharp/Server/PirateAiCore.cs",
            "if (info == null || !info.IsEnemySubmarine) { return false; }",
            "if (info == null || info.Type != SubmarineType.AIControlled) { return false; }", 1);

        Patch(root, "CSharp/Server/TurretPatches.cs",
            "Character user = __instance.ActiveUser;",
            "Character user = __instance.User;", 1);

        Patch(root, "Lua/PirateAI/RandomAppearance.lua",
            Lines(
                "    tryHook(\"PirateAI.RandomAppearance.InitPirates\",",
                "        \"Barotrauma.PirateMission\", \"InitPirates\", \"InitPirates\")"),
            Lines(
                "    -- 1.15.34.1: PirateMission became SubmarineEncounterMission and no longer exposes InitPirates.",
                "    -- StartMissionSpecific below is the mission-specific hook; Mission.Start remains the generic fallback."), 1);

        Patch(root, "Lua/PirateAI/RandomAppearance.lua",
            "Barotrauma.PirateMission", "Barotrauma.SubmarineEncounterMission", 2);
    }

    private static void PatchCombinedStack(string root)
    {
        Patch(root, "Lua/PirateAI/LoadItems.lua",
            Lines(
                "    activeLoadTypes.battery = LOAD_TYPES.battery",
                "    activeLoadTypes.oxygen = LOAD_TYPES.oxygen"),
            Lines(
                "    -- Collection compatibility: Kubek owns the two identical refiller-tag domains.",
                "    -- Leave activeLoadTypes empty so EP's two battery/oxygen hooks become no-ops.",
                "    -- Weapon-ammo restock below remains registered and active."), 1);

        Patch(root, "Lua/PirateAI/EnemyScaling.lua",
            Lines(
                "    if sub == nil or steering == nil or not isEnemySub(sub) then return end",
                "    local role, _, ti = classified(sub)"),
            Lines(
                "    if sub == nil or steering == nil or not isEnemySub(sub) then return end",
                "    -- Adaptive Europa's special Raider owns its lurk/approach/boarding/retreat navigation.",
                "    if AdaptiveEuropaRaiders and AdaptiveEuropaRaiders.Owns and AdaptiveEuropaRaiders.Owns(sub) then return end",
                "    local role, _, ti = classified(sub)"), 1);

        Patch(root, "Lua/PirateAI/EnemyScaling.lua",
            Lines(
                "    if not isEnemySub(sub) then return end",
                "    if retreating[sub] then return end"),
            Lines(
                "    if not isEnemySub(sub) then return end",
                "    -- Do not let EP's generic ram logic overwrite Adaptive's special Raider state machine.",
                "    if AdaptiveEuropaRaiders and AdaptiveEuropaRaiders.Owns and AdaptiveEuropaRaiders.Owns(sub) then return end",
                "    if retreating[sub] then return end"), 1);

        Patch(root, "Lua/PirateAI/ShipCommandTweaks.lua",
            "ptable[\"isEmergency\"]", "ptable[\"hostilesOnBoard\"]", 2);
        ReplaceAny(root, "Lua/PirateAI/ShipCommandTweaks.lua",
            "bool isEmergency", "bool hostilesOnBoard", true);
        ReplaceAny(root, "Lua/PirateAI/ShipCommandTweaks.lua",
            "isEmergency && StopDuringEmergency", "hostilesOnBoard && StopIfHostilesOnBoard", true);
        ReplaceAny(root, "Lua/PirateAI/ShipCommandTweaks.lua",
            "参数名已反射确认 = isEmergency", "参数名已反射确认 = hostilesOnBoard", false);
        Patch(root, "Lua/PirateAI/ShipCommandTweaks.lua",
            ".character", ".Commander", 5);

        Patch(root, "Lua/PirateAI/ShipCommandTweaks.lua",
            Lines(
                "Hook.Patch(\"PirateAI.ShipCommandTweaks.5\", \"Barotrauma.Character\", \"AddCurrentOrder\", nil,",
                "        function(instance, ptable)"),
            Lines(
                "Hook.Patch(\"PirateAI.ShipCommandTweaks.5\", \"Barotrauma.Character\", \"AddCurrentOrder\", nil,",
                "        function(instance, ptable)",
                "            if true then return end -- QYZ 1.15.34.1: disable global AddCurrentOrder priority rewrite"), 1);

        Patch(root, "Lua/PirateAI/ShipCommandTweaks.lua",
            Lines(
                "Hook.Patch(\"PirateAI.ShipCommandTweaks.6\", \"Barotrauma.Character\", \"SetOrder\", nil,",
                "        function(instance, ptable)"),
            Lines(
                "Hook.Patch(\"PirateAI.ShipCommandTweaks.6\", \"Barotrauma.Character\", \"SetOrder\", nil,",
                "        function(instance, ptable)",
                "            if true then return end -- QYZ 1.15.34.1: disable global SetOrder priority rewrite"), 1);
    }
}
