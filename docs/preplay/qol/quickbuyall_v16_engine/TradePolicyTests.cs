using System;
using System.Collections.Generic;
using System.Linq;
using QYZ.QuickBuyAll.V16;
using QYZ.QuickBuyAll.V17;

static class TradePolicyTests
{
    public static void Run(Action<bool, string> assert)
    {
        EquipmentAsset A(
            string key,
            string family,
            double utility,
            int sell=100,
            int acquired=0,
            string ammo="",
            bool used=false,
            bool sellable=true,
            bool protect=false,
            string caps="",
            double confidence=1.0,
            EquipmentOrigin origin=EquipmentOrigin.Submarine)
        {
            return new EquipmentAsset
            {
                InstanceKey=key,
                ItemId=key,
                Family=family,
                Utility=utility,
                UtilityConfidence=confidence,
                SellValue=sell,
                AcquiredStation=acquired,
                AmmoFamily=ammo,
                CapabilityTags=new HashSet<string>(
                    (caps??"").Split(new[]{','},StringSplitOptions.RemoveEmptyEntries).Select(x=>x.Trim()),
                    StringComparer.Ordinal),
                UsedRecently=used,
                NativeSellable=sellable,
                Protected=protect,
                Origin=origin
            };
        }

        EquipmentOffer O(
            string key,
            string family,
            double utility,
            int price=100,
            int available=1,
            string ammo="",
            string caps="",
            double confidence=1.0,
            double switchPenalty=0)
        {
            return new EquipmentOffer
            {
                OfferKey=key,
                ItemId=key,
                Family=family,
                Utility=utility,
                UtilityConfidence=confidence,
                UnitPrice=price,
                Available=available,
                AmmoFamily=ammo,
                CapabilityTags=new HashSet<string>(
                    (caps??"").Split(new[]{','},StringSplitOptions.RemoveEmptyEntries).Select(x=>x.Trim()),
                    StringComparer.Ordinal),
                SwitchPenalty=switchPenalty
            };
        }

        EquipmentRequirement R(string family, int active, int reserve=0, double threshold=0.15)
        {
            return new EquipmentRequirement
            {
                Family=family,
                Active=active,
                Reserve=reserve,
                MinUpgradeRatio=threshold
            };
        }

        var standardSharedBuyContext=new SmartBuyContext
        {
            Profile=SupplyProfile.Standard,
            Balance=1000,
            DelegateDurableExecutionToTradePolicy=true
        };
        var sharedAfterConsumables=SmartTradePolicy.ContextFromSharedBudget(
            standardSharedBuyContext,
            currentBalance:500,
            storeBalance:1000,
            stationIndex:10);
        assert(sharedAfterConsumables.CashReserve==300, "shared budget preserves standard absolute cash reserve");
        assert(sharedAfterConsumables.SpendableBudget==200, "shared budget gives v1.7 only cash above the v1.6 reserve after consumable spending");

        var sharedBelowReserve=SmartTradePolicy.ContextFromSharedBudget(
            standardSharedBuyContext,
            currentBalance:250,
            storeBalance:1000,
            stationIndex:10);
        assert(sharedBelowReserve.SpendableBudget==0, "shared budget never lets v1.7 cross the common reserve");

        var sharedAfterSale=SmartTradePolicy.ContextFromSharedBudget(
            standardSharedBuyContext,
            currentBalance:800,
            storeBalance:700,
            stationIndex:10);
        assert(sharedAfterSale.CashReserve==300 && sharedAfterSale.SpendableBudget==500, "shared budget lets safe sale proceeds fund purchases above the same reserve");

        var quickShared=SmartTradePolicy.ContextFromSharedBudget(
            new SmartBuyContext{Profile=SupplyProfile.Quick,Balance=1000,DelegateDurableExecutionToTradePolicy=true},
            currentBalance:700,
            storeBalance:1000,
            stationIndex:10);
        assert(quickShared.CashReserve==600 && quickShared.SpendableBudget==100, "shared budget preserves quick profile reserve after earlier stages");

        var finalBuyContext=SmartTradePolicy.BuyContextFromSharedBudget(
            standardSharedBuyContext,
            currentBalance:800);
        assert(finalBuyContext.CashReserveOverride==300, "final v1.6 replan pins the same absolute reserve");
        assert(finalBuyContext.SpendableBudget==500, "final v1.6 replan can spend sale proceeds only above pinned reserve");
        assert(finalBuyContext.DelegateDurableExecutionToTradePolicy, "final v1.6 replan keeps durable execution delegated");

        var finalBelowReserve=SmartTradePolicy.BuyContextFromSharedBudget(
            standardSharedBuyContext,
            currentBalance:250);
        assert(finalBelowReserve.CashReserveOverride==300 && finalBelowReserve.SpendableBudget==0, "final v1.6 replan cannot move reserve downward when live cash falls");

        var normalCycle=new StationTradeCycle(10);
        var normalCycleBuy=normalCycle.OpenConsumablePurchase(new SmartBuyContext
        {
            Profile=SupplyProfile.Standard,
            Balance=1000
        });
        assert(normalCycle.Phase==StationTradePhase.ConsumablePurchase, "cycle opens consumable stage after pre-sale");
        assert(normalCycleBuy.CashReserveOverride==300 && normalCycleBuy.DelegateDurableExecutionToTradePolicy, "cycle pins profile reserve and delegates durables");

        var normalCycleDurable=normalCycle.OpenDurablePurchase(700,900);
        assert(normalCycle.Phase==StationTradePhase.DurablePurchase, "cycle advances to durable purchase after consumables");
        assert(normalCycleDurable.CashReserve==300 && normalCycleDurable.SpendableBudget==400, "cycle durable stage shares pinned reserve");

        normalCycle.OpenPostPurchaseSale();
        assert(normalCycle.Phase==StationTradePhase.PostPurchaseSale, "cycle allows post-purchase sale only after durable stage");
        normalCycle.CompleteWithoutFinalReplan();
        assert(normalCycle.Phase==StationTradePhase.Complete, "cycle can finish without final replan");

        var finalCycle=new StationTradeCycle(11);
        finalCycle.OpenConsumablePurchase(new SmartBuyContext{Profile=SupplyProfile.Standard,Balance=1000});
        finalCycle.OpenDurablePurchase(650,800);
        finalCycle.OpenPostPurchaseSale();
        var finalConsumable=finalCycle.OpenFinalConsumableReplan(850);
        assert(finalCycle.FinalReplanUsed && finalCycle.Phase==StationTradePhase.FinalConsumableReplan, "cycle permits one final consumable replan");
        assert(finalConsumable.CashReserveOverride==300 && finalConsumable.SpendableBudget==550, "cycle final consumable replan uses sale proceeds above same reserve");
        var finalDurable=finalCycle.OpenFinalDurableReplan(750,600);
        assert(finalCycle.Phase==StationTradePhase.FinalDurableReplan && finalDurable.SpendableBudget==450, "cycle final durable replan follows final consumables with same reserve");
        finalCycle.CompleteFinalReplan();
        assert(finalCycle.Phase==StationTradePhase.Complete, "cycle final replan terminates");

        bool invalidSkip=false;
        try
        {
            new StationTradeCycle(12).OpenDurablePurchase(1000,1000);
        }
        catch(InvalidOperationException)
        {
            invalidSkip=true;
        }
        assert(invalidSkip, "cycle rejects skipping pre-sale/consumable stages");

        bool invalidSecondFinal=false;
        try
        {
            finalCycle.OpenFinalConsumableReplan(900);
        }
        catch(InvalidOperationException)
        {
            invalidSecondFinal=true;
        }
        assert(invalidSecondFinal, "cycle rejects a second final replan after completion");

        var context=new SmartTradeContext{Balance=1000,CashReserve=200,StoreBalance=1000,StationIndex=10};

        var durableSignal=new StockSignal
        {
            ItemId="wrench-family",
            Behavior=StockBehavior.Durable,
            CoverageTarget=4,
            FixedSpareTarget=2,
            DurableLossEma=0
        };
        var durableRequirement=SmartTradePolicy.RequirementFromDurableSignal("tool",durableSignal,0.0);
        assert(durableRequirement.Active==4 && durableRequirement.Reserve==2, "trade bridge reuses v1.6 durable coverage plus spare");

        var bloatedRequirement=SmartTradePolicy.RequirementFromDurableSignal("tool",new StockSignal
        {
            ItemId="tool-family",
            Behavior=StockBehavior.Durable,
            CoverageTarget=4,
            FixedSpareTarget=3,
            DurableLossEma=0
        },0.60);
        assert(bloatedRequirement.Active==4 && bloatedRequirement.Reserve==0, "trade bridge reuses v1.6 bloat suppression without cutting coverage");

        var lossRequirement=SmartTradePolicy.RequirementFromDurableSignal("scooter",new StockSignal
        {
            ItemId="scooter-family",
            Behavior=StockBehavior.Durable,
            CoverageTarget=3,
            FixedSpareTarget=1,
            DurableLossEma=0.6
        },0.0);
        assert(lossRequirement.Active==3 && lossRequirement.Reserve==3, "trade bridge carries bounded durable loss reserve into v1.7");

        var manualDurableRequirement=SmartTradePolicy.RequirementFromDurableSignal("tool",new StockSignal
        {
            ItemId="manual-tool-family",
            Behavior=StockBehavior.Durable,
            CoverageTarget=4,
            ExistingTarget=2,
            IsManualTarget=true
        },0.0);
        assert(manualDurableRequirement.Active==2 && manualDurableRequirement.Reserve==0, "trade bridge preserves manual durable target authority");

        var unneededDurableRequirement=SmartTradePolicy.RequirementFromDurableSignal("gadget",new StockSignal
        {
            ItemId="gadget-family",
            Behavior=StockBehavior.Durable,
            CoverageTarget=0,
            ExistingTarget=99,
            IsManualTarget=false
        },0.0);
        assert(unneededDurableRequirement.Active==0 && unneededDurableRequirement.Reserve==0, "trade bridge cannot resurrect durable demand without coverage");


        var upgrade=SmartTradePolicy.BuildAcquisitionPlan(
            context,
            new[]{A("smg1","weapon",50,acquired:1),A("smg2","weapon",52,acquired:1)},
            new[]{O("rifle","weapon",75,price:500,ammo:"rifle",switchPenalty:3)},
            new[]{R("weapon",1,1)});
        assert(upgrade.Lines.Any(x=>x.Reason=="upgrade" && x.ItemId=="rifle"), "trade upgrade buys meaningful improvement");
        assert(upgrade.Diagnostics.Any(x=>x.Code=="BUY_UPGRADE" && x.OfferKey=="rifle"), "trade upgrade emits explainable BUY_UPGRADE");
        assert(upgrade.TotalCost<=context.SpendableBudget, "trade upgrade respects cash reserve");

        var preSale=SmartTradePolicy.BuildSalePlan(
            context,
            new[]{A("smg1","weapon",50,acquired:1),A("smg2","weapon",52,acquired:1)},
            new[]{R("weapon",1,1)});
        assert(preSale.Lines.Count==0, "trade no pre-sale before replacement exists");
        assert(preSale.Diagnostics.Any(x=>x.Code=="KEEP_ACTIVE"), "trade preview labels active coverage");
        assert(preSale.Diagnostics.Any(x=>x.Code=="KEEP_RESERVE"), "trade preview labels reserve coverage");

        var independentPreSale=SmartTradePolicy.BuildSalePlan(
            new SmartTradeContext{StoreBalance=1000,StationIndex=20},
            new[]{
                A("main","weapon",80,acquired:1),
                A("reserve","weapon",60,acquired:1),
                A("true-surplus","weapon",20,sell:300,acquired:1)
            },
            new[]{R("weapon",1,1)});
        assert(independentPreSale.Lines.Count==1 && independentPreSale.Lines[0].InstanceKey=="true-surplus", "trade can pre-sell independent true surplus before shopping");
        assert(independentPreSale.Diagnostics.Any(x=>x.Code=="SELL_REDUNDANT" && x.InstanceKey=="true-surplus"), "trade pre-sale surplus remains explainable");

        var postSale=SmartTradePolicy.BuildSalePlan(
            new SmartTradeContext{StoreBalance=1000,StationIndex=13},
            new[]{
                A("smg1","weapon",50,acquired:1),
                A("smg2","weapon",52,acquired:1),
                A("rifle-instance","weapon",75,sell:250,acquired:10)
            },
            new[]{R("weapon",1,1)});
        assert(postSale.Lines.Count==1 && postSale.Lines[0].InstanceKey=="smg1", "trade confirmed replacement sells weakest true excess");
        assert(postSale.Diagnostics.Any(x=>x.Code=="SELL_REDUNDANT" && x.InstanceKey=="smg1"), "trade sale emits explainable SELL_REDUNDANT");

        var protectedPlan=SmartTradePolicy.BuildSalePlan(
            new SmartTradeContext{StoreBalance=1000,StationIndex=20},
            new[]{
                A("unique","weapon",1,acquired:1,protect:true),
                A("best","weapon",100,acquired:1),
                A("junk","weapon",10,acquired:1)
            },
            new[]{R("weapon",1)});
        assert(!protectedPlan.Lines.Any(x=>x.InstanceKey=="unique"), "trade protected asset never auto-sells");
        assert(protectedPlan.Diagnostics.Any(x=>x.Code=="KEEP_PROTECTED" && x.InstanceKey=="unique"), "trade preview explains protected keep");
        assert(!protectedPlan.Lines.Any(x=>x.InstanceKey=="best"), "trade protected extra does not consume normal coverage slot");
        assert(protectedPlan.Diagnostics.Any(x=>x.Code=="KEEP_ACTIVE" && x.InstanceKey=="best"), "trade preview preserves best normal active slot");
        assert(protectedPlan.Lines.Any(x=>x.InstanceKey=="junk"), "trade worst true excess sells first");

        var cooldownPlan=SmartTradePolicy.BuildSalePlan(
            new SmartTradeContext{StoreBalance=1000,StationIndex=10,SellCooldownStations=2},
            new[]{A("recent","tool",10,acquired:9),A("old","tool",30,acquired:1)},
            new[]{R("tool",0)});
        assert(!cooldownPlan.Lines.Any(x=>x.InstanceKey=="recent"), "trade acquisition cooldown blocks immediate resale");
        assert(cooldownPlan.Diagnostics.Any(x=>x.Code=="HOLD_COOLDOWN" && x.InstanceKey=="recent"), "trade preview explains acquisition cooldown");

        var budgetPlan=SmartTradePolicy.BuildAcquisitionPlan(
            new SmartTradeContext{Balance=700,CashReserve=200,StationIndex=1},
            Array.Empty<EquipmentAsset>(),
            new[]{O("expensive","tool",50,price:600)},
            new[]{R("tool",1)});
        assert(budgetPlan.Lines.Count==0, "trade coverage buy cannot cross cash reserve");

        var merchantPlan=SmartTradePolicy.BuildSalePlan(
            new SmartTradeContext{StoreBalance=500,StationIndex=20},
            new[]{A("high","junk",1,sell:600,acquired:1),A("fit","junk",2,sell:400,acquired:1)},
            new[]{R("junk",0)});
        assert(merchantPlan.TotalValue<=500, "trade sales never exceed merchant balance");
        assert(merchantPlan.Lines.Any(x=>x.InstanceKey=="fit") && !merchantPlan.Lines.Any(x=>x.InstanceKey=="high"), "trade skips unaffordable sale and still uses merchant capacity");

        var nativeBlock=SmartTradePolicy.BuildSalePlan(
            new SmartTradeContext{StoreBalance=1000,StationIndex=20},
            new[]{A("blocked","junk",1,acquired:1,sellable:false)},
            new[]{R("junk",0)});
        assert(nativeBlock.Lines.Count==0, "trade native-unsellable item is never proposed");

        var specialtySale=SmartTradePolicy.BuildSalePlan(
            new SmartTradeContext{StoreBalance=1000,StationIndex=20},
            new[]{
                A("stunner","weapon",20,acquired:1,caps:"stun"),
                A("rifle-main","weapon",100,acquired:1,caps:"lethal")
            },
            new[]{R("weapon",1)});
        assert(!specialtySale.Lines.Any(x=>x.InstanceKey=="stunner"), "trade keeps last provider of a unique capability");
        assert(specialtySale.Diagnostics.Any(x=>x.Code=="KEEP_SPECIALTY" && x.InstanceKey=="stunner"), "trade preview explains unique capability keep");

        var duplicateSpecialty=SmartTradePolicy.BuildSalePlan(
            new SmartTradeContext{StoreBalance=1000,StationIndex=20},
            new[]{
                A("stun-low","weapon",10,acquired:1,caps:"stun"),
                A("stun-high","weapon",20,acquired:1,caps:"stun"),
                A("rifle-main","weapon",100,acquired:1,caps:"lethal")
            },
            new[]{R("weapon",1)});
        assert(duplicateSpecialty.Lines.Count(x=>x.ItemId.StartsWith("stun",StringComparison.Ordinal))==1, "trade can sell duplicate specialty but preserves one provider");
        assert(duplicateSpecialty.Diagnostics.Any(x=>x.Code=="KEEP_SPECIALTY" && x.InstanceKey.StartsWith("stun",StringComparison.Ordinal)), "trade preserves final specialty provider after duplicate sale");

        var specialtyUpgrade=SmartTradePolicy.BuildAcquisitionPlan(
            new SmartTradeContext{Balance=1000,CashReserve=0,StationIndex=20},
            new[]{A("only-stunner","weapon",30,acquired:1,caps:"stun")},
            new[]{O("strong-rifle","weapon",100,price:100,caps:"lethal")},
            new[]{R("weapon",1,0,0.05)});
        assert(specialtyUpgrade.Lines.Count==0, "trade does not replace the only specialty provider with a stronger generic item");
        assert(specialtyUpgrade.Diagnostics.Any(x=>x.Code=="HOLD_SPECIALTY" && x.OfferKey=="strong-rifle"), "trade preview explains capability-loss upgrade hold");

        var protectedPendingUpgrade=SmartTradePolicy.BuildAcquisitionPlan(
            new SmartTradeContext{Balance=1000,CashReserve=0,StationIndex=20},
            new[]{A("pending-replacement","weapon",10,acquired:20,protect:true)},
            new[]{O("strong-generic","weapon",100,price:100)},
            new[]{R("weapon",1,0,0.05)});
        assert(protectedPendingUpgrade.Lines.Count==0, "trade pending/protected active asset is never used as upgrade sacrifice");
        assert(protectedPendingUpgrade.Diagnostics.Any(x=>x.Code=="HOLD_PROTECTED" && x.OfferKey=="strong-generic"), "trade preview explains protected/pending upgrade hold");

        var protectedPlusReplaceable=SmartTradePolicy.BuildAcquisitionPlan(
            new SmartTradeContext{Balance=1000,CashReserve=0,StationIndex=20},
            new[]{
                A("protected-main","weapon",10,acquired:1,protect:true),
                A("replaceable-main","weapon",40,acquired:1)
            },
            new[]{O("strong-generic","weapon",100,price:100)},
            new[]{R("weapon",2,0,0.05)});
        assert(protectedPlusReplaceable.Lines.Any(x=>x.Reason=="upgrade" && x.ReplacesInstanceKey=="replaceable-main"), "trade upgrades only unprotected incumbent when protected asset shares active pool");

        var specialtyCoveredUpgrade=SmartTradePolicy.BuildAcquisitionPlan(
            new SmartTradeContext{Balance=1000,CashReserve=0,StationIndex=20},
            new[]{
                A("active-stunner","weapon",30,acquired:1,caps:"stun"),
                A("reserve-stunner","weapon",25,acquired:1,caps:"stun")
            },
            new[]{O("strong-rifle","weapon",100,price:100,caps:"lethal")},
            new[]{R("weapon",1,1,0.05)});
        assert(specialtyCoveredUpgrade.Lines.Any(x=>x.Reason=="upgrade"), "trade allows upgrade when specialty capability remains covered elsewhere");

        var uncertainUpgrade=SmartTradePolicy.BuildAcquisitionPlan(
            new SmartTradeContext{Balance=1000,CashReserve=0,StationIndex=20,MinAutoUpgradeConfidence=0.70},
            new[]{A("known-rifle","weapon",50,acquired:1,confidence:1.0)},
            new[]{O("mystery-supergun","weapon",120,price:100,confidence:0.40)},
            new[]{R("weapon",1,0,0.05)});
        assert(uncertainUpgrade.Lines.Count==0, "trade low-confidence apparent upgrade is not auto-bought as replacement");
        assert(uncertainUpgrade.Diagnostics.Any(x=>x.Code=="HOLD_UNCERTAIN" && x.OfferKey=="mystery-supergun"), "trade preview explains uncertain upgrade hold");

        var uncertainSale=SmartTradePolicy.BuildSalePlan(
            new SmartTradeContext{StoreBalance=1000,StationIndex=20,MinAutoSellConfidence=0.60},
            new[]{
                A("known-main","weapon",100,acquired:1,confidence:1.0),
                A("mystery-item","weapon",5,acquired:1,confidence:0.30)
            },
            new[]{R("weapon",1)});
        assert(!uncertainSale.Lines.Any(x=>x.InstanceKey=="mystery-item"), "trade low-confidence extra is not auto-sold");
        assert(uncertainSale.Diagnostics.Any(x=>x.Code=="KEEP_UNCERTAIN" && x.InstanceKey=="mystery-item"), "trade preview explains uncertain sale keep");

        var certainSale=SmartTradePolicy.BuildSalePlan(
            new SmartTradeContext{StoreBalance=1000,StationIndex=20,MinAutoSellConfidence=0.60},
            new[]{
                A("known-main","weapon",100,acquired:1,confidence:1.0),
                A("known-junk","weapon",5,acquired:1,confidence:0.90)
            },
            new[]{R("weapon",1)});
        assert(certainSale.Lines.Any(x=>x.InstanceKey=="known-junk"), "trade high-confidence redundant item can be auto-sold");

        var ammoSwitch=SmartTradePolicy.BuildAcquisitionPlan(
            new SmartTradeContext{Balance=1000,CashReserve=0,StationIndex=10},
            new[]{A("smg","weapon",50,acquired:1,ammo:"smg")},
            new[]{O("odd","weapon",58,price:100,ammo:"odd",switchPenalty:10)},
            new[]{R("weapon",1,0,0.10)});
        assert(ammoSwitch.Lines.Count==0, "trade ammo ecosystem switch cost blocks marginal sidegrade");
        assert(ammoSwitch.Diagnostics.Any(x=>x.Code=="HOLD_SIDEGRADE" && x.OfferKey=="odd"), "trade preview explains rejected sidegrade");

        var shortage=SmartTradePolicy.BuildAcquisitionPlan(
            new SmartTradeContext{Balance=1000,CashReserve=0,StationIndex=1},
            Array.Empty<EquipmentAsset>(),
            new[]{O("wrench","tool",20,price:30,available:2)},
            new[]{R("tool",1,1)});
        assert(shortage.Lines.Sum(x=>x.Quantity)==2 && shortage.Lines.All(x=>x.Reason=="coverage-shortage"), "trade coverage shortage fills active plus reserve");
        assert(shortage.Diagnostics.Any(x=>x.Code=="BUY_COVERAGE" && x.OfferKey=="wrench"), "trade shortage emits explainable BUY_COVERAGE");

        var hysteresis=SmartTradePolicy.BuildAcquisitionPlan(
            new SmartTradeContext{
                Balance=1000,
                CashReserve=0,
                StationIndex=10,
                LastSoldStation=new Dictionary<string,int>(StringComparer.Ordinal){{"weapon",9}}
            },
            new[]{A("old","weapon",100,acquired:1,ammo:"x")},
            new[]{O("slightly","weapon",118,price:10,ammo:"x")},
            new[]{R("weapon",1,0,0.10)});
        assert(hysteresis.Lines.Count==0, "trade recent sale raises repurchase threshold");
        assert(hysteresis.Diagnostics.Any(x=>x.Code=="HOLD_COOLDOWN" && x.OfferKey=="slightly"), "trade preview explains repurchase hysteresis");

        var originPlan=SmartTradePolicy.BuildSalePlan(
            new SmartTradeContext{StoreBalance=1000,StationIndex=20},
            new[]{
                A("char-item","junk",1,acquired:1,origin:EquipmentOrigin.Character),
                A("sub-item","junk",2,acquired:1,origin:EquipmentOrigin.Submarine)
            },
            new[]{R("junk",0)});
        assert(originPlan.Lines.Any(x=>x.InstanceKey=="char-item" && x.Origin==EquipmentOrigin.Character), "trade preserves character sale origin");
        assert(originPlan.Lines.Any(x=>x.InstanceKey=="sub-item" && x.Origin==EquipmentOrigin.Submarine), "trade preserves submarine sale origin");

        assert(SmartTradePolicy.IsExactNativeSalePrefix(
            new[]{"a","b","c"},
            new[]{"b","a"}), "trade exact-prefix gate accepts same first-N instance set independent of planner order");
        assert(!SmartTradePolicy.IsExactNativeSalePrefix(
            new[]{"a","b","c"},
            new[]{"b"}), "trade exact-prefix gate rejects non-prefix planned instance");
        assert(!SmartTradePolicy.IsExactNativeSalePrefix(
            new[]{"a","b","c"},
            new[]{"a","c"}), "trade exact-prefix gate rejects gap inside native prefix");
        assert(!SmartTradePolicy.IsExactNativeSalePrefix(
            new[]{"a","b","c"},
            new[]{"a","a"}), "trade exact-prefix gate rejects duplicate planned instance");
        assert(!SmartTradePolicy.IsExactNativeSalePrefix(
            new[]{"a","b","c"},
            Array.Empty<string>()), "trade exact-prefix gate rejects empty sale group");

        var detOwned=new[]{A("b","tool",40,acquired:1),A("a","tool",30,acquired:1)};
        var detOffers=new[]{O("z","tool",90,price:100),O("y","tool",80,price:90)};
        var detReq=new[]{R("tool",1,1)};
        var detCtx=new SmartTradeContext{Balance=1000,CashReserve=0,StoreBalance=1000,StationIndex=10};
        string det1=Sig(SmartTradePolicy.BuildAcquisitionPlan(detCtx,detOwned,detOffers,detReq));
        string det2=Sig(SmartTradePolicy.BuildAcquisitionPlan(detCtx,detOwned,detOffers,detReq));
        assert(det1==det2, "trade acquisition ordering deterministic");

        var rng=new Random(1707);
        for(int caseNo=0;caseNo<2000;caseNo++)
        {
            int familyCount=rng.Next(1,6);
            var reqs=new List<EquipmentRequirement>();
            var owned=new List<EquipmentAsset>();
            var offers=new List<EquipmentOffer>();

            for(int f=0;f<familyCount;f++)
            {
                string family="f"+f;
                int active=rng.Next(0,5);
                int reserve=rng.Next(0,4);
                reqs.Add(R(family,active,reserve,0.05+rng.NextDouble()*0.25));

                int ownedCount=rng.Next(0,9);
                for(int i=0;i<ownedCount;i++)
                {
                    owned.Add(A(
                        "c"+caseNo+"-"+family+"-i"+i,
                        family,
                        rng.NextDouble()*150,
                        sell:rng.Next(0,800),
                        acquired:rng.Next(-5,caseNo%25+1),
                        ammo:rng.NextDouble()<0.45 ? "ammo"+rng.Next(0,4) : "",
                        used:rng.NextDouble()<0.10,
                        sellable:rng.NextDouble()>=0.08,
                        protect:rng.NextDouble()<0.06,
                        caps:rng.NextDouble()<0.35 ? "cap"+rng.Next(0,5) : "",
                        confidence:rng.NextDouble(),
                        origin:rng.Next(0,2)==0 ? EquipmentOrigin.Character : EquipmentOrigin.Submarine));
                }

                int offerCount=rng.Next(0,6);
                for(int i=0;i<offerCount;i++)
                {
                    offers.Add(O(
                        "c"+caseNo+"-"+family+"-o"+i,
                        family,
                        rng.NextDouble()*170,
                        price:rng.Next(1,1000),
                        available:rng.Next(1,5),
                        ammo:rng.NextDouble()<0.45 ? "ammo"+rng.Next(0,4) : "",
                        caps:rng.NextDouble()<0.35 ? "cap"+rng.Next(0,5) : "",
                        confidence:rng.NextDouble(),
                        switchPenalty:rng.NextDouble()*25));
                }
            }

            int sharedInitialBalance=rng.Next(0,5000);
            var sharedBuyContext=new SmartBuyContext
            {
                Profile=(SupplyProfile)rng.Next(0,3),
                Balance=sharedInitialBalance,
                DelegateDurableExecutionToTradePolicy=true
            };
            int sharedLiveBalance=rng.Next(0,Math.Max(1,sharedInitialBalance+1501));
            var sharedTradeContext=SmartTradePolicy.ContextFromSharedBudget(
                sharedBuyContext,
                sharedLiveBalance,
                rng.Next(0,3000),
                20);
            int expectedSharedReserve=sharedBuyContext.Balance-sharedBuyContext.SpendableBudget;
            assert(sharedTradeContext.CashReserve==expectedSharedReserve, "trade fuzz "+caseNo+" shared reserve exact");
            assert(sharedTradeContext.SpendableBudget==Math.Max(0,sharedLiveBalance-expectedSharedReserve), "trade fuzz "+caseNo+" shared spendable exact");

            var sharedFinalBuyContext=SmartTradePolicy.BuyContextFromSharedBudget(sharedBuyContext,sharedLiveBalance);
            assert(sharedFinalBuyContext.CashReserveOverride==expectedSharedReserve, "trade fuzz "+caseNo+" final replan reserve pinned");
            assert(sharedFinalBuyContext.SpendableBudget==Math.Max(0,sharedLiveBalance-expectedSharedReserve), "trade fuzz "+caseNo+" final replan spendable exact");
            assert(sharedFinalBuyContext.DelegateDurableExecutionToTradePolicy, "trade fuzz "+caseNo+" final replan durable delegation preserved");
            assert(sharedFinalBuyContext.AllowNewNovelTypes==sharedBuyContext.AllowNewNovelTypes, "trade fuzz "+caseNo+" final replan novelty freeze preserved");

            var ctx=new SmartTradeContext
            {
                Balance=rng.Next(0,5000),
                CashReserve=rng.Next(0,1500),
                StoreBalance=rng.Next(0,3000),
                StationIndex=20,
                SellCooldownStations=2,
                RepurchaseCooldownStations=2
            };

            var acquisition=SmartTradePolicy.BuildAcquisitionPlan(ctx,owned,offers,reqs);
            assert(acquisition.TotalCost<=ctx.SpendableBudget, "trade fuzz "+caseNo+" acquisition budget");
            assert(acquisition.RemainingSpendableBudget==ctx.SpendableBudget-acquisition.TotalCost, "trade fuzz "+caseNo+" acquisition accounting");
            assert(acquisition.Lines.All(x=>x.Quantity>0 && x.TotalCost==x.Quantity*x.UnitPrice), "trade fuzz "+caseNo+" positive exact buy lines");
            assert(acquisition.Diagnostics.All(x=>!string.IsNullOrWhiteSpace(x.Code)), "trade fuzz "+caseNo+" acquisition diagnostics have codes");
            assert(acquisition.Lines.Where(x=>x.Reason=="coverage-shortage").All(x=>acquisition.Diagnostics.Any(d=>d.Code=="BUY_COVERAGE" && d.OfferKey==x.OfferKey)), "trade fuzz "+caseNo+" coverage buys are explained");
            assert(acquisition.Lines.Where(x=>x.Reason=="upgrade").All(x=>acquisition.Diagnostics.Any(d=>d.Code=="BUY_UPGRADE" && d.OfferKey==x.OfferKey)), "trade fuzz "+caseNo+" upgrades are explained");

            var offeredByKey=offers.ToDictionary(x=>x.OfferKey,StringComparer.Ordinal);
            foreach(var g in acquisition.Lines.GroupBy(x=>x.OfferKey,StringComparer.Ordinal))
            {
                assert(offeredByKey.ContainsKey(g.Key), "trade fuzz "+caseNo+" buy references real offer");
                if(offeredByKey.ContainsKey(g.Key))
                {
                    assert(g.Sum(x=>x.Quantity)<=offeredByKey[g.Key].Available, "trade fuzz "+caseNo+" offer availability");
                }
            }

            var sale=SmartTradePolicy.BuildSalePlan(ctx,owned,reqs);
            assert(sale.TotalValue<=ctx.StoreBalance, "trade fuzz "+caseNo+" merchant balance");
            assert(sale.RemainingStoreBalance==ctx.StoreBalance-sale.TotalValue, "trade fuzz "+caseNo+" sale accounting");
            assert(sale.Lines.Select(x=>x.InstanceKey).Distinct(StringComparer.Ordinal).Count()==sale.Lines.Count, "trade fuzz "+caseNo+" no duplicate sale instances");
            assert(sale.Diagnostics.All(x=>!string.IsNullOrWhiteSpace(x.Code)), "trade fuzz "+caseNo+" sale diagnostics have codes");
            assert(sale.Lines.All(x=>sale.Diagnostics.Any(d=>d.Code=="SELL_REDUNDANT" && d.InstanceKey==x.InstanceKey)), "trade fuzz "+caseNo+" every sale is explained");

            var ownedByKey=owned.ToDictionary(x=>x.InstanceKey,StringComparer.Ordinal);
            assert(sale.Lines.All(x=>ownedByKey.ContainsKey(x.InstanceKey)), "trade fuzz "+caseNo+" sale references real instance");
            assert(sale.Lines.All(x=>{
                var a=ownedByKey[x.InstanceKey];
                return a.NativeSellable && !a.Protected && !a.UsedRecently && a.UtilityConfidence>=ctx.MinAutoSellConfidence && ctx.StationIndex-a.AcquiredStation>=ctx.SellCooldownStations && a.SellValue>0;
            }), "trade fuzz "+caseNo+" protected and cooldown invariants");

            var soldKeys=new HashSet<string>(sale.Lines.Select(x=>x.InstanceKey),StringComparer.Ordinal);
            var capabilityBefore=new HashSet<string>(owned.SelectMany(x=>x.CapabilityTags),StringComparer.Ordinal);
            var capabilityAfter=new HashSet<string>(
                owned.Where(x=>!soldKeys.Contains(x.InstanceKey)).SelectMany(x=>x.CapabilityTags),
                StringComparer.Ordinal);
            assert(capabilityBefore.SetEquals(capabilityAfter), "trade fuzz "+caseNo+" unique capability coverage preserved");

            string a1=Sig(acquisition);
            string a2=Sig(SmartTradePolicy.BuildAcquisitionPlan(ctx,owned,offers,reqs));
            assert(a1==a2, "trade fuzz "+caseNo+" acquisition deterministic");

            string s1=SaleSig(sale);
            string s2=SaleSig(SmartTradePolicy.BuildSalePlan(ctx,owned,reqs));
            assert(s1==s2, "trade fuzz "+caseNo+" sale deterministic");
        }
    }

    static string Sig(EquipmentAcquisitionPlan plan)
    {
        string lines=string.Join("|",plan.Lines.Select(x=>
            x.OfferKey+":"+x.Quantity+":"+x.Reason+":"+x.ReplacesInstanceKey+":"+x.TotalCost+":"+x.GainRatio.ToString("R")));
        string diagnostics=string.Join("|",plan.Diagnostics.Select(x=>
            x.Code+":"+x.Family+":"+x.InstanceKey+":"+x.OfferKey+":"+x.Reason+":"+x.GainRatio.ToString("R")));
        return lines+"||"+diagnostics;
    }

    static string SaleSig(EquipmentSalePlan plan)
    {
        string lines=string.Join("|",plan.Lines.Select(x=>
            x.InstanceKey+":"+x.Origin+":"+x.Value));
        string diagnostics=string.Join("|",plan.Diagnostics.Select(x=>
            x.Code+":"+x.Family+":"+x.InstanceKey+":"+x.Reason));
        return lines+"||"+diagnostics;
    }
}
