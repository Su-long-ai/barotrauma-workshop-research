using System;
using System.Reflection;
using System.Runtime;
using Barotrauma;
using HarmonyLib;

namespace QyzEnhancedHardeningFaultProbe
{
    public sealed class Plugin : IAssemblyPlugin
    {
        private Harmony harmony;
        private static GCLatencyMode beforeMode;
        private static bool captured;
        private static bool injected;

        public void PreInitPatching() { }

        public void Initialize()
        {
            MethodInfo generate = typeof(Level).GetMethod(
                "Generate",
                BindingFlags.Public | BindingFlags.Static,
                binder: null,
                types: new[] { typeof(LevelData), typeof(bool), typeof(Location), typeof(Location) },
                modifiers: null);
            if (generate == null) throw new InvalidOperationException("[EnLoHardeningProbe] Level.Generate target missing");

            harmony = new Harmony("qyz.enhancedloading.hardeningprobe.currentb0.v1");
            harmony.Patch(
                generate,
                prefix: new HarmonyMethod(AccessTools.Method(typeof(Plugin), nameof(CaptureBefore))) { priority = Priority.First });
            harmony.Patch(
                generate,
                prefix: new HarmonyMethod(AccessTools.Method(typeof(Plugin), nameof(InjectAfterEnhanced))) { priority = Priority.Last },
                finalizer: new HarmonyMethod(AccessTools.Method(typeof(Plugin), nameof(ObserveOnly))) { priority = Priority.Last });
            Console.WriteLine("[EnLoHardeningProbe] initialized");
        }

        public void OnLoadCompleted() { }

        public void Dispose()
        {
            harmony?.UnpatchSelf();
            harmony = null;
        }

        public static void CaptureBefore()
        {
            if (captured) return;
            beforeMode = GCSettings.LatencyMode;
            captured = true;
            Console.WriteLine("[EnLoHardeningProbe] BEFORE=" + beforeMode);
        }

        public static void InjectAfterEnhanced()
        {
            if (injected) return;
            injected = true;
            Console.WriteLine("[EnLoHardeningProbe] BEFORE_THROW=" + GCSettings.LatencyMode);
            throw new InvalidOperationException("QYZ_ENLO_CURRENT_B0_HARDENING_FAULT");
        }

        public static Exception ObserveOnly(Exception __exception)
        {
            if (injected)
            {
                Console.WriteLine(
                    "[EnLoHardeningProbe] OBSERVER_FINALIZER=" + GCSettings.LatencyMode +
                    " BEFORE=" + beforeMode +
                    " EX=" + (__exception?.GetType().FullName ?? "null"));
            }
            return __exception;
        }
    }
}
