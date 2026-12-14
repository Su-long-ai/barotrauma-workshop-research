using System;
using System.Collections.Generic;
using System.Linq;
using QYZ.QuickBuyAll.V16;
using QYZ.QuickBuyAll.V17;
using QYZ.QuickBuyAll.V18;

public static class QuickBuyAllFuzzAcceptance
{
    private static int failures;
    private static int checks;

    private static void Check(bool ok, string message)
    {
        checks++;
        if (ok) { return; }
        failures++;
        if (failures <= 50) { Console.WriteLine("FAIL " + message); }
    }

    private static string BuySignature(PurchasePlan p) =>
        $"{p.InitialSpendableBudget}|{p.TotalCost}|{p.RemainingSpendableBudget}|" +
        string.Join(";", p.Lines.Select(x =>
            $"{x.ItemId},{x.Quantity},{x.Target},{x.UnitPrice},{x.TotalCost},{x.Score:R}"));

    private static string AcquisitionSignature(EquipmentAcquisitionPlan p) =>
        $"{p.InitialSpendableBudget}|{p.TotalCost}|{p.RemainingSpendableBudget}|" +
        string.Join(";", p.Lines.Select(x =>
            $"{x.OfferKey},{x.ItemId},{x.Family},{x.Quantity},{x.UnitPrice},{x.TotalCost},{x.ReplacesInstanceKey},{x.GainRatio:R}"));

    private static string SaleSignature(EquipmentSalePlan p) =>
        $"{p.InitialStoreBalance}|{p.TotalValue}|{p.RemainingStoreBalance}|" +
        string.Join(";", p.Lines.Select(x =>
            $"{x.InstanceKey},{x.ItemId},{x.Family},{x.Value}"));

