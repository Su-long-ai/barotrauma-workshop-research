using System;
using System.Globalization;
using System.IO;
using Barotrauma;
using Barotrauma.LuaCs;
using HarmonyLib;
using Microsoft.Xna.Framework;

namespace QyzClientLifecycleProbe
{
    public sealed class Probe : IAssemblyPlugin
    {
        private Harmony harmony;
        private static string eventsPath;
        private static string statusPath;
        private static DateTime startUtc;
        private static DateTime nextStatusUtc;
        private static bool initializedState;
        private static bool lastLoading;
        private static bool lastGenerating;
        private static bool lastClientStarted;
        private static bool lastRoundRunning;
        private static long frameCount;
        private static double frameMsSum;
        private static double frameMsMax;

        public void Initialize()
        {
            string root = Directory.GetCurrentDirectory();
            eventsPath = Path.Combine(root, "client_lifecycle_events.csv");
            statusPath = Path.Combine(root, "client_lifecycle_status.txt");
            startUtc = DateTime.UtcNow;
            if (!File.Exists(eventsPath))
            {
                File.WriteAllText(eventsPath,
                    "utc,event,elapsed_ms,loading_screen,level_generating,client_started,round_running,frame_ms\n");
            }
            harmony = new Harmony("qyz.clientlifecycleprobe.v1");
            var draw = AccessTools.Method(typeof(GameMain), "Draw", new[] { typeof(GameTime) });
            if (draw == null) { throw new MissingMethodException("GameMain.Draw(GameTime)"); }
            harmony.Patch(draw, postfix: new HarmonyMethod(typeof(Probe), nameof(AfterDraw)));
            WriteEvent("probe_loaded", 0.0);
        }

        public void OnLoadCompleted() { WriteEvent("plugin_load_completed", 0.0); }
        public void PreInitPatching() { }

        public void Dispose()
        {
            try { WriteEvent("probe_dispose", 0.0); } catch { }
            try { harmony?.UnpatchSelf(); } catch { }
        }

        public static void AfterDraw(GameTime __0)
        {
            DateTime now = DateTime.UtcNow;
            double frameMs = __0?.ElapsedGameTime.TotalMilliseconds ?? 0.0;
            frameCount++;
            frameMsSum += frameMs;
            if (frameMs > frameMsMax) { frameMsMax = frameMs; }

            bool loading = GameMain.Instance?.LoadingScreenOpen ?? false;
            bool generating = Level.Loaded?.Generating ?? false;
            bool clientStarted = GameMain.Client?.GameStarted ?? false;
            bool roundRunning = GameMain.GameSession?.IsRunning ?? false;

            if (!initializedState)
            {
                initializedState = true;
                lastLoading = loading;
                lastGenerating = generating;
                lastClientStarted = clientStarted;
                lastRoundRunning = roundRunning;
                WriteEvent("state_initial", frameMs);
            }
            else
            {
                if (loading != lastLoading) { WriteEvent(loading ? "loading_on" : "loading_off", frameMs); lastLoading = loading; }
                if (generating != lastGenerating) { WriteEvent(generating ? "generating_on" : "generating_off", frameMs); lastGenerating = generating; }
                if (clientStarted != lastClientStarted) { WriteEvent(clientStarted ? "client_started_on" : "client_started_off", frameMs); lastClientStarted = clientStarted; }
                if (roundRunning != lastRoundRunning) { WriteEvent(roundRunning ? "round_running_on" : "round_running_off", frameMs); lastRoundRunning = roundRunning; }
            }

            if (now >= nextStatusUtc)
            {
                nextStatusUtc = now.AddSeconds(1);
                WriteStatus(now, loading, generating, clientStarted, roundRunning);
            }
        }

        private static void WriteEvent(string name, double frameMs)
        {
            try
            {
                DateTime now = DateTime.UtcNow;
                bool loading = GameMain.Instance?.LoadingScreenOpen ?? false;
                bool generating = Level.Loaded?.Generating ?? false;
                bool clientStarted = GameMain.Client?.GameStarted ?? false;
                bool roundRunning = GameMain.GameSession?.IsRunning ?? false;
                string row = string.Join(",", new[]
                {
                    now.ToString("O"),
                    name,
                    (now - startUtc).TotalMilliseconds.ToString("F3", CultureInfo.InvariantCulture),
                    loading.ToString(),
                    generating.ToString(),
                    clientStarted.ToString(),
                    roundRunning.ToString(),
                    frameMs.ToString("F3", CultureInfo.InvariantCulture)
                });
                File.AppendAllText(eventsPath, row + Environment.NewLine);
            }
            catch { }
        }

        private static void WriteStatus(DateTime now, bool loading, bool generating, bool clientStarted, bool roundRunning)
        {
            try
            {
                var pc = GameMain.PerformanceCounter;
                double avgFrame = frameCount > 0 ? frameMsSum / frameCount : 0.0;
                string text =
                    "utc=" + now.ToString("O") + Environment.NewLine +
                    "elapsed_ms=" + (now - startUtc).TotalMilliseconds.ToString("F3", CultureInfo.InvariantCulture) + Environment.NewLine +
                    "loading_screen=" + loading + Environment.NewLine +
                    "level_generating=" + generating + Environment.NewLine +
                    "client_started=" + clientStarted + Environment.NewLine +
                    "round_running=" + roundRunning + Environment.NewLine +
                    "fps_avg=" + pc.AverageFramesPerSecond.ToString(CultureInfo.InvariantCulture) + Environment.NewLine +
                    "draw_ms=" + pc.GetAverageElapsedMillisecs("Draw").ToString(CultureInfo.InvariantCulture) + Environment.NewLine +
                    "update_ms=" + pc.GetAverageElapsedMillisecs("Update").ToString(CultureInfo.InvariantCulture) + Environment.NewLine +
                    "observed_frame_ms_mean=" + avgFrame.ToString("F3", CultureInfo.InvariantCulture) + Environment.NewLine +
                    "observed_frame_ms_max=" + frameMsMax.ToString("F3", CultureInfo.InvariantCulture) + Environment.NewLine +
                    "observed_frames=" + frameCount + Environment.NewLine;
                File.WriteAllText(statusPath, text);
            }
            catch { }
        }
    }
}
