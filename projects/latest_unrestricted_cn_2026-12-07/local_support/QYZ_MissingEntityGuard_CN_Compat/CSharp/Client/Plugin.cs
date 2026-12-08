using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using Barotrauma.LuaCs;
using Barotrauma.LuaCs.Events;
using HarmonyLib;

namespace QYZ.MissingEntityGuardCN;

public sealed class Plugin : IAssemblyPlugin, IEventPluginPreInitialize,
    IEvent<IEventPluginPreInitialize>, IEvent,
    IEventPluginInitialize, IEvent<IEventPluginInitialize>,
    IEventPluginLoadCompleted, IEvent<IEventPluginLoadCompleted>
{
    private Harmony? harmony;
    public IEventService? EventService { get; set; }

    private static readonly Dictionary<string, string> WarningText = new(StringComparer.Ordinal)
    {
        ["Missing Entity Guard"] = "缺失实体保护",
        ["A network entity/event failed to load.\n\n"] = "网络实体或事件加载失败。\n\n",
        ["Error: "] = "错误：",
        ["\nExpected id: "] = "\n预期 ID：",
        ["\nEvent id: "] = "\n事件 ID：",
        ["\nEntity id: "] = "\n实体 ID：",
        ["\n\nMissing Entity Guard skipped the broken event and let the vanilla event reader continue. The affected item or character may be missing, stale, naked, or otherwise desynced."] =
            "\n\n缺失实体保护已跳过损坏的网络事件并继续读取后续事件。受影响的物品或角色可能缺失、状态过期、装备异常或发生不同步。",
        ["open console"] = "打开控制台",
        ["i dont fucking care"] = "忽略"
    };

    public void PreInitPatching()
    {
        harmony = new Harmony("local.qyz.missingentityguard.cn");
        Type? targetType = AccessTools.TypeByName("MissingEntityGuard.Client.Plugin");
        MethodInfo? target = targetType == null ? null : AccessTools.Method(targetType, "ShowWarning");
        if (target != null)
        {
            harmony.Patch(target, transpiler: new HarmonyMethod(typeof(Plugin), nameof(LocalizeWarning)));
        }
    }

    private static IEnumerable<CodeInstruction> LocalizeWarning(IEnumerable<CodeInstruction> instructions)
    {
        List<CodeInstruction> code = instructions.ToList();
        int matched = code.Count(i => i.opcode == OpCodes.Ldstr &&
            i.operand is string text && WarningText.ContainsKey(text));

        // Fail closed on upstream drift: never leave a partially translated modal.
        if (matched != WarningText.Count) { return code; }

        foreach (CodeInstruction instruction in code)
        {
            if (instruction.opcode == OpCodes.Ldstr &&
                instruction.operand is string original &&
                WarningText.TryGetValue(original, out string? translated))
            {
                instruction.operand = translated;
            }
        }
        return code;
    }

    public void Initialize() { }
    public void OnLoadCompleted() { }

    public void Dispose()
    {
        harmony?.UnpatchSelf();
        harmony = null;
    }
}
