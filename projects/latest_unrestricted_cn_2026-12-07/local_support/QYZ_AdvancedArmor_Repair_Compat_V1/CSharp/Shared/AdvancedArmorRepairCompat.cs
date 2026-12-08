using System;
using System.Linq;
using System.Reflection;
using Barotrauma;

[assembly: IgnoreAccessChecksTo("Barotrauma")]
[assembly: IgnoreAccessChecksTo("BarotraumaCore")]
[assembly: IgnoreAccessChecksTo("DedicatedServer")]

namespace QYZ.AdvancedArmorRepairCompat
{
    public sealed class AdvancedArmorRepairCompat : IAssemblyPlugin
    {
        private static readonly (string ItemId, string Tag)[] Anchors =
        {
            ("bodyarmor", "advancedarmorrepair_standard"),
            ("divingsuit", "advancedarmorrepair_diving"),
            ("exosuit", "advancedarmorrepair_exosuit")
        };

        public void Initialize()
        {
            LuaCsLogger.Log("[QYZ AdvancedArmor Repair Compat] Initialize");
        }

        public void OnLoadCompleted()
        {
            FieldInfo? tagsField = typeof(ItemPrefab).GetField(
                "tags",
                BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public);

            if (tagsField is null)
            {
                LuaCsLogger.Log("[QYZ AdvancedArmor Repair Compat] ERROR tags field not found");
                return;
            }

            int patched = 0;
            foreach (var anchor in Anchors)
            {
                ItemPrefab? prefab = ItemPrefab.Prefabs
                    .FirstOrDefault(p => p.Identifier == anchor.ItemId.ToIdentifier());

                if (prefab is null)
                {
                    LuaCsLogger.Log($"[QYZ AdvancedArmor Repair Compat] MISSING item={anchor.ItemId}");
                    continue;
                }

                object? current = tagsField.GetValue(prefab);
                if (current is null)
                {
                    LuaCsLogger.Log($"[QYZ AdvancedArmor Repair Compat] ERROR null tags item={anchor.ItemId}");
                    continue;
                }

                Identifier tag = anchor.Tag.ToIdentifier();
                if (prefab.Tags.Contains(tag))
                {
                    LuaCsLogger.Log($"[QYZ AdvancedArmor Repair Compat] ALREADY item={anchor.ItemId} tag={anchor.Tag}");
                    patched++;
                    continue;
                }

                MethodInfo? add = current.GetType().GetMethod("Add", new[] { typeof(Identifier) });
                if (add is null)
                {
                    LuaCsLogger.Log($"[QYZ AdvancedArmor Repair Compat] ERROR immutable Add missing item={anchor.ItemId}");
                    continue;
                }

                object? next = add.Invoke(current, new object[] { tag });
                if (next is null)
                {
                    LuaCsLogger.Log($"[QYZ AdvancedArmor Repair Compat] ERROR immutable Add returned null item={anchor.ItemId}");
                    continue;
                }

                tagsField.SetValue(prefab, next);
                bool present = prefab.Tags.Contains(tag);
                LuaCsLogger.Log(
                    $"[QYZ AdvancedArmor Repair Compat] PATCH item={anchor.ItemId} tag={anchor.Tag} present={present}");
                if (present) { patched++; }
            }

            LuaCsLogger.Log($"[QYZ AdvancedArmor Repair Compat] SUMMARY patched={patched}/{Anchors.Length}");
        }

        public void PreInitPatching() { }
        public void Dispose() { }
    }
}
