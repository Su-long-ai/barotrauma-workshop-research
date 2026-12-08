using System;
using System.Linq;
using System.Reflection;
using System.Runtime;
using Barotrauma;
using HarmonyLib;

namespace QyzEnhancedLoadingExceptionProbe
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
            harmony = new Harmony("qyz.enhancedloading.exceptionprobe.v1");

            MethodInfo generate = typeof(Level).GetMethod(
                "Generate",
                BindingFlags.Public | BindingFlags.Static,
                binder: null,
                types: new[] { typeof(LevelData), typeof(bool), typeof(Location), typeof(Location) },
                modifiers: null);

            if (generate == null)
            {
                throw new InvalidOperationException("[EnLoExceptionProbe] Level.Generate target missing");
            }

            var capture = new HarmonyMethod(AccessTools.Method(typeof(Plugin), nameof(CaptureBefore)))
            {
                priority = Priority.First
            };
            var inject = new HarmonyMethod(AccessTools.Method(typeof(Plugin), nameof(InjectAfterEnhanced)))
            {
                priority = Priority.Last
            };
            var finalizer = new HarmonyMethod(AccessTools.Method(typeof(Plugin), nameof(ObserveFinalizer)))
            {
                priority = Priority.Last
            };

            harmony.Patch(generate, prefix: capture);
            harmony.Patch(generate, prefix: inject, finalizer: finalizer);
            Console.WriteLine("[EnLoExceptionProbe] initialized");
        }

        public void OnLoadCompleted() { }

        public void Dispose()
        {
            harmony?.UnpatchSelf();
            harmony = null;
        }

        public static void CaptureBefore()
        {
            if (captured) { return; }
            beforeMode = GCSettings.LatencyMode;
            captured = true;
            Console.WriteLine("[EnLoExceptionProbe] BEFORE=" + beforeMode);
        }

        public static void InjectAfterEnhanced()
        {
            if (injected) { return; }
            injected = true;
            Console.WriteLine("[EnLoExceptionProbe] BEFORE_THROW=" + GCSettings.LatencyMode);
            throw new InvalidOperationException("QYZ_ENLO_FAULT_INJECTION");
        }

        public static Exception ObserveFinalizer(Exception __exception)
        {
            if (!injected) { return __exception; }

            GCLatencyMode finalizerMode = GCSettings.LatencyMode;
            Console.WriteLine(
                "[EnLoExceptionProbe] FINALIZER=" + finalizerMode +
                " BEFORE=" + beforeMode +
                " EX=" + (__exception?.GetType().FullName ?? "null"));

            // Clean the isolated test process after recording the observed state.
            try
            {
                foreach (Assembly asm in AppDomain.CurrentDomain.GetAssemblies())
                {
                    Type t = asm.GetType("FastLoadMod.MemoryManager", throwOnError: false);
                    MethodInfo endCleanup = t?.GetMethod(
                        "EndCleanup",
                        BindingFlags.Public | BindingFlags.Static);
                    if (endCleanup == null) { continue; }
                    endCleanup.Invoke(null, null);
                    Console.WriteLine("[EnLoExceptionProbe] CLEANUP_INVOKED mode=" + GCSettings.LatencyMode);
                    break;
                }
            }
            catch (Exception e)
            {
                Console.WriteLine("[EnLoExceptionProbe] CLEANUP_ERROR " + e);
                GCSettings.LatencyMode = beforeMode;
            }

            return __exception;
        }
    }
}
