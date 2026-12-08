using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using Barotrauma.LuaCs;
using Barotrauma.LuaCs.Events;
using HarmonyLib;

namespace QYZ.InGameCharacterCustomizerCN;

public sealed class Plugin : IAssemblyPlugin, IEventPluginPreInitialize,
    IEvent<IEventPluginPreInitialize>, IEvent,
    IEventPluginInitialize, IEvent<IEventPluginInitialize>,
    IEventPluginLoadCompleted, IEvent<IEventPluginLoadCompleted>
{
    private Harmony? harmony;
    public IEventService? EventService { get; set; }
    public static string LastInitStatus { get; private set; } = "not-run";
    public static bool LastButtonRowMatched { get; private set; }
    public static bool LastWindowMatched { get; private set; }
    public static bool LastCustomColorButtonMatched { get; private set; }
    public static bool LastColorPickerMatched { get; private set; }

    private static readonly Dictionary<string, string> ButtonRowText = new(StringComparer.Ordinal)
    {
        ["Customize"] = "自定义",
        ["Customize character"] = "自定义角色"
    };

    private static readonly Dictionary<string, string> WindowText = new(StringComparer.Ordinal)
    {
        ["Customize Character"] = "角色外观自定义",
        ["Name"] = "名称",
        ["Trait"] = "性格特质",
        ["Save"] = "保存",
        ["Revert"] = "还原"
    };

    private static readonly Dictionary<string, string> CustomColorButtonText = new(StringComparer.Ordinal)
    {
        ["Custom"] = "自定义颜色",
        ["Open color picker"] = "打开颜色选择器"
    };

    private static readonly Dictionary<string, string> ColorPickerText = new(StringComparer.Ordinal)
    {
        ["Current"] = "当前",
        ["New"] = "新颜色",
        ["RGB / Hex"] = "RGB / 十六进制",
        ["#RRGGBB or [R],[G],[B]"] = "#RRGGBB 或 [R],[G],[B]",
        ["Color slots — left: load, right: store"] = "颜色槽位：左键读取，右键保存",
        ["Left click: use color (empty slot stores it). Right click: store current color."] =
            "左键：使用颜色（空槽位会保存当前颜色）。右键：保存当前颜色。",
        ["Apply"] = "应用",
        ["Cancel"] = "取消"
    };

    public void PreInitPatching()
    {
        harmony = new Harmony("local.qyz.ingamecharactercustomizer.cn");
        Type? client = AccessTools.TypeByName("InGameCharacterCustomizer.InGameCharacterCustomizerClient");
        Type? picker = AccessTools.TypeByName("InGameCharacterCustomizer.SimpleColorPicker");
        if (client == null || picker == null)
        {
            LastInitStatus = $"target type missing: client={client != null}; picker={picker != null}";
            harmony.UnpatchSelf();
            harmony = null;
            return;
        }

        MethodInfo? addButton = AccessTools.Method(client, "AddCustomizeButtonToRow");
        MethodInfo? openWindow = AccessTools.Method(client, "OpenCustomizationWindow");
        MethodInfo? addColorButton = AccessTools.Method(client, "EnsureCustomColorButtons");
        ConstructorInfo? colorPickerCtor = picker.GetConstructors(AccessTools.all)
            .FirstOrDefault(c => c.GetParameters().Length == 6);

        if (addButton == null || openWindow == null || addColorButton == null || colorPickerCtor == null)
        {
            LastInitStatus = $"target method missing: add={addButton != null}; window={openWindow != null}; colorButton={addColorButton != null}; pickerCtor={colorPickerCtor != null}";
            harmony.UnpatchSelf();
            harmony = null;
            return;
        }

        try
        {
            harmony.Patch(addButton, transpiler: new HarmonyMethod(typeof(Plugin), nameof(LocalizeButtonRow)));
            harmony.Patch(openWindow, transpiler: new HarmonyMethod(typeof(Plugin), nameof(LocalizeWindow)));
            harmony.Patch(addColorButton, transpiler: new HarmonyMethod(typeof(Plugin), nameof(LocalizeCustomColorButton)));
            harmony.Patch(colorPickerCtor, transpiler: new HarmonyMethod(typeof(Plugin), nameof(LocalizeColorPicker)));
            LastInitStatus = "installed";
        }
        catch (Exception ex)
        {
            LastInitStatus = "patch error: " + ex.Message;
            harmony.UnpatchSelf();
            harmony = null;
        }
    }

    private static IEnumerable<CodeInstruction> LocalizeButtonRow(IEnumerable<CodeInstruction> instructions)
    {
        var code = ReplaceLiterals(instructions, ButtonRowText, out bool matched);
        LastButtonRowMatched = matched;
        return code;
    }

    private static IEnumerable<CodeInstruction> LocalizeWindow(IEnumerable<CodeInstruction> instructions)
    {
        var code = ReplaceLiterals(instructions, WindowText, out bool matched);
        LastWindowMatched = matched;
        return code;
    }

    private static IEnumerable<CodeInstruction> LocalizeCustomColorButton(IEnumerable<CodeInstruction> instructions)
    {
        var code = ReplaceLiterals(instructions, CustomColorButtonText, out bool matched);
        LastCustomColorButtonMatched = matched;
        return code;
    }

    private static IEnumerable<CodeInstruction> LocalizeColorPicker(IEnumerable<CodeInstruction> instructions)
    {
        var code = ReplaceLiterals(instructions, ColorPickerText, out bool matched);
        LastColorPickerMatched = matched;
        return code;
    }

    private static IEnumerable<CodeInstruction> ReplaceLiterals(
        IEnumerable<CodeInstruction> instructions,
        IReadOnlyDictionary<string, string> translations,
        out bool matchedAll)
    {
        List<CodeInstruction> code = instructions.ToList();
        HashSet<string> matched = code
            .Where(i => i.opcode == OpCodes.Ldstr && i.operand is string text && translations.ContainsKey(text))
            .Select(i => (string)i.operand)
            .ToHashSet(StringComparer.Ordinal);

        // Fail closed per method: avoid a partially translated UI after upstream drift.
        matchedAll = matched.Count == translations.Count;
        if (!matchedAll) { return code; }

        foreach (CodeInstruction instruction in code)
        {
            if (instruction.opcode == OpCodes.Ldstr &&
                instruction.operand is string original &&
                translations.TryGetValue(original, out string? translated))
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
