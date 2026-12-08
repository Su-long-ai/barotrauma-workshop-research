using System;
using System.Linq;
using System.Reflection;
using System.Runtime;
using Barotrauma;
using HarmonyLib;

namespace QyzEnhancedLoadingExceptionHardening
{
    public sealed class Plugin : IAssemblyPlugin
    {
        private Harmony harmony;
        private static MethodInfo endCleanup;
        private static bool reportedMissing;

        public void PreInitPatching() { }

        public void Initialize()
        {
            MethodInfo generate = typeof(Level).GetMethod(
                "Generate",
                BindingFlags.Public | BindingFlags.Static,
                binder: null,
                types: new[] { typeof(LevelData), typeof(bool), typeof(Location), typeof(Location) },
                modifiers: null);

            if (generate == null)
            {
                throw new InvalidOperationException("[EnLoHardening] Level.Generate target missing");
            }

            harmony = new Harmony("qyz.enhancedloading.exceptioncleanup.v1");
            harmony.Patch(
                generate,
                finalizer: new HarmonyMethod(
                    AccessTools.Method(typeof(Plugin), nameof(ExceptionCleanup)))
                {
                    priority = Priority.Last
                });
            Console.WriteLine("[EnLoHardening] initialized");
        }

        public void OnLoadCompleted() { }

        public void Dispose()
        {
            harmony?.UnpatchSelf();
            harmony = null;
            endCleanup = null;
        }

        public static Exception ExceptionCleanup(Exception __exception)
        {
            if (__exception == null)
            {
                return null;
            }

            GCLatencyMode before = GCSettings.LatencyMode;
            try
            {
                MethodInfo cleanup = ResolveEndCleanup();
                if (cleanup == null)
                {
                    if (!reportedMissing)
                    {
                        reportedMissing = true;
                        Console.WriteLine("[EnLoHardening] exception observed but FastLoadMod.MemoryManager.EndCleanup was not found");
                    }
                    return __exception;
                }

                cleanup.Invoke(null, null);
                Console.WriteLine(
                    "[EnLoHardening] exception cleanup before=" + before +
                    " after=" + GCSettings.LatencyMode +
                    " ex=" + __exception.GetType().FullName);
            }
            catch (Exception e)
            {
                Console.WriteLine("[EnLoHardening] cleanup failure: " + e);
            }

            return __exception;
        }

        private static MethodInfo ResolveEndCleanup()
        {
            if (endCleanup != null)
            {
                return endCleanup;
            }

            foreach (Assembly asm in AppDomain.CurrentDomain.GetAssemblies())
            {
                Type t = asm.GetType("FastLoadMod.MemoryManager", throwOnError: false);
                MethodInfo mi = t?.GetMethod(
                    "EndCleanup",
                    BindingFlags.Public | BindingFlags.Static);
                if (mi == null)
                {
                    continue;
                }

                endCleanup = mi;
                return mi;
            }

            return null;
        }
    }
}
