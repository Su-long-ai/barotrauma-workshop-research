using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using Barotrauma;
using Barotrauma.Extensions;
using HarmonyLib;

namespace QYZ.AdvancedArmorRepairTagBridge
{
    public sealed class AdvancedArmorRepairTagBridge : IAssemblyPlugin
    {
        private const string Prefix = "[QYZ AdvancedArmor Repair Tag Bridge]";
        private static readonly FieldInfo? TagsField =
            typeof(ItemPrefab).GetField("tags", BindingFlags.Instance | BindingFlags.NonPublic);
        private const string HarmonyId = "qyz.advancedarmor.repairbridge.collectionfix";
        private Harmony? harmony;
        private MethodInfo? wearableResourceService;
        private static int swallowedWearableEnumerationFaults;

        public void Initialize()
        {
            LuaCsLogger.Log($"{Prefix} Initialize");
        }

        public void OnLoadCompleted()
        {
            if (TagsField is null)
            {
                LuaCsLogger.Log($"{Prefix} ERROR ItemPrefab.tags field not found");
                return;
            }

            int standard = 0;
            int diving = 0;
            int exosuit = 0;
            int failed = 0;

            foreach (ItemPrefab prefab in ItemPrefab.Prefabs)
            {
                if (prefab is null) { continue; }

                try
                {
                    if (prefab.Identifier == "bodyarmor".ToIdentifier())
                    {
                        if (AddTag(prefab, "advancedarmorrepair_standard")) { standard++; }
                    }

                    bool deepLarge = prefab.Tags.Contains("deepdivinglarge".ToIdentifier());
                    bool deep = prefab.Tags.Contains("deepdiving".ToIdentifier());

                    if (deepLarge)
                    {
                        if (AddTag(prefab, "advancedarmorrepair_exosuit")) { exosuit++; }
                    }
                    else if (deep)
                    {
                        if (AddTag(prefab, "advancedarmorrepair_diving")) { diving++; }
                    }
                }
                catch (Exception ex)
                {
                    failed++;
                    LuaCsLogger.Log($"{Prefix} ERROR prefab={prefab.Identifier} {ex.GetType().Name}: {ex.Message}");
                }
            }

            bool standardReady = ItemPrefab.Prefabs.Any(p => p.Tags.Contains("advancedarmorrepair_standard".ToIdentifier()));
            bool divingReady = ItemPrefab.Prefabs.Any(p => p.Tags.Contains("advancedarmorrepair_diving".ToIdentifier()));
            bool exosuitReady = ItemPrefab.Prefabs.Any(p => p.Tags.Contains("advancedarmorrepair_exosuit".ToIdentifier()));

            LuaCsLogger.Log(
                $"{Prefix} SUMMARY standardAdded={standard} divingAdded={diving} exosuitAdded={exosuit} " +
                $"ready={standardReady}/{divingReady}/{exosuitReady} failed={failed}");

            DisableAdvancedArmorClientRenderer();
            InstallAdvancedArmorCollectionFix();
        }

        private void DisableAdvancedArmorClientRenderer()
        {
            Harmony unpatcher = harmony ??= new Harmony(HarmonyId);
            int removed = 0;
            foreach (MethodBase original in Harmony.GetAllPatchedMethods().ToArray())
            {
                Patches? info = Harmony.GetPatchInfo(original);
                if (info is null) { continue; }

                var patches = info.Prefixes
                    .Concat(info.Postfixes)
                    .Concat(info.Transpilers)
                    .Concat(info.Finalizers)
                    .ToArray();

                foreach (Patch patch in patches)
                {
                    MethodInfo patchMethod;
                    try { patchMethod = patch.PatchMethod; }
                    catch { continue; }

                    if (!IsAdvancedArmorRenderPatch(patchMethod))
                    {
                        continue;
                    }

                    try
                    {
                        unpatcher.Unpatch(original, patchMethod);
                        removed++;
                        LuaCsLogger.Log(
                            $"{Prefix} RENDER-OFF unpatched {patchMethod.DeclaringType?.FullName}.{patchMethod.Name} " +
                            $"from {original.DeclaringType?.FullName}.{original.Name}");
                    }
                    catch (Exception ex)
                    {
                        LuaCsLogger.Log(
                            $"{Prefix} WARN render unpatch failed {patchMethod.Name}: {ex.GetType().Name}: {ex.Message}");
                    }
                }
            }

            LuaCsLogger.Log(
                $"{Prefix} RENDER-OFF removedAdvancedArmorRenderPatches={removed}; " +
                "AdvancedArmor gameplay/content remains enabled");
        }

