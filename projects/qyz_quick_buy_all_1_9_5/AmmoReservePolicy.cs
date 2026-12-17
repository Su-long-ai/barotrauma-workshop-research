using System;
using System.Collections.Generic;
using System.Linq;
using Barotrauma;
using Barotrauma.Items.Components;
using QYZ.QuickBuyAll.V16;
using QYZ.QuickBuyAll.V17;

namespace QuickBuyAllMod
{
    internal static class AmmoReservePolicy
    {
        public static bool IsPublicSpareAmmoItem(Item item)
            => GetPublicSpareEquivalent(item) > 0.0001;

        /// <summary>
        /// Usable public-spare contribution of one ammo entity in full-item
        /// equivalents. Half-spent public ammo contributes 0.5; empty,
        /// deconstruction-marked, carried, loaded, or loader-contained ammo
        /// contributes 0.
        /// </summary>
        public static double GetPublicSpareEquivalent(Item item)
        {
            if (item?.Prefab == null || item.Removed) { return 0.0; }
            if (IsMarkedForDeconstruction(item)) { return 0.0; }

            double conditionFraction = 1.0;
            try
            {
                conditionFraction = Math.Clamp(item.ConditionPercentage / 100.0, 0.0, 1.0);
            }
            catch { }
            if (conditionFraction <= 0.0001) { return 0.0; }

            var seen = new HashSet<Item>();
            Item current = item;

            while (current?.ParentInventory != null)
            {
                Entity owner = current.ParentInventory.Owner;
                if (owner is Character)
                {
                    return 0.0;
                }

                if (owner is Item ownerItem)
                {
                    if (!seen.Add(ownerItem)) { return 0.0; }

                    if (IsPortableAmmoAggregate(ownerItem))
                    {
                        return 0.0;
                    }

                    try
                    {
                        if (ownerItem.GetComponent<RangedWeapon>() != null ||
                            ownerItem.GetComponent<Turret>() != null)
                        {
                            return 0.0;
                        }
                    }
                    catch { }

                    string ownerId = (ownerItem.Prefab?.Identifier.ToString() ?? "")
                        .Trim().ToLowerInvariant();
                    if (ownerId.Contains("loader", StringComparison.Ordinal) ||
                        ownerId.Contains("ammosource", StringComparison.Ordinal))
                    {
                        return 0.0;
                    }

                    current = ownerItem;
                    continue;
                }

                break;
            }

            return conditionFraction;
        }

        internal static double GetVirtualPublicSpareEquivalent(
            ItemPrefab prefab,
            float conditionPercentage)
            => GetVirtualPublicSpareEquivalent(
                prefab,
                conditionPercentage,
                ownerItem: null,
                requireOwnerContext: false);

        internal static double GetVirtualPublicSpareEquivalent(
            ItemPrefab prefab,
            float conditionPercentage,
            Item ownerItem)
            => GetVirtualPublicSpareEquivalent(
                prefab,
                conditionPercentage,
                ownerItem,
                requireOwnerContext: true);

        private static double GetVirtualPublicSpareEquivalent(
            ItemPrefab prefab,
            float conditionPercentage,
            Item ownerItem,
            bool requireOwnerContext)
        {
            if (prefab == null) { return 0.0; }
            try
            {
                if (TradeItemClassifier.Classify(prefab).SupplyKind != SupplyKind.Ammo)
                {
                    return 0.0;
                }
            }
            catch
            {
                return 0.0;
            }

            if (requireOwnerContext && !IsPublicSpareVirtualOwner(ownerItem))
            {
                return 0.0;
            }

            return Math.Clamp(conditionPercentage / 100.0, 0.0, 1.0);
        }

