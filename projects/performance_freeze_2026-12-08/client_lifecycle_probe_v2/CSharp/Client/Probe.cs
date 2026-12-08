using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime;
using System.Runtime.Loader;
using System.Threading;
using Barotrauma;
using Barotrauma.LuaCs;
using HarmonyLib;
using Microsoft.Xna.Framework;

namespace QyzClientLifecycleProbeV2
{
    public sealed class Probe : Barotrauma.LuaCs.IAssemblyPlugin
    {
        private Harmony harmony;
        private static string root;
        private static string metricsPath;
        private static string eventsPath;
        private static string statusPath;
        private static DateTime sessionStartUtc;
        private static DateTime windowStartUtc;
        private static DateTime nextPollUtc;
        private static int processId;
        private static string phase = "startup";

        private static readonly List<double> drawSamples = new List<double>(8192);
        private static readonly List<double> updateSamples = new List<double>(8192);
        private static readonly List<string> events = new List<string>(256);
        private static int discardNextDraw;
        private static int discardNextUpdate;

        private static bool stateInitialized;
        private static bool lastLoading;
        private static bool lastGenerating;
        private static bool lastClientStarted;
        private static bool lastRoundRunning;

        private static bool enhancedPresent;
        private static bool memoryManagerPresent;
        private static bool parallelLoaderPresent;
        private static bool hardeningPresent;

        public struct GenerationState
        {
            public long StartTicks;
            public long AllocatedBefore;
            public string Method;
            public string GcBefore;
        }

        public void Initialize()
        {
            root = Directory.GetCurrentDirectory();
            metricsPath = Path.Combine(root, "client_lifecycle_metrics_v2.csv");
            eventsPath = Path.Combine(root, "client_lifecycle_events_v2.csv");
            statusPath = Path.Combine(root, "client_lifecycle_status_v2.txt");
            sessionStartUtc = DateTime.UtcNow;
            windowStartUtc = sessionStartUtc;
            using (Process p = Process.GetCurrentProcess()) { processId = p.Id; }

            ResolveEnhanced();
            if (!File.Exists(metricsPath))
            {
                File.WriteAllText(metricsPath,
                    "utc,session_start_utc,process_id,phase,duration_s,draw_frames,draw_p50_ms,draw_p95_ms,draw_p99_ms,draw_max_ms,update_frames,update_p50_ms,update_p95_ms,update_p99_ms,update_max_ms,fps_avg,draw_counter_avg_ms,update_counter_avg_ms,gc_latency_mode,gc0,gc1,gc2,total_allocated_bytes,managed_heap_bytes,working_set_bytes,private_bytes,process_threads,threadpool_threads,pending_work_items,available_workers,available_io,alc_count,collectible_alc_count,enhanced_present,hardening_present,load_optimized,load_benchmarking,load_finalizing,active_load_depth,load_expiry_ms,memory_managing,memory_interval_ms,xml_cache_count,entity_cache_count,hash_cache_count,loading_screen,level_generating,client_started,round_running,screen" + Environment.NewLine);
            }
            if (!File.Exists(eventsPath))
            {
                File.WriteAllText(eventsPath,
                    "utc,session_start_utc,process_id,phase,event,elapsed_ms,frame_ms,method,gc_before,gc_after,exception_type" + Environment.NewLine);
            }

            harmony = new Harmony("qyz.clientlifecycleprobe.v2");
            MethodInfo draw = AccessTools.Method(typeof(GameMain), "Draw", new[] { typeof(GameTime) });
            MethodInfo update = AccessTools.Method(typeof(GameMain), "Update", new[] { typeof(GameTime) });
            if (draw == null) { throw new MissingMethodException("GameMain.Draw(GameTime)"); }
            if (update == null) { throw new MissingMethodException("GameMain.Update(GameTime)"); }

            harmony.Patch(draw, postfix: new HarmonyMethod(typeof(Probe), nameof(AfterDraw)));
            harmony.Patch(update, postfix: new HarmonyMethod(typeof(Probe), nameof(AfterUpdate)));

            int generationHooks = 0;
            var prefix = new HarmonyMethod(typeof(Probe), nameof(BeforeGenerate));
            var finalizer = new HarmonyMethod(typeof(Probe), nameof(AfterGenerate))
            {
                priority = Priority.Last,
                after = new[] { "qyz.enhancedloading.exceptioncleanup.v1" }
            };
            foreach (MethodInfo method in typeof(Level).GetMethods(BindingFlags.Public | BindingFlags.Static | BindingFlags.Instance))
            {
                if (method.Name == "Generate")
                {
                    harmony.Patch(method, prefix: prefix, finalizer: finalizer);
                    generationHooks++;
                }
            }
            if (generationHooks == 0) { throw new MissingMethodException("Level.Generate"); }

            AddEvent("probe_loaded", 0.0, "", GCSettings.LatencyMode.ToString(), GCSettings.LatencyMode.ToString(), "");
            WriteStatus("loaded");
        }

