using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using Barotrauma;
using Barotrauma.Plugins;
using Microsoft.Xna.Framework;

[assembly: AssemblyTitle("QuickBuyAll Hot Loader")]
[assembly: AssemblyProduct("QuickBuyAll")]
[assembly: AssemblyCompany("OpenAI")]
[assembly: AssemblyVersion("1.9.6.2")]
[assembly: AssemblyFileVersion("1.9.6.2")]
[assembly: AssemblyMetadata("Authors", "OpenAI")]
[assembly: AssemblyMetadata("GameVersion", "1.15.38.1")]

namespace QuickBuyAllHotLoaderMod
{
    public sealed class QuickBuyAllHotLoaderPlugin : IBarotraumaPlugin
    {
        private const string RuntimePluginInfoFileName = "PluginInfo.Runtime.xml";
        private const string RuntimeAssemblyName = "QuickBuyAll_Runtime";
        private const string ReloadCommand = "buyhotreload|buyreload";
        private const string StatusCommand = "buyhotstatus";
        private const string LegacyRequestRelativePath = "LocalMods\\QuickBuyAll\\hotreload.request";
        private const string LegacyStatusRelativePath = "LocalMods\\QuickBuyAll\\hotreload_status.txt";
        private const string TradeEpochRelativePath = "LocalMods\\QuickBuyAll\\station_trade_epoch.txt";
        private const string LegacyRuntimeRoundEndHookId = "QYZ.QuickBuyAll.RoundEndLedgerReset";
        private const string LoaderRoundEndHookId = "QYZ.QuickBuyAll.Loader.RoundEndTradeEpoch";

        private IDebugConsole console;
        private ISimpleHookService hooks;
        private float requestPollAccumulator;
        private ReloadSession reloadSession;
        private object luaCsHookObject;
        private Delegate luaCsRoundEndDelegate;

        private enum ReloadPhase
        {
            WaitingForOldRuntimeRelease,
            WaitingForFailedRuntimeRelease
        }

        private sealed class ReloadSession
        {
            public PluginInfoFile Runtime;
            public string ActivePath = "";
            public string NextPath = "";
            public string BackupPath = "";
            public string FromVersion = "";
            public string ToVersion = "";
            public bool HasNext;
            public ReloadPhase Phase;
            public DateTime PhaseStartedUtc;
            public string FailureReason = "";
        }

        private static readonly Type LoaderType =
            typeof(PluginServiceProvider).Assembly.GetType("Barotrauma.Plugins.PluginLoader", throwOnError: true);

        private static readonly MethodInfo UnloadPluginMethod =
            LoaderType.GetMethod("UnloadPlugin", BindingFlags.Static | BindingFlags.NonPublic);

        private static readonly MethodInfo TryLoadPluginMethod =
            LoaderType.GetMethod("TryLoadPlugin", BindingFlags.Static | BindingFlags.NonPublic);

        private static readonly MethodInfo FinalizePluginLoadMethod =
            LoaderType.GetMethod("FinalizePluginLoad", BindingFlags.Static | BindingFlags.Public);

        private static readonly MethodInfo PurgeCacheMethod =
            LoaderType.GetMethod("PurgeCache", BindingFlags.Static | BindingFlags.Public);

        private static readonly MethodInfo FindOwnPackageMethod =
            LoaderType.GetMethod(
                "TryFindContentPackageForAssembly",
                BindingFlags.Static | BindingFlags.NonPublic);

        private static readonly MethodInfo GetLoadedPluginsMethod =
            LoaderType.GetMethod(
                "get_LoadedPlugins",
                BindingFlags.Static | BindingFlags.NonPublic);

        private static readonly MethodInfo GetUnloadedPluginsMethod =
            LoaderType.GetMethod(
                "get_UnloadedPlugins",
                BindingFlags.Static | BindingFlags.NonPublic);

        private static readonly MethodInfo CheckUnloadedPluginsMethod =
            LoaderType.GetMethod(
                "CheckUnloadedPlugins",
                BindingFlags.Static | BindingFlags.NonPublic);

