using System;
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
    public sealed class Probe : IAssemblyPlugin
    {
        private Harmony harmony;
        private static string root;
        private static string commandsPath;
        private static string statusPath;
        private static string metricsPath;
        private static DateTime nextPollUtc;
        private static DateTime nextSampleUtc;
        private static string phase = "startup";
        private static PropertyInfo cullingEnabled;
        private static Type shadowPlugin;

        public void Initialize()
        {
            root = Directory.GetCurrentDirectory();
            commandsPath = Path.Combine(root, "shadowprobe_commands.txt");
            statusPath = Path.Combine(root, "shadowprobe_status.txt");
            metricsPath = Path.Combine(root, "shadowprobe_metrics.csv");
            ResolveShadow();
            harmony = new Harmony("qyz.shadowclientprobe.v1");
            var draw = AccessTools.Method(typeof(GameMain), "Draw", new[] { typeof(GameTime) });
            if (draw == null) { throw new MissingMethodException("GameMain.Draw(GameTime)"); }
            harmony.Patch(draw, postfix: new HarmonyMethod(typeof(Probe), nameof(AfterDraw)));
            if (!File.Exists(metricsPath))
            {
                File.WriteAllText(metricsPath,
                    "utc,phase,culling_enabled,fps_avg,fps_current,draw_ms,update_ms,shadow_culling_ms,screen,round_running\n");
            }
            DebugConsole.NewMessage("[QYZShadowProbe] client probe loaded");
        }

        public void OnLoadCompleted() { }
        public void PreInitPatching() { }

        public void Dispose()
        {
            try { harmony?.UnpatchSelf(); } catch { }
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
            cullingEnabled = shadowPlugin?.GetProperty(
                "CullingEnabled",
                BindingFlags.Public | BindingFlags.Static);
        }

        private static bool? GetCulling()
        {
            if (cullingEnabled == null) { ResolveShadow(); }
            try { return cullingEnabled == null ? (bool?)null : (bool)cullingEnabled.GetValue(null); }
            catch { return null; }
        }

        private static bool SetCulling(bool value)
        {
            if (cullingEnabled == null) { ResolveShadow(); }
            if (cullingEnabled == null || !cullingEnabled.CanWrite) { return false; }
            try
            {
                cullingEnabled.SetValue(null, value);
                if (!value)
                {
                    // Use the mod's own local command path for its state-clear side effect.
                    // Only issue the command when reflection shows it is still enabled.
                    bool? now = GetCulling();
                    if (now == true) { DebugConsole.ExecuteCommand("shadowcullingtoggle"); }
                    else
                    {
                        // CullingEnabled setter itself is authoritative. The source's command
                        // additionally clears state, so invoke TryClearAll reflectively when available.
                        var clear = shadowPlugin?.GetMethod("TryClearAll",
                            BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
                        clear?.Invoke(null, null);
                    }
                }
                return GetCulling() == value;
            }
            catch { return false; }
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
                    phase = "shadow_on";
                    SetCulling(true);
                }
                else if (line.Equals("disable", StringComparison.OrdinalIgnoreCase))
                {
                    phase = "shadow_off";
                    SetCulling(false);
                }
                else if (line.StartsWith("phase ", StringComparison.OrdinalIgnoreCase))
                {
                    phase = line.Substring(6).Trim().Replace(',', '_');
                }
                else if (line.Equals("status", StringComparison.OrdinalIgnoreCase))
                {
                    WriteStatus("command");
                }
            }
            WriteStatus("command");
        }

        public static void AfterDraw()
        {
            DateTime now = DateTime.UtcNow;
            if (now >= nextPollUtc)
            {
                nextPollUtc = now.AddMilliseconds(250);
                PollCommands();
            }
            if (now < nextSampleUtc) { return; }
            nextSampleUtc = now.AddSeconds(1);

            var pc = GameMain.PerformanceCounter;
            bool? enabled = GetCulling();
            string screen = Screen.Selected?.GetType().Name ?? "none";
            bool round = GameMain.GameSession?.IsRunning ?? false;

            string Row(params object[] values) =>
                string.Join(",", values.Select(v => Convert.ToString(v, CultureInfo.InvariantCulture)?.Replace(",", "_") ?? ""));

            try
            {
                File.AppendAllText(metricsPath, Row(
                    now.ToString("O"),
                    phase,
                    enabled.HasValue ? enabled.Value.ToString() : "unknown",
                    pc.AverageFramesPerSecond,
                    pc.CurrentFramesPerSecond,
                    pc.GetAverageElapsedMillisecs("Draw"),
                    pc.GetAverageElapsedMillisecs("Update"),
                    pc.GetAverageElapsedMillisecs("Draw:ShadowCulling"),
                    screen,
                    round) + Environment.NewLine);
            }
            catch { }
            WriteStatus("sample");
        }

        private static void WriteStatus(string reason)
        {
            try
            {
                var pc = GameMain.PerformanceCounter;
                bool? enabled = GetCulling();
                string text =
                    "utc=" + DateTime.UtcNow.ToString("O") + Environment.NewLine +
                    "reason=" + reason + Environment.NewLine +
                    "phase=" + phase + Environment.NewLine +
                    "culling_enabled=" + (enabled.HasValue ? enabled.Value.ToString() : "unknown") + Environment.NewLine +
                    "fps_avg=" + pc.AverageFramesPerSecond.ToString(CultureInfo.InvariantCulture) + Environment.NewLine +
                    "draw_ms=" + pc.GetAverageElapsedMillisecs("Draw").ToString(CultureInfo.InvariantCulture) + Environment.NewLine +
                    "update_ms=" + pc.GetAverageElapsedMillisecs("Update").ToString(CultureInfo.InvariantCulture) + Environment.NewLine +
                    "shadow_culling_ms=" + pc.GetAverageElapsedMillisecs("Draw:ShadowCulling").ToString(CultureInfo.InvariantCulture) + Environment.NewLine +
                    "round_running=" + (GameMain.GameSession?.IsRunning ?? false) + Environment.NewLine;
                File.WriteAllText(statusPath, text);
            }
            catch { }
        }
    }
}
