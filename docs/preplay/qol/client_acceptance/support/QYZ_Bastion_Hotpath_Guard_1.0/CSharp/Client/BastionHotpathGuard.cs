using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using System.Text.RegularExpressions;
using Barotrauma;
using HarmonyLib;

public sealed class QYZBastionHotpathGuard : IAssemblyPlugin
{
    sealed class SavedSet
    {
        public IDictionary Dictionary;
        public readonly List<DictionaryEntry> Entries = new();
    }

    Harmony harmony;
    static readonly List<SavedSet> saved = new();
    static bool stripped;
    static string lastMain = "";

    public void Initialize() { }
    public void PreInitPatching() { }

    public void OnLoadCompleted()
    {
        harmony = new Harmony("qyz.bastion.hotpath.guard.1");
        var gameScreen = AccessTools.TypeByName("Barotrauma.GameScreen");
        var update = AccessTools.Method(gameScreen, "Update");
        if (update != null)
            harmony.Patch(update, postfix: new HarmonyMethod(typeof(QYZBastionHotpathGuard), nameof(Poll)));
    }

    public void Dispose()
    {
        Restore();
        harmony?.UnpatchSelf();
    }

    static bool IsBastion(string name)
        => !string.IsNullOrEmpty(name) &&
           name.StartsWith("Bastion F ", StringComparison.Ordinal);

    static void Poll()
    {
        var main = Submarine.MainSub;
        if (main?.Info == null) return;

        string name = main.Info.Name?.ToString() ?? "";
        if (name == lastMain && (stripped || IsBastion(name))) return;
        lastMain = name;

        if (IsBastion(name))
        {
            if (stripped)
            {
                Restore();
                DebugConsole.NewMessage("[QYZ PerfGuard] Bastion main submarine detected: restored Bastion hotpath hooks.", Microsoft.Xna.Framework.Color.LightGreen);
            }
            return;
        }

        if (!stripped)
        {
            int n = Strip();
            DebugConsole.NewMessage($"[QYZ PerfGuard] Non-Bastion main submarine ({name}): suspended {n} Bastion hotpath Lua callback(s).",
                Microsoft.Xna.Framework.Color.LightGreen);
        }
    }

    static int Strip()
    {
        object service = GetService();
        if (service == null) return 0;

        int removed = 0;
        removed += SaveAndRemoveAll(service, "Barotrauma.SubmarineBody", "get_Borders", "Prefixes");
        removed += SaveAndRemoveAll(service, "Barotrauma.SubmarineBody", "get_VisibleBorders", "Prefixes");
        removed += SaveAndRemoveAll(service, "Barotrauma.SubmarineBody", "Update", "Postfixes");
        removed += SaveAndRemoveAll(service, "Barotrauma.Gap", "Update", "Prefixes");

        removed += SaveAndRemoveNamed(service, "Barotrauma.Camera", "UpdateTransform", "Prefixes",
            "bastion.67.tactical.liveCamera");
        removed += SaveAndRemoveNamed(service, "Barotrauma.Character", "ControlLocalPlayer", "Prefixes",
            "bastion.67.tactical.click");
        removed += SaveAndRemoveNamed(service, "Barotrauma.GameScreen", "AddToGUIUpdateList", "Postfixes",
            "bastion.67.tactical.display");

        stripped = removed > 0;
        return removed;
    }

    static Type FindPatcherType()
    {
        foreach (var a in AppDomain.CurrentDomain.GetAssemblies())
        {
            var t = a.GetType("Barotrauma.LuaCs.LuaPatcherService", false);
            if (t != null) return t;
        }
        return null;
    }
    static object GetService()
    {
        var t = FindPatcherType();
        return t?.GetField("instance", BindingFlags.Static | BindingFlags.NonPublic)?.GetValue(null);
    }

    static IDictionary FindPatchDictionary(object service, string typeName, string methodName, string dictName)
    {
        var targetType = AccessTools.TypeByName(typeName);
        if (targetType == null) return null;

        MethodBase method = methodName.StartsWith("get_", StringComparison.Ordinal)
            ? AccessTools.PropertyGetter(targetType, methodName.Substring(4))
            : AccessTools.Method(targetType, methodName);
        if (method == null) return null;

        var patcherType = FindPatcherType();
        if (patcherType == null) return null;
        var field = patcherType.GetField("registeredPatches",
            BindingFlags.Instance | BindingFlags.NonPublic);
        if (field?.GetValue(service) is not IDictionary registry) return null;

        foreach (DictionaryEntry kv in registry)
        {
            object key = kv.Key;
            var kt = key.GetType();
            int token = (int)kt.GetProperty("MetadataToken")!.GetValue(key);
            var module = (ModuleHandle)kt.GetProperty("ModuleHandle")!.GetValue(key);
            if (token != method.MetadataToken || !module.Equals(method.Module.ModuleHandle)) continue;

            object patchedMethod = kv.Value;
            var prop = patchedMethod.GetType().GetProperty(dictName,
                BindingFlags.Instance | BindingFlags.Public);
            return prop?.GetValue(patchedMethod) as IDictionary;
        }
        return null;
    }

    static int SaveAndRemoveAll(object service, string typeName, string methodName, string dictName)
    {
        var dict = FindPatchDictionary(service, typeName, methodName, dictName);
        if (dict == null || dict.Count == 0) return 0;

        var set = new SavedSet { Dictionary = dict };
        foreach (DictionaryEntry e in dict) set.Entries.Add(e);
        foreach (var e in set.Entries) dict.Remove(e.Key);
        saved.Add(set);
        return set.Entries.Count;
    }

    static string Normalize(string value)
        => Regex.Replace(value ?? "", @"[^\w\d]", "_");

    static int SaveAndRemoveNamed(object service, string typeName, string methodName,
                                  string dictName, string identifier)
    {
        var dict = FindPatchDictionary(service, typeName, methodName, dictName);
        if (dict == null || dict.Count == 0) return 0;

        string wanted = Normalize(identifier);
        var set = new SavedSet { Dictionary = dict };
        foreach (DictionaryEntry e in dict)
        {
            string key = e.Key?.ToString() ?? "";
            if (string.Equals(Normalize(key), wanted, StringComparison.OrdinalIgnoreCase))
                set.Entries.Add(e);
        }
        if (set.Entries.Count == 0) return 0;

        foreach (var e in set.Entries) dict.Remove(e.Key);
        saved.Add(set);
        return set.Entries.Count;
    }

    static void Restore()
    {
        foreach (var set in saved)
            foreach (var e in set.Entries)
                if (!set.Dictionary.Contains(e.Key))
                    set.Dictionary.Add(e.Key, e.Value);
        saved.Clear();
        stripped = false;
    }
}
