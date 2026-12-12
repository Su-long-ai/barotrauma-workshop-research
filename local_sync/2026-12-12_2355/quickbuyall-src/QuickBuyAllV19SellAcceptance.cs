using System;
using System.Collections.Generic;
using System.Linq;
using QYZ.QuickBuyAll.V17;

public static class QuickBuyAllV19SellAcceptance
{
    private static int passed;
    private static int failed;

    private static void Check(string name, bool ok)
    {
        if (ok) { passed++; Console.WriteLine("PASS " + name); }
        else { failed++; Console.WriteLine("FAIL " + name); }
    }

    private static EquipmentAsset Asset(
        string key, string item, string family, int ordinal, int value = 100,
        bool protectedItem = false, bool sellable = true, double confidence = 1.0,
        params string[] caps)
    {
        return new EquipmentAsset
        {
            InstanceKey = key,
            ItemId = item,
            Family = family,
            Utility = 100,
            UtilityConfidence = confidence,
            Condition01 = 1.0,
            SellValue = value,
            NativeSellable = sellable,
            NativeSaleOrdinal = ordinal,
            Protected = protectedItem,
            AcquiredStation = -999,
            CapabilityTags = new HashSet<string>(caps ?? Array.Empty<string>(), StringComparer.Ordinal)
        };
    }

    public static int Main()
    {
        Check("prefix_exact_two",
            SmartTradePolicy.IsExactNativeSalePrefix(
                new[] { "a", "b", "c" }, new[] { "a", "b" }));
        Check("prefix_reordered_set_ok",
            SmartTradePolicy.IsExactNativeSalePrefix(
                new[] { "a", "b", "c" }, new[] { "b", "a" }));
        Check("prefix_nonprefix_rejected",
            !SmartTradePolicy.IsExactNativeSalePrefix(
                new[] { "a", "b", "c" }, new[] { "b" }));
        Check("prefix_duplicate_rejected",
            !SmartTradePolicy.IsExactNativeSalePrefix(
                new[] { "a", "b", "c" }, new[] { "a", "a" }));
        Check("prefix_oversize_rejected",
            !SmartTradePolicy.IsExactNativeSalePrefix(
                new[] { "a" }, new[] { "a", "b" }));

        var ctx = new SmartTradeContext { StoreBalance = 10000, StationIndex = 10 };
        var req = new[] { new EquipmentRequirement { Family = "tool", Active = 1, Reserve = 1 } };
        var equal = new[]
        {
            Asset("id0", "wrench", "tool", 0),
            Asset("id1", "wrench", "tool", 1),
            Asset("id2", "wrench", "tool", 2)
        };
        var plan = SmartTradePolicy.BuildSalePlan(ctx, equal, req);
        Check("equal_duplicates_sell_earliest_native_prefix",
            plan.Lines.Count == 1 && plan.Lines[0].InstanceKey == "id0");

        var protectedPlan = SmartTradePolicy.BuildSalePlan(
            ctx,
            new[]
            {
                Asset("p0", "wrench", "tool", 0, protectedItem: true),
                Asset("p1", "wrench", "tool", 1),
                Asset("p2", "wrench", "tool", 2)
            },
            req);
        Check("protected_instance_never_sold",
            protectedPlan.Lines.All(x => x.InstanceKey != "p0"));

        var lowConfidence = SmartTradePolicy.BuildSalePlan(
            ctx,
            new[]
            {
                Asset("u0", "wrench", "tool", 0, confidence: 0.40),
                Asset("u1", "wrench", "tool", 1),
                Asset("u2", "wrench", "tool", 2)
            },
            req);
        Check("low_confidence_never_sold",
            lowConfidence.Lines.All(x => x.InstanceKey != "u0"));

        var capReq = new[] { new EquipmentRequirement { Family = "special", Active = 0, Reserve = 0 } };
        var capPlan = SmartTradePolicy.BuildSalePlan(
            ctx,
            new[]
            {
                Asset("c0", "specialgun", "special", 0, caps: new[] { "unique-cap" }),
                Asset("c1", "specialgun", "special", 1)
            },
            capReq);
        Check("last_capability_provider_preserved",
            capPlan.Lines.All(x => x.InstanceKey != "c0"));

        var poorStore = new SmartTradeContext { StoreBalance = 50, StationIndex = 10 };
        var balancePlan = SmartTradePolicy.BuildSalePlan(
            poorStore,
            new[]
            {
                Asset("b0", "wrench", "tool", 0, value: 100),
                Asset("b1", "wrench", "tool", 1, value: 100),
                Asset("b2", "wrench", "tool", 2, value: 100)
            },
            req);
        Check("merchant_balance_blocks_sale", balancePlan.Lines.Count == 0);

        var multiReq = new[]
        {
            new EquipmentRequirement { Family = "tool", Active = 1, Reserve = 0 },
            new EquipmentRequirement { Family = "suit", Active = 1, Reserve = 0 }
        };
        var multiPlan = SmartTradePolicy.BuildSalePlan(
            ctx,
            new[]
            {
                Asset("t0", "wrench", "tool", 0),
                Asset("t1", "wrench", "tool", 1),
                Asset("s0", "divingsuit", "suit", 0),
                Asset("s1", "divingsuit", "suit", 1)
            },
            multiReq);
        Check("multi_prefab_each_earliest_prefix",
            multiPlan.Lines.Count == 2 &&
            multiPlan.Lines.Any(x => x.InstanceKey == "t0") &&
            multiPlan.Lines.Any(x => x.InstanceKey == "s0"));

        Console.WriteLine($"RESULT {passed}/{passed + failed}");
        return failed == 0 ? 0 : 1;
    }
}
