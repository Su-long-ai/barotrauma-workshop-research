using System;
using System.Linq;
using System.Reflection;
using Barotrauma;
using Barotrauma.Extensions;

namespace QYZ.AdvancedArmorRepairTagBridge
{
    public sealed class AdvancedArmorRepairTagBridge : IAssemblyPlugin
    {
        private const string Prefix = "[QYZ AdvancedArmor Repair Tag Bridge]";
        private static readonly FieldInfo? TagsField =
            typeof(ItemPrefab).GetField("tags", BindingFlags.Instance | BindingFlags.NonPublic);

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
            LuaCsLogger.Log($"{Prefix} Dispose");
        }
    }
}