    public static int Main()
    {
        var rng = new Random(1952026);

        int buyCases = 2500;
        for (int c = 0; c < buyCases; c++)
        {
            var ctx = new SmartBuyContext
            {
                Profile = (SupplyProfile)rng.Next(0, 3),
                Balance = rng.Next(-1000, 500001),
                CrewCount = rng.Next(1, 41),
                ShipScale = 0.5 + rng.NextDouble() * 5.0,
                DepartureEnvironmentRisk = rng.NextDouble() * 1.5 - 0.25,
                RecentOperationalStress = rng.NextDouble() * 1.5 - 0.25,
                ManagedOwnedTotal = rng.Next(0, 5001),
                DelegateDurableExecutionToTradePolicy = rng.Next(0, 2) == 0,
                AllowNewNovelTypes = rng.Next(0, 2) == 0,
                CashReserveOverride = rng.Next(0, 5) == 0 ? rng.Next(0, 300001) : -1
            };

            int familyCount = rng.Next(1, 6);
            var familyTarget = new int[familyCount];
            var familyOwned = new int[familyCount];
            for (int f = 0; f < familyCount; f++)
            {
                familyTarget[f] = rng.Next(0, 151);
                familyOwned[f] = rng.Next(0, 151);
            }

            int n = rng.Next(3, 24);
            var signals = new List<StockSignal>();
            for (int i = 0; i < n; i++)
            {
                int fam = rng.Next(0, familyCount);
                bool useFamily = rng.NextDouble() < 0.60;
                signals.Add(new StockSignal
                {
                    ItemId = $"b{c}_{i}",
                    Kind = (SupplyKind)rng.Next(0, 7),
                    Behavior = rng.NextDouble() < 0.18 ? StockBehavior.Durable : StockBehavior.Consumable,
                    Owned = rng.Next(-10, 201),
                    EffectiveOwned = rng.NextDouble() < 0.3 ? -1 : rng.NextDouble() * 200,
                    CoverageTarget = rng.Next(-5, 25),
                    FixedSpareTarget = rng.Next(-3, 10),
                    DurableLossEma = rng.NextDouble() * 5,
                    InCart = rng.Next(-3, 21),
                    ExistingTarget = rng.Next(-5, 201),
                    Available = rng.Next(-5, 101),
                    UnitPrice = rng.Next(-20, 3001),
                    RegularPrice = rng.Next(0, 4001),
                    LearnedAverageConsumption = rng.NextDouble() * 100,
                    RecentPeakConsumption = rng.NextDouble() * 160,
                    NearEmptyRate = rng.NextDouble() * 1.4 - 0.2,
                    EquipmentCompatible = rng.Next(0, 2) == 0,
                    DemandFamily = useFamily ? "fam" + fam : "",
                    FamilyOwned = useFamily ? familyOwned[fam] : 0,
                    FamilyTarget = useFamily ? familyTarget[fam] : -1,
                    DemandPriorityBonus = rng.NextDouble() * 80 - 40,
                    IsNovelType = rng.NextDouble() < 0.35,
                    IsManualTarget = rng.NextDouble() < 0.05
                });
            }

            PurchasePlan a = SmartBuyPolicy.BuildPlan(ctx, signals);
            PurchasePlan b = SmartBuyPolicy.BuildPlan(ctx, signals);
            Check(BuySignature(a) == BuySignature(b), $"buy deterministic case={c}");
            Check(a.InitialSpendableBudget >= 0, $"buy initial budget nonnegative case={c}");
            Check(a.TotalCost >= 0 && a.TotalCost <= a.InitialSpendableBudget, $"buy budget bounded case={c}");
            Check(a.RemainingSpendableBudget == a.InitialSpendableBudget - a.TotalCost, $"buy budget conservation case={c}");
            Check(a.TotalCost == a.Lines.Sum(x => x.TotalCost), $"buy cost sum case={c}");

            var byId = signals.ToDictionary(x => x.ItemId, StringComparer.Ordinal);
            foreach (PurchasePlanLine line in a.Lines)
            {
                Check(byId.ContainsKey(line.ItemId), $"buy line source exists case={c}");
                if (!byId.TryGetValue(line.ItemId, out StockSignal src)) { continue; }
                Check(line.Quantity > 0, $"buy positive qty case={c} id={line.ItemId}");
                Check(line.UnitPrice >= 0, $"buy nonnegative price case={c} id={line.ItemId}");
                Check(line.TotalCost == line.Quantity * line.UnitPrice, $"buy line cost case={c} id={line.ItemId}");
                Check(line.Quantity <= Math.Max(0, src.Available), $"buy availability case={c} id={line.ItemId}");
                Check(line.UnitPrice == src.UnitPrice, $"buy price identity case={c} id={line.ItemId}");
                Check(line.Target >= 0, $"buy target nonnegative case={c} id={line.ItemId}");
                if (ctx.DelegateDurableExecutionToTradePolicy && src.Behavior == StockBehavior.Durable)
                {
                    Check(false, $"delegated durable leaked into buy plan case={c} id={line.ItemId}");
                }
            }

            foreach (StockSignal invalid in signals.Where(x => x.UnitPrice < 0))
            {
                Check(!a.Lines.Any(x => x.ItemId == invalid.ItemId),
                    $"buy negative-price signal rejected case={c} id={invalid.ItemId}");
            }

            foreach (IGrouping<string, StockSignal> group in signals
                .Where(x => !x.IsManualTarget && !string.IsNullOrWhiteSpace(x.DemandFamily) && x.FamilyTarget >= 0)
                .GroupBy(x => x.DemandFamily, StringComparer.OrdinalIgnoreCase))
            {
                int target = group.Max(x => Math.Max(0, x.FamilyTarget));
                int owned = group.Max(x => Math.Max(0, x.FamilyOwned));
                int bought = a.Lines
                    .Where(x => group.Any(g => g.ItemId == x.ItemId))
                    .Sum(x => x.Quantity);
                Check(bought <= Math.Max(0, target - owned), $"family cap case={c} family={group.Key}");
            }
        }

        var zeroBudgetFreePlan = SmartBuyPolicy.BuildPlan(
            new SmartBuyContext
            {
                Profile = SupplyProfile.Standard,
                Balance = 0,
                CashReserveOverride = 0,
                CrewCount = 4,
                AllowNewNovelTypes = true
            },
            new[]
            {
                new StockSignal
                {
                    ItemId = "free-fuzz-medical",
                    Kind = SupplyKind.Medical,
                    ExistingTarget = 4,
                    Available = 4,
                    UnitPrice = 0,
                    RegularPrice = 100
                },
                new StockSignal
                {
                    ItemId = "paid-fuzz-medical",
                    Kind = SupplyKind.Medical,
                    ExistingTarget = 4,
                    Available = 4,
                    UnitPrice = 1,
                    RegularPrice = 100
                },
                new StockSignal
                {
                    ItemId = "negative-fuzz-medical",
                    Kind = SupplyKind.Medical,
                    ExistingTarget = 4,
                    Available = 4,
                    UnitPrice = -1,
                    RegularPrice = 100
                }
            });
        Check(zeroBudgetFreePlan.Lines.Count == 1, "zero-budget free plan single legal line");
        Check(zeroBudgetFreePlan.Lines.Single().ItemId == "free-fuzz-medical", "zero-budget free plan selects free line");
        Check(zeroBudgetFreePlan.TotalCost == 0 && zeroBudgetFreePlan.RemainingSpendableBudget == 0,
            "zero-budget free plan conserves budget");

        int tradeCases = 1800;
        for (int c = 0; c < tradeCases; c++)
        {
            int familyCount = rng.Next(1, 6);
            var reqs = new List<EquipmentRequirement>();
            var assets = new List<EquipmentAsset>();
            var offers = new List<EquipmentOffer>();

            for (int f = 0; f < familyCount; f++)
            {
                string fam = "tf" + f;
                reqs.Add(new EquipmentRequirement
                {
                    Family = fam,
                    Active = rng.Next(0, 6),
                    Reserve = rng.Next(0, 4),
                    MinUpgradeRatio = rng.NextDouble() * 0.5
                });

                int assetCount = rng.Next(0, 9);
                for (int i = 0; i < assetCount; i++)
                {
                    var caps = new HashSet<string>(StringComparer.Ordinal);
                    if (rng.NextDouble() < 0.20) { caps.Add("cap" + rng.Next(0, 4)); }
                    assets.Add(new EquipmentAsset
                    {
                        InstanceKey = $"a{c}_{f}_{i}",
                        ItemId = $"item{f}_{i % 3}",
                        Family = fam,
                        Utility = rng.NextDouble() * 200,
                        UtilityConfidence = rng.NextDouble() * 1.3 - 0.15,
                        Condition01 = rng.NextDouble() * 1.3 - 0.15,
                        SellValue = rng.Next(-50, 2001),
                        AmmoFamily = rng.NextDouble() < 0.25 ? "ammo" + rng.Next(0, 3) : "",
                        CapabilityTags = caps,
                        UsedRecently = rng.NextDouble() < 0.10,
                        NativeSellable = rng.NextDouble() >= 0.10,
                        NativeSaleOrdinal = i,
                        Protected = rng.NextDouble() < 0.08,
                        AcquiredStation = rng.Next(-20, 30),
                        Origin = rng.Next(0, 2) == 0 ? EquipmentOrigin.Character : EquipmentOrigin.Submarine
                    });
                }

                int offerCount = rng.Next(1, 5);
                for (int i = 0; i < offerCount; i++)
                {
                    var caps = new HashSet<string>(StringComparer.Ordinal);
                    if (rng.NextDouble() < 0.20) { caps.Add("cap" + rng.Next(0, 4)); }
                    offers.Add(new EquipmentOffer
                    {
                        OfferKey = $"o{c}_{f}_{i}",
                        ItemId = $"offeritem{f}_{i}",
                        Family = fam,
                        Utility = rng.NextDouble() * 260,
                        UtilityConfidence = rng.NextDouble() * 1.3 - 0.15,
                        UnitPrice = rng.Next(-20, 4001),
                        Available = rng.Next(-3, 8),
                        AmmoFamily = rng.NextDouble() < 0.25 ? "ammo" + rng.Next(0, 3) : "",
                        CapabilityTags = caps,
                        SwitchPenalty = rng.NextDouble() * 50
                    });
                }
            }

            var ctx = new SmartTradeContext
            {
                Balance = rng.Next(-1000, 300001),
                CashReserve = rng.Next(-1000, 150001),
                StoreBalance = rng.Next(-1000, 100001),
                StationIndex = rng.Next(0, 101),
                SellCooldownStations = rng.Next(0, 6),
                RepurchaseCooldownStations = rng.Next(0, 6),
                MinAutoUpgradeConfidence = rng.NextDouble(),
                MinAutoSellConfidence = rng.NextDouble()
            };

            EquipmentAcquisitionPlan acq1 = SmartTradePolicy.BuildAcquisitionPlan(ctx, assets, offers, reqs);
            EquipmentAcquisitionPlan acq2 = SmartTradePolicy.BuildAcquisitionPlan(ctx, assets, offers, reqs);
            Check(AcquisitionSignature(acq1) == AcquisitionSignature(acq2), $"acq deterministic case={c}");
            Check(acq1.TotalCost >= 0 && acq1.TotalCost <= acq1.InitialSpendableBudget, $"acq budget bounded case={c}");
            Check(acq1.RemainingSpendableBudget == acq1.InitialSpendableBudget - acq1.TotalCost, $"acq budget conservation case={c}");
            Check(acq1.TotalCost == acq1.Lines.Sum(x => x.TotalCost), $"acq cost sum case={c}");

            var offerByKey = offers.Where(x => !string.IsNullOrWhiteSpace(x.OfferKey))
                .ToDictionary(x => x.OfferKey, StringComparer.Ordinal);
            foreach (IGrouping<string, EquipmentBuyLine> group in acq1.Lines.GroupBy(x => x.OfferKey, StringComparer.Ordinal))
            {
                Check(offerByKey.ContainsKey(group.Key), $"acq offer exists case={c} key={group.Key}");
                if (!offerByKey.TryGetValue(group.Key, out EquipmentOffer offer)) { continue; }
                Check(group.Sum(x => x.Quantity) <= Math.Max(0, offer.Available), $"acq availability case={c} key={group.Key}");
                foreach (EquipmentBuyLine line in group)
                {
                    Check(line.Quantity > 0 && line.UnitPrice >= 0, $"acq nonnegative line case={c} key={group.Key}");
                    Check(line.UnitPrice == offer.UnitPrice, $"acq price identity case={c} key={group.Key}");
                    Check(line.TotalCost == line.Quantity * line.UnitPrice, $"acq line cost case={c} key={group.Key}");
                    if (!string.IsNullOrWhiteSpace(line.ReplacesInstanceKey))
                    {
                        EquipmentAsset replaced = assets.FirstOrDefault(x => x.InstanceKey == line.ReplacesInstanceKey);
                        Check(replaced != null && !replaced.Protected, $"acq never replaces protected case={c} key={group.Key}");
                    }
                }
            }
            foreach (EquipmentOffer invalidOffer in offers.Where(x => x.UnitPrice < 0))
            {
                Check(!acq1.Lines.Any(x => x.OfferKey == invalidOffer.OfferKey),
                    $"acq negative-price offer rejected case={c} key={invalidOffer.OfferKey}");
            }

            EquipmentSalePlan sale1 = SmartTradePolicy.BuildSalePlan(ctx, assets, reqs);
            EquipmentSalePlan sale2 = SmartTradePolicy.BuildSalePlan(ctx, assets, reqs);
            Check(SaleSignature(sale1) == SaleSignature(sale2), $"sale deterministic case={c}");
            Check(sale1.TotalValue >= 0 && sale1.TotalValue <= sale1.InitialStoreBalance, $"sale merchant budget case={c}");
            Check(sale1.RemainingStoreBalance == sale1.InitialStoreBalance - sale1.TotalValue, $"sale balance conservation case={c}");
            Check(sale1.TotalValue == sale1.Lines.Sum(x => x.Value), $"sale value sum case={c}");
            Check(sale1.Lines.Select(x => x.InstanceKey).Distinct(StringComparer.Ordinal).Count() == sale1.Lines.Count, $"sale keys unique case={c}");

            var assetByKey = assets.ToDictionary(x => x.InstanceKey, StringComparer.Ordinal);
            foreach (EquipmentSaleLine line in sale1.Lines)
            {
                Check(assetByKey.ContainsKey(line.InstanceKey), $"sale source exists case={c}");
                if (!assetByKey.TryGetValue(line.InstanceKey, out EquipmentAsset asset)) { continue; }
                Check(!asset.Protected, $"sale protected blocked case={c} key={line.InstanceKey}");
                Check(asset.NativeSellable, $"sale native sellable case={c} key={line.InstanceKey}");
                Check(!asset.UsedRecently, $"sale recent-use blocked case={c} key={line.InstanceKey}");
                Check(Math.Max(0.0, Math.Min(1.0, asset.UtilityConfidence)) >= Math.Max(0.0, Math.Min(1.0, ctx.MinAutoSellConfidence)),
                    $"sale confidence case={c} key={line.InstanceKey}");
                Check(ctx.StationIndex - asset.AcquiredStation >= Math.Max(0, ctx.SellCooldownStations),
                    $"sale cooldown case={c} key={line.InstanceKey}");
                Check(line.Value == Math.Max(0, asset.SellValue) && line.Value > 0, $"sale value identity case={c} key={line.InstanceKey}");
            }
        }

        int saleReceiptCases = 3000;
        for (int c = 0; c < saleReceiptCases; c++)
        {
            int keyCount = rng.Next(1, 20);
            string[] universe = Enumerable.Range(0, keyCount)
                .Select(i => $"sr{c}_{i}")
                .ToArray();

            var planned = universe.Where(_ => rng.NextDouble() < 0.65).ToList();
            if (planned.Count == 0) { planned.Add(universe[0]); }

            var before = universe.Where(_ => rng.NextDouble() < 0.25).ToHashSet(StringComparer.Ordinal);
            var newlyAccepted = planned
                .Where(k => !before.Contains(k) && rng.NextDouble() < 0.70)
                .ToHashSet(StringComparer.Ordinal);
            var after = new HashSet<string>(before, StringComparer.Ordinal);
            after.UnionWith(newlyAccepted);
            foreach (string key in universe.Where(_ => rng.NextDouble() < 0.15))
            {
                after.Add(key);
            }
            after.Add($"unrelated_{c}");

            long beforePlayer = rng.Next(0, 100000);
            int playerGain = rng.Next(-100, 5000);
            long afterPlayer = beforePlayer + playerGain;
            int beforeMerchant = rng.Next(0, 100000);
            int merchantDebit = rng.Next(-100, 5000);
            int afterMerchant = beforeMerchant - merchantDebit;
            int quote = rng.Next(-100, 5000);

            SaleReceipt receipt = SaleReceiptPolicy.Evaluate(
                planned,
                before,
                after,
                beforePlayer,
                afterPlayer,
                beforeMerchant,
                afterMerchant,
                quote);

            int expectedAccepted = planned
                .Distinct(StringComparer.Ordinal)
                .Count(k => !before.Contains(k) && after.Contains(k));
            int expectedPlayerGain = playerGain <= 0 ? 0 : playerGain;
            int expectedMerchantDebit = merchantDebit <= 0 ? 0 : merchantDebit;
            int expectedQuote = Math.Max(0, quote);

            Check(receipt.PlannedCount == planned.Distinct(StringComparer.Ordinal).Count(),
                $"sale receipt planned count case={c}");
            Check(receipt.AcceptedCount == expectedAccepted,
                $"sale receipt authoritative ledger delta case={c}");
            Check(receipt.AcceptedCount >= 0 && receipt.AcceptedCount <= receipt.PlannedCount,
                $"sale receipt accepted bounds case={c}");
            Check(receipt.ActualPlayerGain == expectedPlayerGain,
                $"sale receipt player gain clamp case={c}");
            Check(receipt.ActualMerchantDebit == expectedMerchantDebit,
                $"sale receipt merchant debit clamp case={c}");
            Check(receipt.QuotedValue == expectedQuote,
                $"sale receipt quote clamp case={c}");
            Check(receipt.QuantityMatched == (expectedAccepted == receipt.PlannedCount),
                $"sale receipt quantity match flag case={c}");
            Check(receipt.QuoteMatched == (expectedPlayerGain == expectedQuote),
                $"sale receipt quote match flag case={c}");
            Check(receipt.BalanceMatched == (expectedPlayerGain == expectedMerchantDebit),
                $"sale receipt balance match flag case={c}");
        }

        int buyCartCases = 2000;
        for (int c = 0; c < buyCartCases; c++)
        {
            int n = rng.Next(1, 30);
            var entries = new List<BuyCrateReservationEntry>();
            var expectedByItem = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            var expectedByStoreItem = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            long expectedQuantity = 0;
            long expectedCost = 0;

            for (int i = 0; i < n; i++)
            {
                string store = "s" + rng.Next(0, 5);
                string item = "cart" + rng.Next(0, 8);
                int quantity = rng.Next(-3, 30);
                int maxAvailable = rng.Next(-3, 30);
                int unitPrice = rng.Next(-2, 500);
                bool eligible = rng.NextDouble() >= 0.15;
                entries.Add(new BuyCrateReservationEntry
                {
                    StoreKey = store,
                    ItemId = item,
                    Quantity = quantity,
                    MaxAvailable = maxAvailable,
                    UnitPrice = unitPrice,
                    Eligible = eligible
                });

                if (!eligible || quantity <= 0 || unitPrice < 0) { continue; }
                int accepted = Math.Min(Math.Max(0, quantity), Math.Max(0, maxAvailable));
                if (accepted <= 0) { continue; }

                if (!expectedByItem.TryGetValue(item, out int oldItem)) { oldItem = 0; }
                expectedByItem[item] = oldItem + accepted;
                string storeItem = store.ToLowerInvariant() + "|" + item.ToLowerInvariant();
                if (!expectedByStoreItem.TryGetValue(storeItem, out int oldStoreItem)) { oldStoreItem = 0; }
                expectedByStoreItem[storeItem] = oldStoreItem + accepted;
                expectedQuantity += accepted;
                expectedCost += (long)accepted * unitPrice;
            }

            BuyCrateReservations a = BuyCrateReservationPolicy.Build(entries);
            BuyCrateReservations b = BuyCrateReservationPolicy.Build(entries);
            Check(a.TotalQuantity == b.TotalQuantity && a.ReservedCost == b.ReservedCost,
                $"cart deterministic totals case={c}");
            Check(a.TotalQuantity == Math.Min(int.MaxValue, expectedQuantity),
                $"cart quantity total case={c}");
            Check(a.ReservedCost == expectedCost,
                $"cart reserved cost case={c}");
            foreach (var pair in expectedByItem)
            {
                Check(a.GetItemQuantity(pair.Key.ToUpperInvariant()) == pair.Value,
                    $"cart item aggregate case={c} id={pair.Key}");
            }
            foreach (var pair in expectedByStoreItem)
            {
                string[] parts = pair.Key.Split('|');
                Check(a.GetStoreItemQuantity(parts[0].ToUpperInvariant(), parts[1].ToUpperInvariant()) == pair.Value,
                    $"cart store-item aggregate case={c} key={pair.Key}");
            }

            var pending = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            for (int i = 0; i < 8; i++)
            {
                pending["cart" + i] = rng.Next(-3, 20);
            }
            Dictionary<string, int> merged = BuyCrateReservationPolicy.MergeWithPending(pending, a);
            foreach (var pair in expectedByItem)
            {
                int expectedPending = pending.TryGetValue(pair.Key, out int pv) ? Math.Max(0, pv) : 0;
                Check(merged.TryGetValue(pair.Key, out int mv) && mv == expectedPending + pair.Value,
                    $"cart pending merge case={c} id={pair.Key}");
            }

            int baseReserve = rng.Next(-1000, 100000);
            int combined = BuyCrateReservationPolicy.CombinedCashReserve(baseReserve, a.ReservedCost);
            long expectedReserve = Math.Max(0, baseReserve) + Math.Max(0L, a.ReservedCost);
            Check(combined == (int)Math.Min(int.MaxValue, expectedReserve),
                $"cart cash reserve composition case={c}");
        }

        int sellCartCases = 2000;
        for (int c = 0; c < sellCartCases; c++)
        {
            int n = rng.Next(1, 30);
            var entries = new List<SellCrateReservationEntry>();
            var expectedByItem = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            long expectedQuantity = 0;
            long expectedMerchantReserve = 0;

            for (int i = 0; i < n; i++)
            {
                string item = "sellcart" + rng.Next(0, 8);
                int quantity = rng.Next(-3, 30);
                int maxSellable = rng.Next(-3, 30);
                int unitValue = rng.Next(-2, 500);
                bool eligible = rng.NextDouble() >= 0.15;
                entries.Add(new SellCrateReservationEntry
                {
                    ItemId = item,
                    Quantity = quantity,
                    MaxSellable = maxSellable,
                    UnitValue = unitValue,
                    Eligible = eligible
                });

                if (!eligible || quantity <= 0 || unitValue < 0) { continue; }
                int accepted = Math.Min(Math.Max(0, quantity), Math.Max(0, maxSellable));
                if (accepted <= 0) { continue; }

                if (!expectedByItem.TryGetValue(item, out int oldItem)) { oldItem = 0; }
                expectedByItem[item] = oldItem + accepted;
                expectedQuantity += accepted;
                expectedMerchantReserve += (long)accepted * unitValue;
            }

            SellCrateReservations a = SellCrateReservationPolicy.Build(entries);
            SellCrateReservations b = SellCrateReservationPolicy.Build(entries);
            Check(a.TotalQuantity == b.TotalQuantity &&
                  a.ReservedMerchantBalance == b.ReservedMerchantBalance,
                $"sell cart deterministic totals case={c}");
            Check(a.TotalQuantity == Math.Min(int.MaxValue, expectedQuantity),
                $"sell cart quantity total case={c}");
            Check(a.ReservedMerchantBalance ==
                  (int)Math.Min(int.MaxValue, Math.Max(0L, expectedMerchantReserve)),
                $"sell cart merchant reserve case={c}");
            foreach (var pair in expectedByItem)
            {
                Check(a.GetItemQuantity(pair.Key.ToUpperInvariant()) == pair.Value,
                    $"sell cart item aggregate case={c} id={pair.Key}");
                Check(a.ContainsItem(pair.Key.ToUpperInvariant()),
                    $"sell cart contains case={c} id={pair.Key}");
            }

            int merchantBalance = rng.Next(-1000, 100000);
            int available = SellCrateReservationPolicy.AvailableMerchantBalance(
                merchantBalance,
                a);
            long expectedAvailable =
                (long)Math.Max(0, merchantBalance) -
                Math.Max(0, a.ReservedMerchantBalance);
            Check(available == (int)Math.Max(0L, Math.Min(int.MaxValue, expectedAvailable)),
                $"sell cart available merchant balance case={c}");
        }

        int nativeTransactionCases = 10000;
        for (int c = 0; c < nativeTransactionCases; c++)
        {
            int desired = rng.NextDouble() < 0.02
                ? int.MaxValue
                : rng.Next(-10, 1_000_000);
            int unitPrice = (int)rng.NextInt64(-2L, (long)int.MaxValue + 1L);
            long playerBalance = rng.NextInt64(-1000L, (long)int.MaxValue + 1L);
            int storeBalance = (int)rng.NextInt64(
                (long)int.MinValue,
                (long)int.MaxValue + 1L);

            int safe = NativeTransactionSafetyPolicy.MaxSafePurchaseQuantity(
                desired,
                unitPrice,
                playerBalance,
                storeBalance);

            Check(safe >= 0 && safe <= Math.Max(0, desired),
                $"native purchase safe bounds case={c}");

            if (desired <= 0 || unitPrice < 0)
            {
                Check(safe == 0, $"native purchase invalid input rejects case={c}");
                continue;
            }

            if (unitPrice == 0)
            {
                Check(safe == desired, $"native purchase zero price preserves quantity case={c}");
                continue;
            }

            long cost = (long)safe * unitPrice;
            long safePlayer = Math.Max(0L, playerBalance);
            Check(cost <= int.MaxValue,
                $"native purchase int product safe case={c}");
            Check(cost <= safePlayer,
                $"native purchase player affordability safe case={c}");
            Check((long)storeBalance + cost <= int.MaxValue,
                $"native purchase store addition safe case={c}");

            if (safe < desired)
            {
                long nextCost = (long)(safe + 1) * unitPrice;
                bool nextUnsafe =
                    nextCost > int.MaxValue ||
                    nextCost > safePlayer ||
                    (long)storeBalance + nextCost > int.MaxValue;
                Check(nextUnsafe, $"native purchase cap is maximal case={c}");
            }
        }

        int nativeSaleCases = 5000;
        const int nativeModelMaxMoney = int.MaxValue / 2;
        for (int c = 0; c < nativeSaleCases; c++)
        {
            int quoted = (int)rng.NextInt64(-100L, (long)int.MaxValue + 1L);
            long player = rng.NextInt64(-100L, (long)nativeModelMaxMoney + 101L);
            int merchant = (int)rng.NextInt64(-100L, (long)int.MaxValue + 1L);

            bool actual = NativeTransactionSafetyPolicy.CanCommitSaleValue(
                quoted,
                player,
                merchant,
                nativeModelMaxMoney);

            long room = (long)nativeModelMaxMoney - Math.Max(0L, player);
            bool expected =
                quoted >= 0 &&
                merchant >= 0 &&
                room >= 0 &&
                quoted <= merchant &&
                quoted <= room;
            Check(actual == expected, $"native sale commit oracle case={c}");

            int reportedRoom =
                NativeTransactionSafetyPolicy.RemainingPlayerMoneyRoom(
                    player,
                    nativeModelMaxMoney);
            int expectedRoom = (int)Math.Max(
                0L,
                Math.Min(int.MaxValue, room));
            Check(reportedRoom == expectedRoom,
                $"native sale remaining wallet room case={c}");
        }

        int budgetCases = 5000;
        for (int c = 0; c < budgetCases; c++)
        {
            int structural = rng.Next(0, 15001);
            int slots = rng.Next(0, 3001);
            int containers = rng.Next(0, 151);
            EntityBudgetProfile p = DynamicEntityBudgetPolicy.Compute(new ShipCapacityMetrics
            {
                StructuralBaseline = structural,
                FixedStorageSlots = slots,
                FixedStorageContainers = containers
            });
            Check(p.Hard >= structural + 500, $"budget structural headroom case={c}");
            Check(p.Soft > structural && p.Soft < p.Warning && p.Warning < p.Hard, $"budget ordering case={c}");
            Check(p.Hard >= DynamicEntityBudgetPolicy.MinimumHardBudget, $"budget minimum case={c}");

            EntityBudgetProfile moreSlots = DynamicEntityBudgetPolicy.Compute(new ShipCapacityMetrics
            {
                StructuralBaseline = structural,
                FixedStorageSlots = slots + 500,
                FixedStorageContainers = containers + 10
            });
            Check(moreSlots.Hard >= p.Hard, $"budget storage monotonic case={c}");
        }

        int plannerCases = 2500;
        for (int c = 0; c < plannerCases; c++)
        {
            var bandInput = new BandInput
            {
                BaseTarget = rng.Next(-10, 300),
                ExistingTarget = rng.Next(-10, 300),
                ManualTarget = rng.NextDouble() < 0.12 ? 0 : (rng.NextDouble() < 0.10 ? rng.Next(1, 400) : -1),
                EmaUse = rng.NextDouble() * 200,
                PeakUse = rng.NextDouble() * 300,
                DurableCoverage = rng.Next(-5, 30),
                DurableSpare = rng.Next(-5, 10),
                DurableLossEma = rng.NextDouble() * 8,
                Durable = rng.Next(0, 2) == 0
            };
            InventoryBands bands = InventoryBands.Compute(bandInput);
            var ledger = new LogisticsLedgerItem
            {
                Id = "p" + c,
                Ready = rng.Next(-5, 250),
                Equipped = rng.Next(-5, 30),
                Carried = rng.Next(-5, 30),
                Pending = rng.Next(-5, 80),
                Protected = rng.Next(-5, 20),
                Locked = rng.Next(-5, 20),
                Virtual = rng.Next(-5, 80),
                Deep = rng.Next(-5, 80),
                IsBulk = rng.Next(0, 2) == 0,
                Uncertain = rng.NextDouble() < 0.08
            };
            new LogisticsLedger(new[] { ledger });

            EntityBudgetProfile eb = DynamicEntityBudgetPolicy.Compute(new ShipCapacityMetrics
            {
                StructuralBaseline = rng.Next(0, 5001),
                FixedStorageSlots = rng.Next(0, 1501),
                FixedStorageContainers = rng.Next(0, 81)
            });
            bool preview = rng.Next(0, 2) == 0;
            var options = eb.ToPlannerOptions(rng.Next(0, Math.Max(1, eb.Hard + 1000)), preview);
            var input = new PlannerInput
            {
                Id = ledger.Id,
                Ledger = ledger,
                Bands = bands,
                Emergency = rng.Next(0, 2) == 0,
                CanBuy = rng.Next(0, 2) == 0,
                CanCraft = rng.Next(0, 2) == 0,
                PreferCraft = rng.Next(0, 2) == 0,
                CanSell = rng.Next(0, 2) == 0,
                ExactInstanceNativePrefixSafe = rng.Next(0, 2) == 0,
                SupportsDeconstruction = rng.Next(0, 2) == 0,
                SupportsCompression = rng.Next(0, 2) == 0,
                RecentlySold = rng.NextDouble() < 0.10,
                Uncertain = rng.NextDouble() < 0.08
            };
            PlannedAction action = ActionPlanner.Plan(new[] { input }, options).Single();
            Check(action.Quantity >= 0, $"planner nonnegative qty case={c}");
            if (preview) { Check(!action.Executable, $"planner preview never executable case={c}"); }
            if (action.Kind == PlannedActionKind.Sell ||
                action.Kind == PlannedActionKind.Deconstruct ||
                action.Kind == PlannedActionKind.Compress ||
                action.Kind == PlannedActionKind.Craft ||
                action.Kind == PlannedActionKind.Hold)
            {
                Check(!action.Executable, $"planner only buy can execute case={c} kind={action.Kind}");
            }
            if (bandInput.ManualTarget == 0)
            {
                Check(action.Kind == PlannedActionKind.Hold, $"planner manual zero holds case={c}");
            }
        }

        Console.WriteLine($"FUZZ_RESULT checks={checks} failures={failures} buyCases={buyCases} tradeCases={tradeCases} saleReceiptCases={saleReceiptCases} buyCartCases={buyCartCases} sellCartCases={sellCartCases} nativeTransactionCases={nativeTransactionCases} nativeSaleCases={nativeSaleCases} budgetCases={budgetCases} plannerCases={plannerCases}");
        return failures == 0 ? 0 : 1;
    }
}