        public void OnLoadCompleted()
        {
            AddEvent("plugin_load_completed", 0.0, "", GCSettings.LatencyMode.ToString(), GCSettings.LatencyMode.ToString(), "");
        }

        public void PreInitPatching() { }

        public void Dispose()
        {
            try { FlushWindow("dispose"); } catch { }
            try { harmony?.UnpatchSelf(); } catch { }
            try { WriteStatus("disposed"); } catch { }
        }

        private static void ResolveEnhanced()
        {
            // Store only booleans. Never retain Type/Assembly/MethodInfo references
            // from Enhanced Loading, so this diagnostic cannot root its collectible ALC.
            enhancedPresent = FindType("FastLoadMod.LoadOptimizer") != null;
            memoryManagerPresent = FindType("FastLoadMod.MemoryManager") != null;
            parallelLoaderPresent = FindType("FastLoadMod.ParallelLoader") != null;
            hardeningPresent = FindType("QyzEnhancedLoadingExceptionHardening.Plugin") != null;
        }

        private static Type FindType(string fullName)
        {
            foreach (Assembly asm in AppDomain.CurrentDomain.GetAssemblies())
            {
                try
                {
                    Type t = asm.GetType(fullName, false);
                    if (t != null) { return t; }
                }
                catch { }
            }
            return null;
        }

        public static void AfterUpdate(GameTime __0)
        {
            double ms = __0?.ElapsedGameTime.TotalMilliseconds ?? 0.0;
            if (ms <= 0.0) { return; }
            if (discardNextUpdate > 0) { discardNextUpdate--; }
            else { updateSamples.Add(ms); }
        }

        public static void AfterDraw(GameTime __0)
        {
            DateTime now = DateTime.UtcNow;
            double ms = __0?.ElapsedGameTime.TotalMilliseconds ?? 0.0;
            if (ms > 0.0)
            {
                if (discardNextDraw > 0) { discardNextDraw--; }
                else { drawSamples.Add(ms); }
            }

            bool loading = GameMain.Instance?.LoadingScreenOpen ?? false;
            bool generating = Level.Loaded?.Generating ?? false;
            bool clientStarted = GameMain.Client?.GameStarted ?? false;
            bool roundRunning = GameMain.GameSession?.IsRunning ?? false;

            if (!stateInitialized)
            {
                stateInitialized = true;
                lastLoading = loading;
                lastGenerating = generating;
                lastClientStarted = clientStarted;
                lastRoundRunning = roundRunning;
                AddEvent("state_initial", ms, "", GCSettings.LatencyMode.ToString(), GCSettings.LatencyMode.ToString(), "");
            }
            else
            {
                if (loading != lastLoading) { AddEvent(loading ? "loading_on" : "loading_off", ms, "", GCSettings.LatencyMode.ToString(), GCSettings.LatencyMode.ToString(), ""); lastLoading = loading; }
                if (generating != lastGenerating) { AddEvent(generating ? "generating_on" : "generating_off", ms, "", GCSettings.LatencyMode.ToString(), GCSettings.LatencyMode.ToString(), ""); lastGenerating = generating; }
                if (clientStarted != lastClientStarted) { AddEvent(clientStarted ? "client_started_on" : "client_started_off", ms, "", GCSettings.LatencyMode.ToString(), GCSettings.LatencyMode.ToString(), ""); lastClientStarted = clientStarted; }
                if (roundRunning != lastRoundRunning) { AddEvent(roundRunning ? "round_running_on" : "round_running_off", ms, "", GCSettings.LatencyMode.ToString(), GCSettings.LatencyMode.ToString(), ""); lastRoundRunning = roundRunning; }
            }

            if (now >= nextPollUtc)
            {
                nextPollUtc = now.AddMilliseconds(200);
                PollCommands();
            }
        }