        internal static bool IsPublicSpareVirtualOwner(Item ownerItem)
        {
            if (ownerItem == null) { return false; }

            bool removedOrMarked =
                ownerItem.Removed || IsMarkedForDeconstruction(ownerItem);
            bool portableAmmoAggregate = IsPortableAmmoAggregate(ownerItem);
            bool weaponOrTurret = false;
            bool loaderOrAmmoSource = false;
            try
            {
                weaponOrTurret =
                    ownerItem.GetComponent<RangedWeapon>() != null ||
                    ownerItem.GetComponent<Turret>() != null;
            }
            catch { }

            try
            {
                string id = (ownerItem.Prefab?.Identifier.ToString() ?? "")
                    .Trim()
                    .ToLowerInvariant();
                loaderOrAmmoSource =
                    id.Contains("loader", StringComparison.Ordinal) ||
                    id.Contains("ammosource", StringComparison.Ordinal);
            }
            catch { }

            bool nestedInCharacter = false;
            bool blockedAncestor = false;
            var seen = new HashSet<Item>();
            Item current = ownerItem;
            while (current?.ParentInventory != null)
            {
                Entity parent = current.ParentInventory.Owner;
                if (parent is Character)
                {
                    nestedInCharacter = true;
                    break;
                }

                if (parent is Item parentItem)
                {
                    if (!seen.Add(parentItem))
                    {
                        blockedAncestor = true;
                        break;
                    }

                    bool parentWeapon = false;
                    bool parentLoader = false;
                    try
                    {
                        parentWeapon =
                            parentItem.GetComponent<RangedWeapon>() != null ||
                            parentItem.GetComponent<Turret>() != null;
                    }
                    catch { }
                    try
                    {
                        string parentId =
                            (parentItem.Prefab?.Identifier.ToString() ?? "")
                                .Trim()
                                .ToLowerInvariant();
                        parentLoader =
                            parentId.Contains("loader", StringComparison.Ordinal) ||
                            parentId.Contains("ammosource", StringComparison.Ordinal);
                    }
                    catch { }

                    if (IsPortableAmmoAggregate(parentItem) ||
                        parentWeapon ||
                        parentLoader ||
                        IsMarkedForDeconstruction(parentItem))
                    {
                        blockedAncestor = true;
                        break;
                    }

                    current = parentItem;
                    continue;
                }

                break;
            }

            return QYZ.QuickBuyAll.V17.AmmoContainmentPolicy
                .IsPublicVirtualSpareOwner(
                    removedOrMarked,
                    portableAmmoAggregate,
                    weaponOrTurret,
                    loaderOrAmmoSource,
                    nestedInCharacter,
                    blockedAncestor);
        }

        internal static bool IsPortableAmmoAggregate(Item ownerItem)
        {
            if (ownerItem?.Prefab == null || ownerItem.Removed) { return false; }

            bool ownerIsAmmo;
            try
            {
                ownerIsAmmo =
                    TradeItemClassifier.Classify(ownerItem.Prefab).SupplyKind ==
                    SupplyKind.Ammo;
            }
            catch
            {
                return false;
            }

            bool strongAmmoAggregateIdentity = false;
            try
            {
                string ownerId =
                    (ownerItem.Prefab.Identifier.ToString() ?? "")
                        .Trim()
                        .ToLowerInvariant();
                strongAmmoAggregateIdentity =
                    ownerId.Contains("ammobox", StringComparison.OrdinalIgnoreCase) ||
                    ownerItem.Prefab.Tags.Any(tag =>
                    {
                        string value = (tag.ToString() ?? "")
                            .Trim()
                            .ToLowerInvariant();
                        return value == "ammobox" || value == "handheldammo";
                    });
            }
            catch { }

            bool pickableUnattachedHoldable = false;
            try
            {
                Holdable holdable = ownerItem.GetComponent<Holdable>();
                pickableUnattachedHoldable =
                    holdable != null &&
                    !holdable.Attached &&
                    !holdable.IsAttached &&
                    holdable.CanBePicked;
            }
            catch { }

            return AmmoContainmentPolicy.IsPortableAmmoAggregate(
                ownerIsAmmo,
                strongAmmoAggregateIdentity,
                ownerItem.ParentInventory != null,
                pickableUnattachedHoldable);
        }

