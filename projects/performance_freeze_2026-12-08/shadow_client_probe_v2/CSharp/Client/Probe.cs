using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using Barotrauma;
using Barotrauma.LuaCs;
using HarmonyLib;
using Microsoft.Xna.Framework;

namespace QyzShadowClientProbe
{
    public sealed class Probe : Barotrauma.LuaCs.IAssemblyPlugin
    {
        private Harmony harmony;
        private static string root;
        private static string commandsPath;
        private static string statusPath;
        private static string metricsPath;
        private static DateTime nextPollUtc;
        private static DateTime windowStartUtc;
        private static string phase = "startup";

        private static Type shadowPlugin;
        private static PropertyInfo cullingEnabled;
        private static MethodInfo cullingGate;
        private static bool probeDisableCulling;
        private static PropertyInfo sortedShadowIndices;
        private static PropertyInfo hullCandidates;
        private static FieldInfo entityCandidates;
        private static MethodInfo clearCullingState;

        private static readonly List<double> frameSamples = new List<double>(1024);
        private static readonly List<double> cullSamples = new List<double>(256);
        private static long cullCalls;
        private static int discardNextFrameSample;

        public void Initialize()
        {
            root = Directory.GetCurrentDirectory();
            commandsPath = Path.Combine(root, "shadowprobe_commands.txt");
            statusPath = Path.Combine(root, "shadowprobe_status_v2.txt");
            metricsPath = Path.Combine(root, "shadowprobe_metrics_v2.csv");

            ResolveShadow();
            if (shadowPlugin == null || cullingEnabled == null)
            {
                throw new InvalidOperationException("ShadowCulling.Plugin.CullingEnabled was not found");
            }
            if (GetSetting() != true)
            {
                throw new InvalidOperationException("Shadow Culling is already disabled in the user's settings; probe will not force it on");
            }
            cullingGate = AccessTools.Method(shadowPlugin, "IsCullingAllowed");
            if (cullingGate == null)
            {
                throw new MissingMethodException(shadowPlugin.FullName + ".IsCullingAllowed");
            }

            harmony = new Harmony("qyz.shadowclientprobe.v2");
            MethodInfo draw = AccessTools.Method(typeof(GameMain), "Draw", new[] { typeof(GameTime) });
            if (draw == null) { throw new MissingMethodException("GameMain.Draw(GameTime)"); }
            harmony.Patch(draw, postfix: new HarmonyMethod(typeof(Probe), nameof(AfterDraw)));

            MethodInfo cull = AccessTools.Method(shadowPlugin, "PerformEntityCulling");
            if (cull == null) { throw new MissingMethodException(shadowPlugin.FullName + ".PerformEntityCulling"); }
            harmony.Patch(
                cull,
                prefix: new HarmonyMethod(typeof(Probe), nameof(BeforeCull)),
                postfix: new HarmonyMethod(typeof(Probe), nameof(AfterCull)));
            harmony.Patch(
                cullingGate,
                prefix: new HarmonyMethod(typeof(Probe), nameof(OverrideCullingGate)));

            if (!File.Exists(metricsPath))
            {
                File.WriteAllText(metricsPath,
                    "utc,phase,window_seconds,effective_culling_enabled,culling_setting_enabled,frames,fps_avg,fps_current,frame_p50_ms,frame_p95_ms,frame_p99_ms,frame_max_ms,draw_counter_avg_ms,shadow_counter_avg_ms,cull_calls,cull_avg_ms,cull_p95_ms,cull_p99_ms,cull_max_ms,surviving_shadows,hull_candidates,entity_candidates,screen,round_running" + Environment.NewLine);
            }

            windowStartUtc = DateTime.UtcNow;
            WriteStatus("loaded");
        }

        public void OnLoadCompleted() { }
        public void PreInitPatching() { }

        public void Dispose()
        {
            try { FlushWindow("dispose"); } catch { }
            try { harmony?.UnpatchSelf(); } catch { }
            probeDisableCulling = false;
            try { WriteStatus("disposed"); } catch { }
        }