        public static void BeforeGenerate(MethodBase __originalMethod, out GenerationState __state)
        {
            ResolveEnhanced();
            __state = new GenerationState
            {
                StartTicks = Stopwatch.GetTimestamp(),
                AllocatedBefore = GC.GetTotalAllocatedBytes(false),
                Method = __originalMethod?.DeclaringType?.FullName + "." + (__originalMethod?.Name ?? "Generate"),
                GcBefore = GCSettings.LatencyMode.ToString()
            };
            AddEvent("level_generate_begin", 0.0, __state.Method, __state.GcBefore, __state.GcBefore, "");
        }

        public static Exception AfterGenerate(Exception __exception, GenerationState __state, MethodBase __originalMethod)
        {
            double elapsedMs = (Stopwatch.GetTimestamp() - __state.StartTicks) * 1000.0 / Stopwatch.Frequency;
            string after = GCSettings.LatencyMode.ToString();
            string exceptionType = __exception?.GetType().FullName ?? "";
            long allocated = Math.Max(0, GC.GetTotalAllocatedBytes(false) - __state.AllocatedBefore);
            AddEvent(
                __exception == null ? "level_generate_end" : "level_generate_exception",
                elapsedMs,
                __state.Method + "|allocated_bytes=" + allocated.ToString(CultureInfo.InvariantCulture),
                __state.GcBefore,
                after,
                exceptionType);
            return __exception;
        }

        private static void PollCommands()
        {
            string commandPath = Path.Combine(root, "client_lifecycle_commands_v2.txt");
            if (!File.Exists(commandPath)) { return; }
            string[] lines;
            try
            {
                lines = File.ReadAllLines(commandPath);
                File.Delete(commandPath);
            }
            catch { return; }

            foreach (string raw in lines)
            {
                string line = raw.Trim();
                if (line.Length == 0) { continue; }
                if (line.StartsWith("phase ", StringComparison.OrdinalIgnoreCase))
                {
                    FlushWindow("phase_change");
                    phase = line.Substring(6).Trim().Replace(',', '_');
                }
                else if (line.Equals("snapshot", StringComparison.OrdinalIgnoreCase))
                {
                    FlushWindow("snapshot");
                }
                else if (line.Equals("status", StringComparison.OrdinalIgnoreCase))
                {
                    WriteStatus("command");
                }
            }
            WriteStatus("command");
        }