        public void Init()
        {
            console = PluginServiceProvider.GetService<IDebugConsole>();
            hooks = PluginServiceProvider.GetService<ISimpleHookService>();

            hooks.RegisterHook<PluginOnPreUpdateDelegate>(OnPreUpdate);

            // Runtime assemblies are collectible. A global LuaCs hook must never retain
            // a delegate owned by Runtime, otherwise hot-reload cannot collect its ALC.
            // Clean the legacy Runtime hook first, then let this permanent Loader own
            // roundEnd and expose only a file epoch to Runtime.
            TryRemoveLuaCsHook("roundEnd", LegacyRuntimeRoundEndHookId);
            TryRegisterRoundEndTradeEpochHook();

            console.RegisterCommand(
                ReloadCommand,
                "Hot-reloads the QuickBuyAll runtime. If QuickBuyAll_Runtime.next.dll exists, activates it atomically with automatic rollback on load failure.",
                CommandFlags.DoNotRelayToServer,
                _ => ReloadRuntime(useStagedNext: true, allowCurrentReloadWhenNoNext: true));
            console.RegisterCommand(
                StatusCommand,
                "Shows QuickBuyAll hot-loader/runtime status and staged next runtime version.",
                CommandFlags.DoNotRelayToServer,
                _ => ReportStatus());

            string ownRoot = GetOwnPackageRoot();
            if (!string.IsNullOrWhiteSpace(ownRoot))
            {
                Directory.CreateDirectory(ownRoot);
            }

            string recovery = RecoverInterruptedReplacement();
            WriteStatus(string.IsNullOrWhiteSpace(recovery)
                ? "loader-ready"
                : "loader-ready; " + recovery);
            if (!string.IsNullOrWhiteSpace(recovery))
            {
                console.AddWarning("QYZ hot-loader: " + recovery);
            }
            console.NewMessage(
                "Quick Buy All 1.9.5 hot-loader ready. Runtime can now be replaced without restarting the game.",
                Color.LightGreen);
        }

        public void OnContentLoaded() { }

        public void Dispose()
        {
            TryRemoveRoundEndTradeEpochHook();
            try { hooks?.DeregisterHook<PluginOnPreUpdateDelegate>(OnPreUpdate); } catch { }
            try { console?.DeregisterCommand(ReloadCommand); } catch { }
            try { console?.DeregisterCommand(StatusCommand); } catch { }
            WriteStatus("loader-disposed");
        }

        private static object TryGetLuaCsHookObject()
        {
            try
            {
                Type setupType = AppDomain.CurrentDomain.GetAssemblies()
                    .SelectMany(assembly =>
                    {
                        try { return assembly.GetTypes(); }
                        catch (ReflectionTypeLoadException ex)
                        {
                            return ex.Types.Where(type => type != null);
                        }
                        catch { return Array.Empty<Type>(); }
                    })
                    .FirstOrDefault(type =>
                        type != null &&
                        string.Equals(type.Name, "LuaCsSetup", StringComparison.Ordinal));
                if (setupType == null) { return null; }

                BindingFlags staticFlags =
                    BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
                object setup =
                    setupType.GetProperty("Instance", staticFlags)?.GetValue(null) ??
                    setupType.GetField("Instance", staticFlags)?.GetValue(null);
                if (setup == null) { return null; }

                BindingFlags instanceFlags =
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
                return
                    setup.GetType().GetProperty("Hook", instanceFlags)?.GetValue(setup) ??
                    setup.GetType().GetField("Hook", instanceFlags)?.GetValue(setup);
            }
            catch
            {
                return null;
            }
        }

