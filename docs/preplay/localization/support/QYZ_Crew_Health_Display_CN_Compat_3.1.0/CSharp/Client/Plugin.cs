using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using Barotrauma.LuaCs;
using Barotrauma.LuaCs.Events;
using HarmonyLib;

namespace QYZ.CrewHealthDisplayCN;

public sealed class Plugin : IAssemblyPlugin, IEventPluginPreInitialize,
    IEvent<IEventPluginPreInitialize>, IEvent,
    IEventPluginInitialize, IEvent<IEventPluginInitialize>,
    IEventPluginLoadCompleted, IEvent<IEventPluginLoadCompleted>
{
    private Harmony? harmony;
    public IEventService? EventService { get; set; }

    public static string LastInitStatus { get; private set; } = "not-run";
    public static int LastMatchedLiteralCount { get; private set; }
    public static int LastPatchedMethodCount { get; private set; }

    private static readonly Dictionary<string, string> Text = new(StringComparer.Ordinal)
    {
        ["Unknown"] = "未知",
        ["Crew Health"] = "船员健康",
        ["Editor Health"] = "编辑器健康",
        ["SET"] = "设置",
        ["No visible crew ("] = "无可见船员 (",
        [" crew)"] = " 名船员)",
        ["No drawable characters ("] = "无可绘制角色 (",
        [" characters)"] = " 个角色)",
        ["DOWN "] = "倒地 ",
        ["DISTANT"] = "远离",
        ["LOADING"] = "加载中",
        ["DEAD"] = "已死亡",
        ["Crew Health Display"] = "船员血量显示",
        ["Press Alt+U to show or hide the panel. Changes apply and save immediately."] =
            "按 Alt+U 显示或隐藏面板。更改会立即应用并保存。",
        ["SIZE"] = "大小",
        ["Scale ("] = "缩放 (",
        ["Panel scale multiplier"] = "面板缩放倍率",
        ["Opacity ("] = "透明度 (",
        ["Opacity of the panel background, text and health bars"] = "面板背景、文字和生命条的透明度",
        ["POSITION"] = "位置",
        ["X (0 left, 1 right)"] = "X（0 左，1 右）",
        ["Normalized horizontal panel position"] = "面板水平位置（归一化）",
        ["Y (0 top, 1 bottom)"] = "Y（0 上，1 下）",
        ["Normalized vertical panel position"] = "面板垂直位置（归一化）",
        ["Hide AI crew"] = "隐藏 AI 船员",
        ["Hide AI-controlled crew members."] = "隐藏由 AI 控制的船员。",
        ["Disabled in Character Editor debug mode."] = "在角色编辑器调试模式下禁用。",
        ["Hide dead crew"] = "隐藏死亡船员",
        ["Hide dead crew members and remembered death rows."] = "隐藏死亡船员及已记录的死亡条目。",
        ["Hide crew above threshold"] = "隐藏高于阈值的船员",
        ["Hide crew members whose health percent is above the threshold."] =
            "隐藏生命值百分比高于阈值的船员。",
        ["Always show self"] = "始终显示自己",
        ["Keep showing your own health even when healthy crew are hidden."] =
            "即使隐藏健康船员，也始终显示自己的生命值。",
        ["Healthy threshold (%)"] = "健康阈值（%）",
        ["Percent unit. 50 means 50% health."] = "百分比单位；50 表示 50% 生命值。",
        ["Reset"] = "重置",
        ["Close"] = "关闭",
        ["Crew Health Display Settings"] = "船员血量显示设置"
    };

    public void PreInitPatching() => TryInstall("PreInitPatching");

    public void Initialize() => TryInstall("Initialize");

    public void OnLoadCompleted() => TryInstall("OnLoadCompleted");

    private void TryInstall(string phase)
    {
        if (harmony != null)
        {
            LastInitStatus = $"installed; literals={LastMatchedLiteralCount}; methods={LastPatchedMethodCount}; phase={phase}; already=true";
            return;
        }

        LastMatchedLiteralCount = 0;
        LastPatchedMethodCount = 0;

        Assembly? root = AppDomain.CurrentDomain.GetAssemblies()
            .FirstOrDefault(a => string.Equals(a.GetName().Name, "CrewHealthDisplayClient", StringComparison.OrdinalIgnoreCase));

        if (root == null)
        {
            LastInitStatus = $"root assembly missing; phase={phase}; retry=true";
            return;
        }

        var methods = new List<MethodBase>();
        var matched = new HashSet<string>(StringComparer.Ordinal);

        try
        {
            foreach (Type type in root.GetTypes().Where(t =>
                         t.Namespace != null && t.Namespace.StartsWith("CrewHealthDisplayMod", StringComparison.Ordinal)))
            {
                foreach (MethodBase method in DeclaredBodies(type))
                {
                    List<CodeInstruction> code;
                    try { code = PatchProcessor.GetOriginalInstructions(method); }
                    catch { continue; }

                    bool touchesVisibleText = false;
                    foreach (CodeInstruction instruction in code)
                    {
                        if (instruction.opcode == OpCodes.Ldstr &&
                            instruction.operand is string literal &&
                            Text.ContainsKey(literal))
                        {
                            matched.Add(literal);
                            touchesVisibleText = true;
                        }
                    }
                    if (touchesVisibleText) methods.Add(method);
                }
            }
        }
        catch (Exception ex)
        {
            LastInitStatus = "preflight error: " + ex.Message;
            return;
        }

        LastMatchedLiteralCount = matched.Count;
        string[] missing = Text.Keys.Where(k => !matched.Contains(k)).OrderBy(k => k, StringComparer.Ordinal).ToArray();
        if (missing.Length != 0)
        {
            LastInitStatus = "literal drift; missing " + string.Join(" | ", missing);
            return;
        }

        harmony = new Harmony("local.qyz.crewhealthdisplay.cn");
        try
        {
            HarmonyMethod transpiler = new(typeof(Plugin), nameof(LocalizeVisibleText));
            foreach (MethodBase method in methods.Distinct())
            {
                harmony.Patch(method, transpiler: transpiler);
                LastPatchedMethodCount++;
            }
            LastInitStatus = $"installed; literals={LastMatchedLiteralCount}; methods={LastPatchedMethodCount}; phase={phase}; already=false";
        }
        catch (Exception ex)
        {
            LastInitStatus = "patch error: " + ex.Message;
            harmony.UnpatchAll(harmony.Id);
            harmony = null;
            LastPatchedMethodCount = 0;
        }
    }

    private static IEnumerable<MethodBase> DeclaredBodies(Type type)
    {
        foreach (MethodInfo method in type.GetMethods(AccessTools.all))
        {
            if (method.DeclaringType == type && !method.IsAbstract && method.GetMethodBody() != null)
                yield return method;
        }
        foreach (ConstructorInfo ctor in type.GetConstructors(AccessTools.all))
        {
            if (ctor.DeclaringType == type && ctor.GetMethodBody() != null)
                yield return ctor;
        }
    }

    private static IEnumerable<CodeInstruction> LocalizeVisibleText(IEnumerable<CodeInstruction> instructions)
    {
        foreach (CodeInstruction instruction in instructions)
        {
            if (instruction.opcode == OpCodes.Ldstr &&
                instruction.operand is string original &&
                Text.TryGetValue(original, out string? translated))
            {
                instruction.operand = translated;
            }
            yield return instruction;
        }
    }

    public void Dispose()
    {
        if (harmony != null) harmony.UnpatchAll(harmony.Id);
        harmony = null;
        LastPatchedMethodCount = 0;
    }
}