        private static void FlushWindow(string reason)
        {
            ResolveEnhanced();
            DateTime now = DateTime.UtcNow;
            double seconds = Math.Max(0.001, (now - windowStartUtc).TotalSeconds);
            if (drawSamples.Count == 0 && updateSamples.Count == 0 && events.Count == 0)
            {
                windowStartUtc = now;
                return;
            }

            try
            {
                using (Process p = Process.GetCurrentProcess())
                {
                    int availableWorkers, availableIo;
                    ThreadPool.GetAvailableThreads(out availableWorkers, out availableIo);
                    AssemblyLoadContext[] contexts = AssemblyLoadContext.All.ToArray();
                    var pc = GameMain.PerformanceCounter;

                    string row = Csv(
                        now.ToString("O"),
                        sessionStartUtc.ToString("O"),
                        processId,
                        phase + ":" + reason,
                        seconds,
                        drawSamples.Count,
                        Percentile(drawSamples, 0.50),
                        Percentile(drawSamples, 0.95),
                        Percentile(drawSamples, 0.99),
                        Maximum(drawSamples),
                        updateSamples.Count,
                        Percentile(updateSamples, 0.50),
                        Percentile(updateSamples, 0.95),
                        Percentile(updateSamples, 0.99),
                        Maximum(updateSamples),
                        pc.AverageFramesPerSecond,
                        pc.GetAverageElapsedMillisecs("Draw"),
                        pc.GetAverageElapsedMillisecs("Update"),
                        GCSettings.LatencyMode,
                        GC.CollectionCount(0),
                        GC.CollectionCount(1),
                        GC.CollectionCount(2),
                        GC.GetTotalAllocatedBytes(false),
                        GC.GetTotalMemory(false),
                        p.WorkingSet64,
                        p.PrivateMemorySize64,
                        p.Threads.Count,
                        ThreadPool.ThreadCount,
                        ThreadPool.PendingWorkItemCount,
                        availableWorkers,
                        availableIo,
                        contexts.Length,
                        contexts.Count(c => c.IsCollectible),
                        enhancedPresent,
                        memoryManagerPresent,
                        parallelLoaderPresent,
                        hardeningPresent,
                        GetStatic("FastLoadMod.LoadOptimizer", "isOptimized"),
                        GetStatic("FastLoadMod.LoadOptimizer", "isBenchmarking"),
                        GetStatic("FastLoadMod.LoadOptimizer", "loadFinalizing"),
                        GetStatic("FastLoadMod.LoadOptimizer", "activeLoadDepth"),
                        GetExpiryMs(),
                        GetStatic("FastLoadMod.MemoryManager", "isManagingMemory"),
                        GetStatic("FastLoadMod.MemoryManager", "currentIntervalMs"),
                        GetCount(GetStatic("FastLoadMod.ParallelLoader", "XmlCache")),
                        GetCount(GetStatic("FastLoadMod.ParallelLoader", "EntityTypeCache")),
                        GetCount(GetStatic("FastLoadMod.ParallelLoader", "HashCache")),
                        GameMain.Instance?.LoadingScreenOpen ?? false,
                        Level.Loaded?.Generating ?? false,
                        GameMain.Client?.GameStarted ?? false,
                        GameMain.GameSession?.IsRunning ?? false,
                        Screen.Selected?.GetType().Name ?? "none");
                    File.AppendAllText(metricsPath, row + Environment.NewLine);
                }

                if (events.Count > 0)
                {
                    File.AppendAllText(eventsPath, string.Join(Environment.NewLine, events) + Environment.NewLine);
                }
            }
            catch (Exception ex)
            {
                WriteStatus("flush_error:" + ex.GetType().FullName);
            }

            drawSamples.Clear();
            updateSamples.Clear();
            events.Clear();
            windowStartUtc = now;
            if (!reason.Equals("dispose", StringComparison.OrdinalIgnoreCase))
            {
                discardNextDraw = 1;
                discardNextUpdate = 1;
            }
        }

        private static void AddEvent(string name, double frameMs, string method, string gcBefore, string gcAfter, string exceptionType)
        {
            try
            {
                events.Add(Csv(
                    DateTime.UtcNow.ToString("O"),
                    sessionStartUtc.ToString("O"),
                    processId,
                    phase,
                    name,
                    (DateTime.UtcNow - sessionStartUtc).TotalMilliseconds,
                    frameMs,
                    method,
                    gcBefore,
                    gcAfter,
                    exceptionType));
            }
            catch { }
        }

        private static object GetStatic(string typeName, string name)
        {
            Type type = FindType(typeName);
            if (type == null) { return "absent"; }
            const BindingFlags flags = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static;
            try
            {
                FieldInfo field = type.GetField(name, flags);
                if (field != null) { return field.GetValue(null) ?? "null"; }
                PropertyInfo property = type.GetProperty(name, flags);
                if (property != null) { return property.GetValue(null) ?? "null"; }
            }
            catch { }
            return "missing";
        }

        private static object GetExpiryMs()
        {
            object value = GetStatic("FastLoadMod.LoadOptimizer", "optimizationExpiryTime");
            if (value is DateTime dt)
            {
                return Math.Max(0.0, (dt - DateTime.UtcNow).TotalMilliseconds);
            }
            return value;
        }