        private static bool TryRemoveLuaCsHook(string eventName, string hookId)
        {
            try
            {
                object hook = TryGetLuaCsHookObject();
                if (hook == null) { return false; }

                BindingFlags flags =
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
                MethodInfo remove = hook.GetType()
                    .GetMethods(flags)
                    .FirstOrDefault(method =>
                    {
                        if (!string.Equals(method.Name, "Remove", StringComparison.Ordinal))
                        {
                            return false;
                        }

                        ParameterInfo[] p = method.GetParameters();
                        return p.Length == 2 &&
                               p[0].ParameterType == typeof(string) &&
                               p[1].ParameterType == typeof(string);
                    });
                if (remove == null) { return false; }

                remove.Invoke(hook, new object[] { eventName, hookId });
                return true;
            }
            catch
            {
                return false;
            }
        }

        private void TryRegisterRoundEndTradeEpochHook()
        {
            const string eventName = "roundEnd";

            try
            {
                object hook = TryGetLuaCsHookObject();
                if (hook == null) { return; }

                // Loader can be reinitialized during content/plugin lifecycle changes.
                // Remove our own previous registration before adding it again.
                TryRemoveLuaCsHook(eventName, LoaderRoundEndHookId);

                BindingFlags flags =
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
                MethodInfo add = hook.GetType()
                    .GetMethods(flags)
                    .FirstOrDefault(method =>
                    {
                        if (!string.Equals(method.Name, "Add", StringComparison.Ordinal))
                        {
                            return false;
                        }

                        ParameterInfo[] p = method.GetParameters();
                        return p.Length == 3 &&
                               p[0].ParameterType == typeof(string) &&
                               p[1].ParameterType == typeof(string) &&
                               typeof(Delegate).IsAssignableFrom(p[2].ParameterType);
                    });
                if (add == null) { return; }

                MethodInfo callback = GetType().GetMethod(
                    nameof(OnLuaCsRoundEndTradeEpoch),
                    BindingFlags.Instance | BindingFlags.NonPublic);
                if (callback == null) { return; }

                Delegate del = Delegate.CreateDelegate(
                    add.GetParameters()[2].ParameterType,
                    this,
                    callback,
                    throwOnBindFailure: false);
                if (del == null) { return; }

                add.Invoke(
                    hook,
                    new object[] { eventName, LoaderRoundEndHookId, del });
                luaCsHookObject = hook;
                luaCsRoundEndDelegate = del;

                EnsureTradeEpochFile();
            }
            catch (Exception ex)
            {
                console?.AddWarning(
                    "QYZ hot-loader: roundEnd trade-epoch hook unavailable: " +
                    ex.GetBaseException().Message);
            }
        }

        private object OnLuaCsRoundEndTradeEpoch(object[] args)
        {
            try
            {
                string path = Path.GetFullPath(TradeEpochRelativePath);
                Directory.CreateDirectory(Path.GetDirectoryName(path));
                string temp = path + ".tmp";
                File.WriteAllText(
                    temp,
                    DateTime.UtcNow.Ticks.ToString(
                        System.Globalization.CultureInfo.InvariantCulture));
                File.Move(temp, path, overwrite: true);
            }
            catch (Exception ex)
            {
                console?.AddWarning(
                    "QYZ hot-loader: failed to advance station trade epoch: " +
                    ex.GetBaseException().Message);
            }
            return null;
        }

        private static void EnsureTradeEpochFile()
        {
            try
            {
                string path = Path.GetFullPath(TradeEpochRelativePath);
                if (File.Exists(path)) { return; }
                Directory.CreateDirectory(Path.GetDirectoryName(path));
                File.WriteAllText(path, "0");
            }
            catch { }
        }

        private void TryRemoveRoundEndTradeEpochHook()
        {
            try
            {
                TryRemoveLuaCsHook("roundEnd", LoaderRoundEndHookId);
            }
            finally
            {
                luaCsHookObject = null;
                luaCsRoundEndDelegate = null;
            }
        }

        private void OnPreUpdate(float deltaTime)
        {
            if (reloadSession != null)
            {
                ContinueReloadSession();
                return;
            }

            requestPollAccumulator += Math.Max(0f, deltaTime);
            if (requestPollAccumulator < 0.50f) { return; }
            requestPollAccumulator = 0f;

            string requestPath = GetRequestPaths().FirstOrDefault(File.Exists);
            if (string.IsNullOrWhiteSpace(requestPath)) { return; }

            try { File.Delete(requestPath); } catch { }
            ReloadRuntime(useStagedNext: true, allowCurrentReloadWhenNoNext: false);
        }