        private static void ResolveShadow()
        {
            shadowPlugin = AppDomain.CurrentDomain.GetAssemblies()
                .Select(a =>
                {
                    try { return a.GetType("ShadowCulling.Plugin", false); }
                    catch { return null; }
                })
                .FirstOrDefault(t => t != null);

            if (shadowPlugin == null) { return; }

            const BindingFlags flags = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static;
            cullingEnabled = shadowPlugin.GetProperty("CullingEnabled", flags);
            cullingGate = shadowPlugin.GetMethod("IsCullingAllowed", flags);
            sortedShadowIndices = shadowPlugin.GetProperty("SortedShadowIndices", flags);
            hullCandidates = shadowPlugin.GetProperty("HullsForCulling", flags);
            entityCandidates = shadowPlugin.GetField("entitiesForCulling", flags);
            clearCullingState = shadowPlugin.GetMethod("TryClearAll", flags);
        }

        private static bool? GetSetting()
        {
            if (cullingEnabled == null) { ResolveShadow(); }
            try { return cullingEnabled == null ? (bool?)null : (bool)cullingEnabled.GetValue(null); }
            catch { return null; }
        }

        private static bool? GetCulling()
        {
            bool? setting = GetSetting();
            return setting.HasValue ? setting.Value && !probeDisableCulling : (bool?)null;
        }

        private static bool SetCulling(bool value)
        {
            try
            {
                // Never write Shadow Culling's persistent BooleanSetting. The probe
                // temporarily overrides only IsCullingAllowed and restores it on Dispose.
                probeDisableCulling = !value;
                if (!value) { clearCullingState?.Invoke(null, null); }
                return GetCulling() == value;
            }
            catch (Exception ex)
            {
                WriteStatus("toggle_error:" + ex.GetType().Name);
                return false;
            }
        }

        public static bool OverrideCullingGate(ref bool __result)
        {
            if (probeDisableCulling)
            {
                __result = false;
                return false;
            }
            return true;
        }

        public static void BeforeCull(out long __state)
        {
            __state = Stopwatch.GetTimestamp();
        }

        public static void AfterCull(long __state)
        {
            double elapsedMs = (Stopwatch.GetTimestamp() - __state) * 1000.0 / Stopwatch.Frequency;
            cullSamples.Add(elapsedMs);
            cullCalls++;
        }

        public static void AfterDraw(GameTime __0)
        {
            DateTime now = DateTime.UtcNow;
            double frameMs = __0?.ElapsedGameTime.TotalMilliseconds ?? 0.0;
            if (frameMs > 0.0)
            {
                if (discardNextFrameSample > 0) { discardNextFrameSample--; }
                else { frameSamples.Add(frameMs); }
            }

            if (now >= nextPollUtc)
            {
                nextPollUtc = now.AddMilliseconds(200);
                PollCommands();
            }

        }