        private static bool IsAdvancedArmorRenderPatch(MethodInfo patchMethod)
        {
            string assemblyName = patchMethod.DeclaringType?.Assembly.GetName().Name ?? string.Empty;
            if (!string.Equals(assemblyName, "AdvancedArmor", StringComparison.OrdinalIgnoreCase))
            {
                return false;
            }

            string signature =
                (patchMethod.DeclaringType?.FullName ?? string.Empty) + "." + patchMethod.Name;

            string[] renderMarkers =
            {
                "GameScreenDrawMap",
                "LimbWearableRenderView",
                "WorldBatch",
                "BloomBatch",
                "ImpactEnvironmentBatch",
                "ImpactMaterialDrawMap",
                "LightManagerRenderLightMap",
                "ProtectedTextureDraw",
                "NativeBatch",
                "ExoskeletonImpactPbr"
            };

            return renderMarkers.Any(marker =>
                signature.IndexOf(marker, StringComparison.OrdinalIgnoreCase) >= 0);
        }

        private void InstallAdvancedArmorCollectionFix()
        {
            Type? armorType = AppDomain.CurrentDomain.GetAssemblies()
                .Select(a => a.GetType("AdvancedArmor.AdvancedArmorPlateSystem", throwOnError: false))
                .FirstOrDefault(t => t is not null);

            if (armorType is null)
            {
                LuaCsLogger.Log($"{Prefix} WARN AdvancedArmorPlateSystem not found; collection fix not installed");
                return;
            }

            wearableResourceService = armorType.GetMethod(
                "ServiceWearableLoadedResources",
                BindingFlags.Static | BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);

            if (wearableResourceService is null)
            {
                LuaCsLogger.Log($"{Prefix} WARN ServiceWearableLoadedResources not found; collection fix not installed");
                return;
            }

            harmony = new Harmony(HarmonyId);
            harmony.Patch(
                wearableResourceService,
                finalizer: new HarmonyMethod(
                    typeof(AdvancedArmorRepairTagBridge),
                    nameof(WearableResourceFinalizer)));

            LuaCsLogger.Log(
                $"{Prefix} PATCH AdvancedArmorPlateSystem.ServiceWearableLoadedResources finalizer installed");
        }

        private static Exception? WearableResourceFinalizer(Exception? __exception)
        {
            if (__exception is not InvalidOperationException invalidOperation)
            {
                return __exception;
            }

            const string EnumeratorMutationMessage =
                "Collection was modified after the enumerator was instantiated.";

            if (!string.Equals(
                    invalidOperation.Message,
                    EnumeratorMutationMessage,
                    StringComparison.Ordinal))
            {
                return __exception;
            }

            int count = System.Threading.Interlocked.Increment(
                ref swallowedWearableEnumerationFaults);

            if (count <= 4 || (count & (count - 1)) == 0)
            {
                LuaCsLogger.Log(
                    $"{Prefix} WARN suppressed AdvancedArmor wearable-resource enumeration race count={count}");
            }

            return null;
        }

        private static bool AddTag(ItemPrefab prefab, string tagText)
        {
            Identifier tag = tagText.ToIdentifier();
            if (prefab.Tags.Contains(tag)) { return false; }

            object? current = TagsField!.GetValue(prefab);
            if (current is null)
            {
                throw new InvalidOperationException("ItemPrefab.tags is null");
            }

            MethodInfo? add = current.GetType().GetMethod("Add", new[] { typeof(Identifier) });
            if (add is null)
            {
                throw new MissingMethodException(current.GetType().FullName, "Add(Identifier)");
            }

            object? next = add.Invoke(current, new object[] { tag });
            if (next is null)
            {
                throw new InvalidOperationException("Immutable tag Add returned null");
            }

            TagsField.SetValue(prefab, next);
            return prefab.Tags.Contains(tag);
        }

        public void PreInitPatching() { }

        public void Dispose()
        {
            try
            {
                if (harmony is not null && wearableResourceService is not null)
                {
                    harmony.Unpatch(
                        wearableResourceService,
                        HarmonyPatchType.Finalizer,
                        HarmonyId);
                }
            }
            catch (Exception ex)
            {
                LuaCsLogger.Log($"{Prefix} WARN unpatch failed: {ex.GetType().Name}: {ex.Message}");
            }

            harmony = null;
            wearableResourceService = null;
            LuaCsLogger.Log($"{Prefix} Dispose");
        }
    }
}
