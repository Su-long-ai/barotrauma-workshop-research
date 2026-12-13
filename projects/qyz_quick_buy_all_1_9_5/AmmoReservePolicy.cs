using System;
using System.Collections.Generic;
using Barotrauma;
using Barotrauma.Items.Components;
using QYZ.QuickBuyAll.V16;

namespace QuickBuyAllMod
{
    internal static class AmmoReservePolicy
    {
        public static bool IsPublicSpareAmmoItem(Item item)
        {
            if (item?.Prefab == null || item.Removed) { return false; }

            var seen = new HashSet<Item>();
            Item current = item;

            while (current?.ParentInventory != null)
            {
                Entity owner = current.ParentInventory.Owner;
                if (owner is Character)
                {
                    return false;
                }

                if (owner is Item ownerItem)
                {
                    if (!seen.Add(ownerItem)) { return false; }

                    try
                    {
                        TradeItemClassification ownerClass = TradeItemClassifier.Classify(ownerItem.Prefab);
                        if (ownerClass.SupplyKind == SupplyKind.Ammo)
                        {
                            return false;
                        }
                    }
                    catch { }

                    try
                    {
                        if (ownerItem.GetComponent<RangedWeapon>() != null ||
                            ownerItem.GetComponent<Turret>() != null)
                        {
                            return false;
                        }
                    }
                    catch { }

                    string ownerId = (ownerItem.Prefab?.Identifier.ToString() ?? "")
                        .Trim().ToLowerInvariant();
                    if (ownerId.Contains("loader", StringComparison.Ordinal) ||
                        ownerId.Contains("ammosource", StringComparison.Ordinal))
                    {
                        return false;
                    }

                    current = ownerItem;
                    continue;
                }

                break;
            }

            return true;
        }

        public static bool IsContainerCompatibleWithPrefab(
            ItemContainer container,
            ItemPrefab prefab)
        {
            if (container == null || prefab == null) { return false; }

            try
            {
                if (container.ContainableItemIdentifiers != null &&
                    container.ContainableItemIdentifiers.Contains(prefab.Identifier))
                {
                    return true;
                }
            }
            catch { }

            try
            {
                foreach (RelatedItem related in container.ContainableItems ?? new List<RelatedItem>())
                {
                    if (related != null && related.MatchesItem(prefab)) { return true; }
                }
            }
            catch { }

            try
            {
                foreach (RelatedItem related in container.AllSubContainableItems ?? new List<RelatedItem>())
                {
                    if (related != null && related.MatchesItem(prefab)) { return true; }
                }
            }
            catch { }

            return false;
        }
    }
}