        private void ReportStatus()
        {
            try
            {
                PluginInfoFile runtime = FindRuntimePluginInfo();
                if (runtime == null)
                {
                    console.AddWarning("QYZ hot-loader: runtime PluginInfo was not found.");
                    return;
                }

                string activePath = runtime.MainPluginInfo?.AssemblyPath?.FullPath ?? "";
                string nextPath = GetNextPath(activePath);
                string activeVersion = GetAssemblyVersion(activePath);
                string nextVersion = File.Exists(nextPath) ? GetAssemblyVersion(nextPath) : "none";
                bool loaded = IsPluginInfoLoaded(runtime);

                string msg =
                    $"QYZ hot-loader: runtimeLoaded={loaded}; active={activeVersion}; " +
                    $"next={nextVersion}; activePath={activePath}";
                console.NewMessage(msg, loaded ? Color.LightGreen : Color.Orange);
                WriteStatus(msg);
            }
            catch (Exception ex)
            {
                console?.ThrowError("QYZ hot-loader status failed.", ex);
            }
        }

        private void ReloadRuntime(bool useStagedNext, bool allowCurrentReloadWhenNoNext)
        {
            if (reloadSession != null) { return; }

            try
            {
                PluginInfoFile runtime = FindRuntimePluginInfo();
                if (runtime == null)
                {
                    throw new InvalidOperationException(
                        "Runtime PluginInfo was not found in enabled content packages.");
                }

                string activePath = runtime.MainPluginInfo?.AssemblyPath?.FullPath ?? "";
                if (string.IsNullOrWhiteSpace(activePath) || !File.Exists(activePath))
                {
                    throw new FileNotFoundException(
                        "Active QuickBuyAll runtime DLL was not found.",
                        activePath);
                }

                string nextPath = GetNextPath(activePath);
                string backupPath = GetBackupPath(activePath);
                bool hasNext = useStagedNext && File.Exists(nextPath);

                if (!hasNext && !allowCurrentReloadWhenNoNext)
                {
                    string noNext =
                        "QYZ hot-loader: request ignored because no QuickBuyAll_Runtime.next.dll is staged.";
                    console?.AddWarning(noNext);
                    WriteStatus(noNext);
                    return;
                }

                if (hasNext)
                {
                    ValidateRuntimeAssembly(nextPath);
                    File.Copy(activePath, backupPath, overwrite: true);
                }

                string fromVersion = GetAssemblyVersion(activePath);
                string toVersion = hasNext
                    ? GetAssemblyVersion(nextPath)
                    : fromVersion;

                if (hasNext)
                {
                    File.WriteAllText(
                        GetTransactionMarkerPath(activePath),
                        $"{DateTime.Now:O}{Environment.NewLine}{fromVersion} -> {toVersion}");
                }

                console?.NewMessage(
                    $"QYZ hot-loader: unloading runtime {fromVersion} -> {toVersion}...",
                    Color.LightGray);

                // 1.9.6.2 migration safety: remove any legacy Runtime-owned LuaCs
                // roundEnd delegate from outside the collectible context before unload.
                // This is deliberately idempotent and remains safe after all clients have
                // migrated to the Loader-owned epoch hook.
                TryRemoveLuaCsHook("roundEnd", LegacyRuntimeRoundEndHookId);

                InvokeUnload(runtime);
                PurgeAndCollect();

                reloadSession = new ReloadSession
                {
                    Runtime = runtime,
                    ActivePath = activePath,
                    NextPath = nextPath,
                    BackupPath = backupPath,
                    FromVersion = fromVersion,
                    ToVersion = toVersion,
                    HasNext = hasNext,
                    Phase = ReloadPhase.WaitingForOldRuntimeRelease,
                    PhaseStartedUtc = DateTime.UtcNow
                };

                WriteStatus(
                    $"QYZ hot-loader: runtime unloaded; waiting for old AssemblyLoadContext/file handle release " +
                    $"before {fromVersion} -> {toVersion}.");
            }
            catch (Exception ex)
            {
                string msg = "QYZ hot-loader failed to start reload: " +
                    ex.GetBaseException().Message;
                console?.ThrowError(msg, ex);
                WriteStatus(msg);
                reloadSession = null;
            }
        }

