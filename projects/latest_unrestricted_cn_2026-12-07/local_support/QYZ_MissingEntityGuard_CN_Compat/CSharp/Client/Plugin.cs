using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using Barotrauma;
using Barotrauma.LuaCs;
using Barotrauma.LuaCs.Events;
using Barotrauma.Networking;
using HarmonyLib;

namespace QYZ.MissingEntityGuardCN;

public sealed class Plugin : IAssemblyPlugin, IEventPluginPreInitialize,
    IEvent<IEventPluginPreInitialize>, IEvent,
    IEventPluginInitialize, IEvent<IEventPluginInitialize>,
    IEventPluginLoadCompleted, IEvent<IEventPluginLoadCompleted>,
    IEventUpdate, IEvent<IEventUpdate>
{
    private Harmony? harmony;
    public static string LastInitStatus { get; private set; } = "not-run";
    public static bool LastReadTranspilePatched { get; private set; }
    public IEventService? EventService { get; set; }

    private static bool updateSubscribed;
    private static DateTime lastWarningTime = DateTime.MinValue;
    private static bool warningModalShown;
    private static bool queuedWarning;
    private static string queuedError = "";
    private static ushort queuedExpectedId;
    private static ushort queuedEventId;
    private static ushort queuedEntityId;

    private static Type? FindType(string simpleName, string fullName)
    {
        return AccessTools.TypeByName(fullName) ?? AccessTools.TypeByName(simpleName);
    }

    public void PreInitPatching()
    {
        // If the original client plugin is loadable, let it own the fail-soft patches
        // and only localize its warning. On 1.15.34.1 the old binary's interface
        // reference is stale, so the compatibility implementation below is used.
        Type? legacy = null;
        try { legacy = AccessTools.TypeByName("MissingEntityGuard.Client.Plugin"); }
        catch { }

        harmony = new Harmony("local.qyz.missingentityguard.client");
        if (legacy != null)
        {
            MethodInfo? showWarning = AccessTools.Method(legacy, "ShowWarning");
            if (showWarning != null)
            {
                harmony.Patch(showWarning, transpiler: new HarmonyMethod(typeof(Plugin), nameof(LocalizeLegacyWarning)));
                LastInitStatus = "legacy-warning-localization";
                return;
            }
        }

        Type? gameClient = FindType("GameClient", "Barotrauma.Networking.GameClient");
        Type? entityManager = FindType("ClientEntityEventManager", "Barotrauma.Networking.ClientEntityEventManager");
        MethodInfo? reportError = gameClient?.GetMethods(AccessTools.all).FirstOrDefault(m =>
        {
            if (m.Name != "ReportError") return false;
            var p = m.GetParameters();
            return p.Length == 4 && p[0].ParameterType.Name == "ClientNetError" &&
                   p[1].ParameterType == typeof(ushort) && p[2].ParameterType == typeof(ushort) &&
                   p[3].ParameterType == typeof(ushort);
        });
        MethodInfo? readEvents = entityManager?.GetMethods(AccessTools.all).FirstOrDefault(m =>
        {
            if (m.Name != "Read") return false;
            var p = m.GetParameters();
            return p.Length == 3 && p[0].ParameterType.Name == "ServerNetSegment" &&
                   p[1].ParameterType.Name == "IReadMessage" && p[2].ParameterType == typeof(float);
        });

        if (reportError == null || readEvents == null)
        {
            LastInitStatus = $"targets missing: reportError={reportError != null}; readEvents={readEvents != null}";
            harmony.UnpatchSelf();
            harmony = null;
            return;
        }

        try
        {
            harmony.Patch(reportError, prefix: new HarmonyMethod(typeof(Plugin), nameof(ShowReportErrorWarning)));
            harmony.Patch(readEvents, transpiler: new HarmonyMethod(typeof(Plugin), nameof(TranspileReadEntityEvents)));
            LastInitStatus = "installed";
        }
        catch (Exception ex)
        {
            LastInitStatus = "patch error: " + ex;
            harmony.UnpatchSelf();
            harmony = null;
        }
    }

    public void Initialize()
    {
        try
        {
            IEventService? service = EventService;
            if (service != null) service.Subscribe<IEventUpdate>(this);
            updateSubscribed = EventService != null;
        }
        catch { updateSubscribed = false; }
    }

    public void OnLoadCompleted() { }

    public void OnUpdate(double deltaTime)
    {
        if (!queuedWarning) return;
        queuedWarning = false;
        try { ShowWarning(queuedError, queuedExpectedId, queuedEventId, queuedEntityId); }
        catch { }
    }

    public void Dispose()
    {
        if (updateSubscribed)
        {
            try { EventService?.Unsubscribe<IEventUpdate>(this); }
            catch { }
        }
        updateSubscribed = false;
        harmony?.UnpatchSelf();
        harmony = null;
    }

    private static bool IsMissingEntityEventError(object? error)
    {
        if (error == null) return false;
        int value;
        try { value = Convert.ToInt32(error); }
        catch { return false; }
        return value == 0 || value == 1;
    }

    private static bool ShowReportErrorWarning(object __instance, object error,
        ushort expectedId, ushort eventId, ushort entityId)
    {
        if (IsMissingEntityEventError(error))
        {
            object? manager = null;
            try
            {
                manager = AccessTools.Property(__instance.GetType(), "EntityEventManager")?.GetValue(__instance)
                    ?? AccessTools.Field(__instance.GetType(), "EntityEventManager")?.GetValue(__instance);
            }
            catch { }
            QueueWarning(error.ToString() ?? "缺失实体事件", expectedId, eventId, entityId);
            SetLastReceivedId(manager, eventId);
        }
        return true;
    }

    private static IEnumerable<CodeInstruction> TranspileReadEntityEvents(
        IEnumerable<CodeInstruction> instructions, ILGenerator generator)
    {
        List<CodeInstruction> code = new(instructions);
        LastReadTranspilePatched = false;
        Type? gameClient = FindType("GameClient", "Barotrauma.Networking.GameClient");
        MethodInfo? reportError = gameClient?.GetMethods(AccessTools.all).FirstOrDefault(m =>
        {
            if (m.Name != "ReportError") return false;
            var p = m.GetParameters();
            return p.Length == 4 && p[0].ParameterType.Name == "ClientNetError";
        });
        MethodInfo? markMissing = AccessTools.Method(typeof(Plugin), nameof(MarkMissingEntityAndContinue));
        bool patched = false;

        for (int i = 0; i < code.Count; i++)
        {
            if (!patched && reportError != null && markMissing != null && i >= 2 &&
                i + 3 < code.Count && CodeInstructionExtensions.Calls(code[i], reportError) &&
                IsLoadZero(code[i + 1]) && code[i + 2].opcode == OpCodes.Ret)
            {
                Label continueLabel = generator.DefineLabel();
                code[i + 3].labels.Add(continueLabel);
                yield return code[i];
                yield return new CodeInstruction(OpCodes.Ldarg_0);
                yield return new CodeInstruction(code[i - 2].opcode, code[i - 2].operand);
                yield return new CodeInstruction(code[i - 1].opcode, code[i - 1].operand);
                yield return new CodeInstruction(OpCodes.Call, markMissing);
                yield return new CodeInstruction(OpCodes.Br, continueLabel);
                i += 2;
                patched = true;
            }
            else
            {
                yield return code[i];
            }
        }
        LastReadTranspilePatched = patched;
    }

    private static bool IsLoadZero(CodeInstruction instruction)
    {
        if (instruction.opcode == OpCodes.Ldc_I4_0) return true;
        return instruction.opcode == OpCodes.Ldc_I4_S &&
               instruction.operand is sbyte value && value == 0;
    }

    private static void MarkMissingEntityAndContinue(object manager, ushort eventId, ushort entityId)
    {
        SetLastReceivedId(manager, eventId);
        QueueWarning("缺失实体事件", 0, eventId, entityId);
    }

    private static void SetLastReceivedId(object? manager, ushort value)
    {
        if (manager == null) return;
        try
        {
            FieldInfo? field = AccessTools.Field(manager.GetType(), "lastReceivedID");
            field?.SetValue(manager, value);
        }
        catch { }
    }

    private static void QueueWarning(string error, ushort expectedId, ushort eventId, ushort entityId)
    {
        if (warningModalShown) return;
        queuedError = error;
        queuedExpectedId = expectedId;
        queuedEventId = eventId;
        queuedEntityId = entityId;
        queuedWarning = true;
        if (!updateSubscribed) TryShowWarning(error, expectedId, eventId, entityId);
    }

    private static void TryShowWarning(string error, ushort expectedId, ushort eventId, ushort entityId)
    {
        try { ShowWarning(error, expectedId, eventId, entityId); }
        catch { }
    }

    private static void ShowWarning(string error, ushort expectedId, ushort eventId, ushort entityId)
    {
        if (warningModalShown) return;
        DateTime now = DateTime.UtcNow;
        if ((now - lastWarningTime).TotalSeconds < 5.0) return;
        lastWarningTime = now;

        string text =
            "网络实体或事件加载失败。\n\n" +
            $"错误：{error}\n" +
            $"预期 ID：{expectedId}\n" +
            $"事件 ID：{eventId}\n" +
            $"实体 ID：{entityId}\n\n" +
            "缺失实体保护已跳过损坏的网络事件并继续读取后续事件。受影响的物品或角色可能缺失、状态过期、装备异常或发生不同步。";

        RichString title = "缺失实体保护";
        RichString body = text;
        LocalizedString[] buttons = new LocalizedString[2] { "打开控制台", "忽略" };
        GUIMessageBox box = new GUIMessageBox(title, body, buttons);

        warningModalShown = true;
        if (box.Buttons.Count > 0)
        {
            box.Buttons[0].OnClicked = (GUIButton _, object _) =>
            {
                try
                {
                    Type? consoleType = AccessTools.TypeByName("Barotrauma.DebugConsole");
                    AccessTools.Property(consoleType, "IsOpen")?.SetValue(null, true);
                }
                catch { }
                box.Close();
                return true;
            };
        }
        if (box.Buttons.Count > 1)
        {
            box.Buttons[1].OnClicked = (GUIButton _, object _) =>
            {
                box.Close();
                return true;
            };
        }
    }

    private static readonly Dictionary<string, string> LegacyWarningText = new(StringComparer.Ordinal)
    {
        ["Missing Entity Guard"] = "缺失实体保护",
        ["A network entity/event failed to load.\n\n"] = "网络实体或事件加载失败。\n\n",
        ["Error: "] = "错误：",
        ["Expected id: "] = "预期 ID：",
        ["Event id: "] = "事件 ID：",
        ["Entity id: "] = "实体 ID：",
        ["Missing Entity Guard skipped the broken event and let the vanilla event reader continue. The affected item or character may be missing, stale, naked, or otherwise desynced."] =
            "缺失实体保护已跳过损坏的网络事件并继续读取后续事件。受影响的物品或角色可能缺失、状态过期、装备异常或发生不同步。",
        ["open console"] = "打开控制台",
        ["i dont fucking care"] = "忽略"
    };

    private static IEnumerable<CodeInstruction> LocalizeLegacyWarning(IEnumerable<CodeInstruction> instructions)
    {
        List<CodeInstruction> code = instructions.ToList();
        int matched = code.Count(i => i.opcode == OpCodes.Ldstr &&
            i.operand is string text && LegacyWarningText.ContainsKey(text));
        if (matched != LegacyWarningText.Count) return code;
        foreach (CodeInstruction instruction in code)
        {
            if (instruction.opcode == OpCodes.Ldstr &&
                instruction.operand is string original &&
                LegacyWarningText.TryGetValue(original, out string? translated))
            {
                instruction.operand = translated;
            }
        }
        return code;
    }
}