        private static int GetCount(object value)
        {
            if (value == null || value is string) { return -1; }
            try
            {
                if (value is ICollection c) { return c.Count; }
                PropertyInfo count = value.GetType().GetProperty("Count", BindingFlags.Public | BindingFlags.Instance);
                if (count != null) { return Convert.ToInt32(count.GetValue(value), CultureInfo.InvariantCulture); }
            }
            catch { }
            return -1;
        }

        private static double Percentile(List<double> values, double p)
        {
            if (values == null || values.Count == 0) { return 0.0; }
            double[] sorted = values.OrderBy(x => x).ToArray();
            int index = (int)Math.Ceiling(p * sorted.Length) - 1;
            index = Math.Max(0, Math.Min(sorted.Length - 1, index));
            return sorted[index];
        }

        private static double Maximum(List<double> values)
        {
            if (values == null || values.Count == 0) { return 0.0; }
            double max = 0.0;
            for (int i = 0; i < values.Count; i++) { if (values[i] > max) { max = values[i]; } }
            return max;
        }

        private static string Csv(params object[] values)
        {
            return string.Join(",", values.Select(v =>
                Convert.ToString(v, CultureInfo.InvariantCulture)?.Replace(",", "_") ?? ""));
        }

        private static void WriteStatus(string reason)
        {
            ResolveEnhanced();
            try
            {
                using (Process p = Process.GetCurrentProcess())
                {
                    int availableWorkers, availableIo;
                    ThreadPool.GetAvailableThreads(out availableWorkers, out availableIo);
                    AssemblyLoadContext[] contexts = AssemblyLoadContext.All.ToArray();
                    string text =
                        "utc=" + DateTime.UtcNow.ToString("O") + Environment.NewLine +
                        "reason=" + reason + Environment.NewLine +
                        "phase=" + phase + Environment.NewLine +
                        "session_start_utc=" + sessionStartUtc.ToString("O") + Environment.NewLine +
                        "enhanced_present=" + enhancedPresent + Environment.NewLine +
                        "memory_manager_present=" + memoryManagerPresent + Environment.NewLine +
                        "parallel_loader_present=" + parallelLoaderPresent + Environment.NewLine +
                        "hardening_present=" + hardeningPresent + Environment.NewLine +
                        "gc_latency_mode=" + GCSettings.LatencyMode + Environment.NewLine +
                        "load_optimized=" + GetStatic("FastLoadMod.LoadOptimizer", "isOptimized") + Environment.NewLine +
                        "load_finalizing=" + GetStatic("FastLoadMod.LoadOptimizer", "loadFinalizing") + Environment.NewLine +
                        "active_load_depth=" + GetStatic("FastLoadMod.LoadOptimizer", "activeLoadDepth") + Environment.NewLine +
                        "memory_managing=" + GetStatic("FastLoadMod.MemoryManager", "isManagingMemory") + Environment.NewLine +
                        "xml_cache_count=" + GetCount(GetStatic("FastLoadMod.ParallelLoader", "XmlCache")) + Environment.NewLine +
                        "entity_cache_count=" + GetCount(GetStatic("FastLoadMod.ParallelLoader", "EntityTypeCache")) + Environment.NewLine +
                        "hash_cache_count=" + GetCount(GetStatic("FastLoadMod.ParallelLoader", "HashCache")) + Environment.NewLine +
                        "working_set_bytes=" + p.WorkingSet64 + Environment.NewLine +
                        "private_bytes=" + p.PrivateMemorySize64 + Environment.NewLine +
                        "process_threads=" + p.Threads.Count + Environment.NewLine +
                        "threadpool_threads=" + ThreadPool.ThreadCount + Environment.NewLine +
                        "pending_work_items=" + ThreadPool.PendingWorkItemCount + Environment.NewLine +
                        "available_workers=" + availableWorkers + Environment.NewLine +
                        "available_io=" + availableIo + Environment.NewLine +
                        "alc_count=" + contexts.Length + Environment.NewLine +
                        "collectible_alc_count=" + contexts.Count(c => c.IsCollectible) + Environment.NewLine;
                    File.WriteAllText(statusPath, text);
                }
            }
            catch { }
        }
    }
}