        private void ContinueReloadSession()
        {
            ReloadSession session = reloadSession;
            if (session == null) { return; }

            try
            {
                InvokeCheckUnloadedPlugins();
                PurgeAndCollect();

                bool stillUnloading =
                    IsPluginContextStillUnloading(session.Runtime);
                bool fileReleased =
                    CanOpenExclusive(session.ActivePath);

                if (stillUnloading || !fileReleased)
                {
                    double seconds =
                        (DateTime.UtcNow - session.PhaseStartedUtc).TotalSeconds;

                    if (seconds < 10.0)
                    {
                        return;
                    }

                    if (session.Phase == ReloadPhase.WaitingForOldRuntimeRelease)
                    {
                        // No file replacement has happened yet. Re-load the unchanged
                        // known-good runtime so a pathological unload delay does not leave
                        // logistics offline indefinitely.
                        string restoreResult = InvokeTryLoad(session.Runtime);
                        if (!string.Equals(
                            restoreResult,
                            "Success",
                            StringComparison.OrdinalIgnoreCase))
                        {
                            throw new InvalidOperationException(
                                $"old runtime release timed out and restore returned {restoreResult}");
                        }
                        InvokeFinalize(session.Runtime);

                        // The active file was never replaced. This is a completed
                        // fail-safe recovery, not an interrupted transaction. Clear
                        // only the marker; keep the staged next DLL for an explicit
                        // later retry.
                        if (session.HasNext)
                        {
                            try { File.Delete(GetTransactionMarkerPath(session.ActivePath)); } catch { }
                        }

                        string restored =
                            $"QYZ hot-loader: old runtime release timed out; kept current " +
                            $"{GetAssemblyVersion(session.ActivePath)} loaded. Staged next DLL was not activated and remains available for retry.";
                        console?.AddWarning(restored);
                        WriteStatus(restored);
                        reloadSession = null;
                        return;
                    }

                    throw new TimeoutException(
                        "failed replacement runtime did not release its file handle in 10 seconds; " +
                        "previous runtime remains preserved in .previous.dll");
                }

                if (session.Phase == ReloadPhase.WaitingForFailedRuntimeRelease)
                {
                    CompleteRollback(session);
                    return;
                }

                ActivateReplacement(session);
            }
            catch (Exception ex)
            {
                string msg =
                    "QYZ hot-loader CRITICAL: " +
                    ex.GetBaseException().Message;
                console?.ThrowError(msg, ex);
                WriteStatus(msg);
                reloadSession = null;
            }
        }

