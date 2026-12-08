using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using Barotrauma.LuaCs;
using HarmonyLib;

namespace QYZ.B0.BetterHealthAnnouncement
{
    // Leaf-only compatibility: no source files, preferences, config, UI, or saved
    // state are read or written. The original resolver still selects and returns
    // the value already present in the upstream package's dictionary.
    public sealed class AnnouncementLocalePlugin : IAssemblyPlugin
    {
        private const string PatchId = "qyz.b0.betterhealth.announcement-locale";
        private const string BetterHealthAssembly = "BetterHealthUI";
        private const string ResolverType = "BetterHealthUI.BetterHealthUIMod+AnnouncementManager";
        private static readonly Guid KnownWindowsModule = new Guid("905bd1e0-adb5-42f2-9fa3-e8065051b38d");
        private const string KnownWindowsResolverIl =
            "efe1706e82467a40796dbcb0a05f8467a4acba48e7400aaa34985293cdcae1ac";
        private readonly object stateLock = new object();
        private Harmony? harmony;
        private MethodInfo? appliedTarget;
        private bool subscribed;
        private bool disposed;

        public void PreInitPatching() => Start();
        public void Initialize() => Start();
        public void OnLoadCompleted() => Start();

        private void Start()
        {
            if (!RuntimeInformation.IsOSPlatform(OSPlatform.Windows)) { return; }
            lock (stateLock)
            {
                if (disposed) { return; }
                if (!subscribed)
                {
                    AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoaded;
                    subscribed = true;
                }
            }
            foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies()) { TryAttach(assembly); }
        }

        private void OnAssemblyLoaded(object? sender, AssemblyLoadEventArgs e) => TryAttach(e.LoadedAssembly);

        private void TryAttach(Assembly assembly)
        {
            if (assembly.IsDynamic || assembly.GetName().Name != BetterHealthAssembly) { return; }
            lock (stateLock)
            {
                if (disposed || appliedTarget != null) { return; }
                try
                {
                    var candidate = FindPinnedTarget(assembly);
                    if (candidate == null) { return; }
                    harmony ??= new Harmony(PatchId);
                    var prefix = typeof(AnnouncementLocalePlugin).GetMethod(nameof(SelectKnownAlias),
                        BindingFlags.Static | BindingFlags.NonPublic)!;
                    harmony.Patch(candidate, prefix: new HarmonyMethod(prefix));
                    appliedTarget = candidate;
                }
                catch (Exception)
                {
                    // Don't interfere with startup or other mods. OnLoadCompleted
                    // may retry if the other assembly was not ready during event.
                }
            }
        }

        private static MethodInfo? FindPinnedTarget(Assembly assembly)
        {
            if (assembly.ManifestModule.ModuleVersionId != KnownWindowsModule) { return null; }
            var type = assembly.GetType(ResolverType, false);
            var parameters = new[] { typeof(Dictionary<string, string>), typeof(string),
                typeof(string), typeof(string), typeof(string) };
            var method = type?.GetMethod("ResolveText", BindingFlags.Static | BindingFlags.NonPublic,
                binder: null, types: parameters, modifiers: null);
            if (method == null || method.ReturnType != typeof(string)) { return null; }
            var body = method.GetMethodBody()?.GetILAsByteArray();
            if (body == null || !string.Equals(Convert.ToHexString(SHA256.HashData(body)),
                KnownWindowsResolverIl, StringComparison.OrdinalIgnoreCase)) { return null; }
            var argNames = method.GetParameters().Select(x => x.Name);
            var expected = new[] { "map", "language", "fallbackLanguage", "defaultText", "idFallback" };
            return argNames.SequenceEqual(expected) ? method : null;
        }

        private static void SelectKnownAlias(Dictionary<string, string>? __0, ref string? __1)
        {
            if (__0 == null || !string.Equals(__1, "Simplified Chinese", StringComparison.OrdinalIgnoreCase))
            { return; }
            if (__0.TryGetValue(__1!, out var correct) && !string.IsNullOrWhiteSpace(correct))
            { return; }
            if (__0.TryGetValue("SimplifiedChinese", out var legacy) && !string.IsNullOrWhiteSpace(legacy))
            { __1 = "SimplifiedChinese"; }
        }

        public void Dispose()
        {
            lock (stateLock)
            {
                if (disposed) { return; }
                disposed = true;
                if (subscribed)
                {
                    AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoaded;
                    subscribed = false;
                }
                if (appliedTarget != null)
                {
                    harmony?.Unpatch(appliedTarget, HarmonyPatchType.Prefix, PatchId);
                    appliedTarget = null;
                }
            }
        }
    }
}