        internal static bool IsMarkedForDeconstruction(Item item)
        {
            if (item == null) { return false; }

            // Barotrauma's authoritative deconstruction mark is membership in the
            // static Item.DeconstructItems collection. Lua/Kubek and the game's own
            // deconstruction orders use Add/Contains on this list; save serialization
            // exposes it later as markedfordeconstruction.
            try
            {
                const System.Reflection.BindingFlags staticFlags =
                    System.Reflection.BindingFlags.Static |
                    System.Reflection.BindingFlags.Public |
                    System.Reflection.BindingFlags.NonPublic;

                object list = item.GetType().GetProperty(
                    "DeconstructItems", staticFlags)?.GetValue(null);
                list ??= item.GetType().GetField(
                    "DeconstructItems", staticFlags)?.GetValue(null);

                if (list != null)
                {
                    var contains = list.GetType().GetMethods(
                            System.Reflection.BindingFlags.Instance |
                            System.Reflection.BindingFlags.Public |
                            System.Reflection.BindingFlags.NonPublic)
                        .FirstOrDefault(m =>
                            string.Equals(m.Name, "Contains", StringComparison.Ordinal) &&
                            m.GetParameters().Length == 1);
                    if (contains?.Invoke(list, new object[] { item }) is bool inList)
                    {
                        return inList;
                    }
                }
            }
            catch { }

            // Compatibility fallback for hosts/modded Item implementations that expose
            // an instance property instead of the canonical static collection.
            try
            {
                var property = item.GetType().GetProperty(
                    "MarkedForDeconstruction",
                    System.Reflection.BindingFlags.Instance |
                    System.Reflection.BindingFlags.Public |
                    System.Reflection.BindingFlags.NonPublic);
                if (property?.GetValue(item) is bool marked) { return marked; }
            }
            catch { }

            return false;
        }

        internal static double GetConditionBasedCriticalEquivalent(Item item)
        {
            if (item?.Prefab == null || item.Removed) { return 0.0; }
            if (IsMarkedForDeconstruction(item)) { return 0.0; }

            float condition = 100f;
            try { condition = item.ConditionPercentage; } catch { }
            return GetConditionBasedCriticalEquivalent(item.Prefab, condition);
        }

        internal static double GetConditionBasedCriticalEquivalent(
            ItemPrefab prefab,
            float conditionPercentage)
        {
            if (prefab == null) { return 0.0; }

            TradeItemClassification classification;
            try { classification = TradeItemClassifier.Classify(prefab); }
            catch { return 1.0; }

            if (classification.SupplyKind != SupplyKind.Critical) { return 1.0; }

            bool conditionRepresentsRemainingResource = false;
            try
            {
                TradeItemDescriptor descriptor = TradeItemDescriptor.FromPrefab(prefab);
                HashSet<string> tags = descriptor?.Tags ??
                    new HashSet<string>(StringComparer.OrdinalIgnoreCase);

                conditionRepresentsRemainingResource =
                    tags.Any(tag =>
                        string.Equals(tag, "reactorfuel", StringComparison.OrdinalIgnoreCase) ||
                        string.Equals(tag, "divingsuitfuel", StringComparison.OrdinalIgnoreCase) ||
                        string.Equals(tag, "weldingfuel", StringComparison.OrdinalIgnoreCase) ||
                        string.Equals(tag, "weldingtoolfuel", StringComparison.OrdinalIgnoreCase) ||
                        string.Equals(tag, "oxygensource", StringComparison.OrdinalIgnoreCase));
            }
            catch { }

            if (!conditionRepresentsRemainingResource) { return 1.0; }

            return Math.Clamp(conditionPercentage / 100.0, 0.0, 1.0);
        }

        internal static int CountInstalledTurretConsumers(
            ItemPrefab ammoPrefab,
            IEnumerable<Item> installedItems)
        {
            if (ammoPrefab == null || installedItems == null) { return 0; }

            int count = 0;
            foreach (Item turretItem in installedItems)
            {
                if (turretItem?.Prefab == null || turretItem.ParentInventory != null) { continue; }
                if (turretItem.GetComponent<Turret>() == null) { continue; }

                bool compatible = false;
                try
                {
                    compatible =
                        IsAnyContainerCompatibleWithPrefab(turretItem, ammoPrefab);
                }
                catch { }

                if (!compatible)
                {
                    try
                    {
                        foreach (MapEntity linkedEntity in turretItem.linkedTo)
                        {
                            if (linkedEntity is not Item linkedItem || linkedItem.Prefab == null)
                            {
                                continue;
                            }

                            if (IsAnyContainerCompatibleWithPrefab(linkedItem, ammoPrefab))
                            {
                                compatible = true;
                                break;
                            }
                        }
                    }
                    catch { }
                }

                if (compatible) { count++; }
            }
            return count;
        }

        public static bool IsAnyContainerCompatibleWithPrefab(
            Item item,
            ItemPrefab prefab)
        {
            if (item == null || prefab == null) { return false; }

            try
            {
                foreach (ItemContainer container in
                    item.GetComponents<ItemContainer>() ?? Array.Empty<ItemContainer>())
                {
                    if (container != null &&
                        IsContainerCompatibleWithPrefab(container, prefab))
                    {
                        return true;
                    }
                }
            }
            catch { }

            return false;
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