        private void ActivateReplacement(ReloadSession session)
        {
            try
            {
                if (session.HasNext)
                {
                    File.Copy(
                        session.NextPath,
                        session.ActivePath,
                        overwrite: true);
                }

                string loadResult = InvokeTryLoad(session.Runtime);
                if (!string.Equals(
                    loadResult,
                    "Success",
                    StringComparison.OrdinalIgnoreCase))
                {
                    throw new InvalidOperationException(
                        $"replacement TryLoadPlugin returned {loadResult}");
                }

                InvokeFinalize(session.Runtime);

                if (session.HasNext)
                {
                    try { File.Delete(session.NextPath); } catch { }
                    try { File.Delete(GetTransactionMarkerPath(session.ActivePath)); } catch { }
                }

                string success =
                    $"QYZ hot-loader: runtime hot-reload SUCCESS {session.FromVersion} -> " +
                    $"{GetAssemblyVersion(session.ActivePath)} at {DateTime.Now:O}; " +
                    $"oldContextCollected={!IsPluginContextStillUnloading(session.Runtime)}.";
                console?.NewMessage(success, Color.LightGreen);
                WriteStatus(success);
                reloadSession = null;
            }
            catch (Exception ex)
            {
                if (!session.HasNext ||
                    string.IsNullOrWhiteSpace(session.BackupPath) ||
                    !File.Exists(session.BackupPath))
                {
                    throw;
                }

                session.FailureReason =
                    ex.GetBaseException().Message;

                console?.AddWarning(
                    "QYZ hot-loader: replacement failed (" +
                    session.FailureReason +
                    "); waiting for failed runtime to release before rollback.");

                // TryLoadPlugin can fail after partially loading the replacement.
                // Dispose/unload is best-effort, then rollback occurs on a later frame.
                try { InvokeUnload(session.Runtime); } catch { }
                PurgeAndCollect();

                session.Phase =
                    ReloadPhase.WaitingForFailedRuntimeRelease;
                session.PhaseStartedUtc =
                    DateTime.UtcNow;

                WriteStatus(
                    "QYZ hot-loader: replacement failed; rollback pending file/context release.");
            }
        }

        private void CompleteRollback(ReloadSession session)
        {
            File.Copy(
                session.BackupPath,
                session.ActivePath,
                overwrite: true);

            string rollbackResult =
                InvokeTryLoad(session.Runtime);

            if (!string.Equals(
                rollbackResult,
                "Success",
                StringComparison.OrdinalIgnoreCase))
            {
                throw new InvalidOperationException(
                    $"rollback TryLoadPlugin returned {rollbackResult}; " +
                    $"replacement failure was: {session.FailureReason}");
            }

            InvokeFinalize(session.Runtime);

            if (session.HasNext)
            {
                try { File.Delete(session.NextPath); } catch { }
                try { File.Delete(GetTransactionMarkerPath(session.ActivePath)); } catch { }
            }

            string failure = string.IsNullOrWhiteSpace(session.FailureReason)
                ? "unknown"
                : session.FailureReason.Replace((char)13, ' ').Replace((char)10, ' ');
            string rollbackMsg =
                $"QYZ hot-loader: replacement failed but rollback SUCCESS; " +
                $"restored {GetAssemblyVersion(session.ActivePath)} at {DateTime.Now:O}; " +
                $"replacementFailure={failure}.";
            console?.NewMessage(rollbackMsg, Color.Orange);
            WriteStatus(rollbackMsg);
            reloadSession = null;
        }

        private static bool CanOpenExclusive(string path)
        {
            try
            {
                using (FileStream stream = File.Open(
                    path,
                    FileMode.Open,
                    FileAccess.ReadWrite,
                    FileShare.None))
                {
                    return true;
                }
            }
            catch
            {
                return false;
            }
        }

        private static void InvokeCheckUnloadedPlugins()
        {
            try
            {
                CheckUnloadedPluginsMethod?.Invoke(null, null);
            }
            catch { }
        }