        private static void PollCommands()
        {
            if (!File.Exists(commandsPath)) { return; }
            string[] lines;
            try
            {
                lines = File.ReadAllLines(commandsPath);
                File.Delete(commandsPath);
            }
            catch { return; }

            foreach (string raw in lines)
            {
                string line = raw.Trim();
                if (line.Length == 0) { continue; }

                if (line.Equals("enable", StringComparison.OrdinalIgnoreCase))
                {
                    FlushWindow("before_enable");
                    SetCulling(true);
                }
                else if (line.Equals("disable", StringComparison.OrdinalIgnoreCase))
                {
                    FlushWindow("before_disable");
                    SetCulling(false);
                }
                else if (line.StartsWith("phase ", StringComparison.OrdinalIgnoreCase))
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
            DateTime now = DateTime.UtcNow;
            double seconds = Math.Max(0.001, (now - windowStartUtc).TotalSeconds);
            if (frameSamples.Count == 0 && cullSamples.Count == 0)
            {
                windowStartUtc = now;
                return;
            }

            try
            {
                var pc = GameMain.PerformanceCounter;
                bool? enabled = GetCulling();
                bool? setting = GetSetting();
                string screen = Screen.Selected?.GetType().Name ?? "none";
                bool round = GameMain.GameSession?.IsRunning ?? false;

                double frameP50 = Percentile(frameSamples, 0.50);
                double frameP95 = Percentile(frameSamples, 0.95);
                double frameP99 = Percentile(frameSamples, 0.99);
                double frameMax = Maximum(frameSamples);

                double cullAvg = cullSamples.Count == 0 ? 0.0 : cullSamples.Average();
                double cullP95 = Percentile(cullSamples, 0.95);
                double cullP99 = Percentile(cullSamples, 0.99);
                double cullMax = Maximum(cullSamples);

                string row = Csv(
                    now.ToString("O"),
                    phase + ":" + reason,
                    seconds,
                    enabled.HasValue ? enabled.Value.ToString() : "unknown",
                    setting.HasValue ? setting.Value.ToString() : "unknown",
                    frameSamples.Count,
                    pc.AverageFramesPerSecond,
                    pc.CurrentFramesPerSecond,
                    frameP50,
                    frameP95,
                    frameP99,
                    frameMax,
                    pc.GetAverageElapsedMillisecs("Draw"),
                    pc.GetAverageElapsedMillisecs("Draw:ShadowCulling"),
                    cullCalls,
                    cullAvg,
                    cullP95,
                    cullP99,
                    cullMax,
                    ReadCount(sortedShadowIndices),
                    ReadCount(hullCandidates),
                    ReadCount(entityCandidates),
                    screen,
                    round);

                File.AppendAllText(metricsPath, row + Environment.NewLine);
            }
            catch (Exception ex)
            {
                WriteStatus("flush_error:" + ex.GetType().Name);
            }

            frameSamples.Clear();
            cullSamples.Clear();
            cullCalls = 0;
            windowStartUtc = now;
            if (!reason.Equals("dispose", StringComparison.OrdinalIgnoreCase))
            {
                // The boundary flush/toggle runs in Draw's postfix. Exclude the
                // next frame delta so that file I/O/phase-control overhead cannot
                // contaminate the following arm's frame-time distribution.
                discardNextFrameSample = 1;
            }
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

        private static int ReadCount(MemberInfo member)
        {
            try
            {
                object value = null;
                if (member is PropertyInfo p) { value = p.GetValue(null); }
                else if (member is FieldInfo f) { value = f.GetValue(null); }
                if (value is ICollection c) { return c.Count; }
                if (value is IEnumerable e)
                {
                    int count = 0;
                    foreach (object ignored in e) { count++; }
                    return count;
                }
            }
            catch { }
            return -1;
        }

        private static string Csv(params object[] values)
        {
            return string.Join(",", values.Select(v =>
                Convert.ToString(v, CultureInfo.InvariantCulture)?.Replace(",", "_") ?? ""));
        }

        private static void WriteStatus(string reason)
        {
            try
            {
                var pc = GameMain.PerformanceCounter;
                bool? enabled = GetCulling();
                bool? setting = GetSetting();
                string text =
                    "utc=" + DateTime.UtcNow.ToString("O") + Environment.NewLine +
                    "reason=" + reason + Environment.NewLine +
                    "phase=" + phase + Environment.NewLine +
                    "effective_culling_enabled=" + (enabled.HasValue ? enabled.Value.ToString() : "unknown") + Environment.NewLine +
                    "culling_setting_enabled=" + (setting.HasValue ? setting.Value.ToString() : "unknown") + Environment.NewLine +
                    "probe_forced_disabled=" + probeDisableCulling + Environment.NewLine +
                    "shadow_plugin_found=" + (shadowPlugin != null) + Environment.NewLine +
                    "cull_method_found=" + (shadowPlugin != null && AccessTools.Method(shadowPlugin, "PerformEntityCulling") != null) + Environment.NewLine +
                    "fps_avg=" + pc.AverageFramesPerSecond.ToString(CultureInfo.InvariantCulture) + Environment.NewLine +
                    "draw_ms=" + pc.GetAverageElapsedMillisecs("Draw").ToString(CultureInfo.InvariantCulture) + Environment.NewLine +
                    "shadow_counter_avg_ms=" + pc.GetAverageElapsedMillisecs("Draw:ShadowCulling").ToString(CultureInfo.InvariantCulture) + Environment.NewLine +
                    "surviving_shadows=" + ReadCount(sortedShadowIndices) + Environment.NewLine +
                    "hull_candidates=" + ReadCount(hullCandidates) + Environment.NewLine +
                    "entity_candidates=" + ReadCount(entityCandidates) + Environment.NewLine +
                    "round_running=" + (GameMain.GameSession?.IsRunning ?? false) + Environment.NewLine;
                File.WriteAllText(statusPath, text);
            }
            catch { }
        }
    }
}