        private static bool IsPluginContextStillUnloading(PluginInfoFile runtime)
        {
            if (runtime == null || GetUnloadedPluginsMethod == null) { return false; }

            try
            {
                object unloaded = GetUnloadedPluginsMethod.Invoke(null, null);
                if (!(unloaded is System.Collections.IEnumerable sequence)) { return false; }

                foreach (object entry in sequence)
                {
                    if (entry == null) { continue; }
                    Type type = entry.GetType();
                    FieldInfo infoField = type.GetField(
                        "PluginInfoFile",
                        BindingFlags.Instance | BindingFlags.Public);
                    if (!ReferenceEquals(infoField?.GetValue(entry), runtime)) { continue; }

                    PropertyInfo unloadingProperty = type.GetProperty(
                        "IsUnloading",
                        BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                    if (unloadingProperty?.GetValue(entry) is bool stillUnloading)
                    {
                        return stillUnloading;
                    }
                }
            }
            catch { }

            return false;
        }

        private static string GetOwnPackageRoot()
        {
            try
            {
                ContentPackage package = FindOwnPackageMethod?.Invoke(
                    null,
                    new object[] { Assembly.GetExecutingAssembly() }) as ContentPackage;
                return package?.Dir ?? "";
            }
            catch
            {
                return "";
            }
        }

        private static IEnumerable<string> GetRequestPaths()
        {
            string root = GetOwnPackageRoot();
            if (!string.IsNullOrWhiteSpace(root))
            {
                yield return Path.Combine(root, "hotreload.request");
            }

            string legacy = Path.GetFullPath(LegacyRequestRelativePath);
            if (string.IsNullOrWhiteSpace(root) ||
                !string.Equals(
                    Path.GetFullPath(Path.Combine(root, "hotreload.request")),
                    legacy,
                    StringComparison.OrdinalIgnoreCase))
            {
                yield return legacy;
            }
        }

        private static IEnumerable<string> GetStatusPaths()
        {
            string root = GetOwnPackageRoot();
            if (!string.IsNullOrWhiteSpace(root))
            {
                yield return Path.Combine(root, "hotreload_status.txt");
            }

            string legacy = Path.GetFullPath(LegacyStatusRelativePath);
            if (string.IsNullOrWhiteSpace(root) ||
                !string.Equals(
                    Path.GetFullPath(Path.Combine(root, "hotreload_status.txt")),
                    legacy,
                    StringComparison.OrdinalIgnoreCase))
            {
                yield return legacy;
            }
        }

        private static PluginInfoFile FindRuntimePluginInfo()
        {
            ContentPackage ownPackage = null;
            try
            {
                ownPackage = FindOwnPackageMethod?.Invoke(
                    null,
                    new object[] { Assembly.GetExecutingAssembly() }) as ContentPackage;
            }
            catch { }

            IEnumerable<ContentPackage> packages = ownPackage != null
                ? new[] { ownPackage }
                : ContentPackageManager.AllPackages;

            foreach (ContentPackage package in packages)
            {
                foreach (PluginInfoFile pluginInfo in package.Files.OfType<PluginInfoFile>())
                {
                    string path = pluginInfo.Path?.Value ?? pluginInfo.Path?.FullPath ?? "";
                    if (path.EndsWith(
                        RuntimePluginInfoFileName,
                        StringComparison.OrdinalIgnoreCase))
                    {
                        return pluginInfo;
                    }

                    string assemblyPath =
                        pluginInfo.MainPluginInfo?.AssemblyPath?.Value ?? "";
                    if (assemblyPath.IndexOf(
                        RuntimeAssemblyName,
                        StringComparison.OrdinalIgnoreCase) >= 0)
                    {
                        return pluginInfo;
                    }
                }
            }
            return null;
        }

        private static bool IsPluginInfoLoaded(PluginInfoFile pluginInfo)
        {
            try
            {
                object loaded = GetLoadedPluginsMethod?.Invoke(null, null);
                if (loaded is System.Collections.IEnumerable sequence)
                {
                    foreach (object entry in sequence)
                    {
                        if (entry == null) { continue; }
                        Type type = entry.GetType();
                        PropertyInfo infoProperty = type.GetProperty(
                            "Info",
                            BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                        FieldInfo infoField = type.GetField(
                            "Info",
                            BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                        object info = infoProperty?.GetValue(entry) ?? infoField?.GetValue(entry);
                        if (ReferenceEquals(info, pluginInfo))
                        {
                            return true;
                        }
                    }
                    return false;
                }
            }
            catch { }

            FieldInfo loadedField = typeof(PluginInfoFile).GetField(
                "isLoaded",
                BindingFlags.Instance | BindingFlags.NonPublic);
            return loadedField?.GetValue(pluginInfo) as bool? ?? false;
        }

        private static string GetNextPath(string activePath)
            => Path.Combine(
                Path.GetDirectoryName(activePath) ?? ".",
                RuntimeAssemblyName + ".next.dll");

        private static string GetBackupPath(string activePath)
            => Path.Combine(
                Path.GetDirectoryName(activePath) ?? ".",
                RuntimeAssemblyName + ".previous.dll");

        private static string GetTransactionMarkerPath(string activePath)
            => Path.Combine(
                Path.GetDirectoryName(activePath) ?? ".",
                RuntimeAssemblyName + ".transaction");

        private static string RecoverInterruptedReplacement()
        {
            try
            {
                PluginInfoFile runtime = FindRuntimePluginInfo();
                if (runtime == null) { return ""; }

                string activePath = runtime.MainPluginInfo?.AssemblyPath?.FullPath ?? "";
                if (string.IsNullOrWhiteSpace(activePath)) { return ""; }

                string markerPath = GetTransactionMarkerPath(activePath);
                if (!File.Exists(markerPath)) { return ""; }

                string backupPath = GetBackupPath(activePath);
                if (!File.Exists(backupPath))
                {
                    return "interrupted hot-reload marker found, but rollback backup is missing; active runtime left unchanged";
                }

                File.Copy(backupPath, activePath, overwrite: true);
                try { File.Delete(GetNextPath(activePath)); } catch { }
                try { File.Delete(markerPath); } catch { }

                return "recovered an interrupted hot-reload transaction by restoring " +
                    GetAssemblyVersion(activePath);
            }
            catch (Exception ex)
            {
                return "interrupted hot-reload recovery failed: " +
                    ex.GetBaseException().Message.Replace((char)13, ' ').Replace((char)10, ' ');
            }
        }

        private static string GetAssemblyVersion(string path)
        {
            if (string.IsNullOrWhiteSpace(path) || !File.Exists(path)) { return "missing"; }
            try
            {
                AssemblyName name = AssemblyName.GetAssemblyName(path);
                return $"{name.Name} {name.Version}";
            }
            catch (Exception ex)
            {
                return "invalid(" + ex.GetType().Name + ")";
            }
        }

        private static void ValidateRuntimeAssembly(string path)
        {
            AssemblyName name = AssemblyName.GetAssemblyName(path);
            if (!string.Equals(name.Name, RuntimeAssemblyName, StringComparison.Ordinal))
            {
                throw new InvalidDataException(
                    $"Staged assembly must be named {RuntimeAssemblyName}; got {name.Name}.");
            }
        }

        private static void InvokeUnload(PluginInfoFile runtime)
        {
            if (UnloadPluginMethod == null)
            {
                throw new MissingMethodException("PluginLoader.UnloadPlugin");
            }
            UnloadPluginMethod.Invoke(null, new object[] { runtime });
        }

        private static string InvokeTryLoad(PluginInfoFile runtime)
        {
            if (TryLoadPluginMethod == null)
            {
                throw new MissingMethodException("PluginLoader.TryLoadPlugin");
            }
            object result = TryLoadPluginMethod.Invoke(null, new object[] { runtime });
            return result?.ToString() ?? "null";
        }

        private static void InvokeFinalize(PluginInfoFile runtime)
        {
            if (FinalizePluginLoadMethod == null)
            {
                throw new MissingMethodException("PluginLoader.FinalizePluginLoad");
            }
            FinalizePluginLoadMethod.Invoke(null, new object[] { runtime });
        }

        private static void PurgeAndCollect()
        {
            try { PurgeCacheMethod?.Invoke(null, null); } catch { }
            GC.Collect();
            GC.WaitForPendingFinalizers();
            GC.Collect();
        }

        private static void WriteStatus(string message)
        {
            string payload =
                DateTime.Now.ToString("O") + Environment.NewLine + message;

            foreach (string path in GetStatusPaths().Distinct(StringComparer.OrdinalIgnoreCase))
            {
                try
                {
                    Directory.CreateDirectory(Path.GetDirectoryName(path) ?? ".");
                    File.WriteAllText(path, payload);
                }
                catch { }
            }
        }
    }
}



