using System;
using System.Collections.Generic;
using System.Linq;
using QYZ.QuickBuyAll.V16;

static class T
{
    static int failures;

    static void Assert(bool condition, string name)
    {
        if (!condition)
        {
            failures++;
            Console.Error.WriteLine("FAIL " + name);
        }
        else if (!name.StartsWith("fuzz ", StringComparison.Ordinal))
        {
            Console.WriteLine("PASS " + name);
        }
    }

    static StockSignal S(
        string id,
        SupplyKind kind,
        int owned,
        int target,
        int available=100,
        int price=100,
        bool novel=false,
        bool compat=false,
        bool manual=false,
        double avg=0,
        double peak=0,
        double near=0,
        int regular=100,
        StockBehavior behavior=StockBehavior.Consumable,
        double effectiveOwned=-1,
        int coverage=0,
        int spare=0,
        double loss=0,
        int inCart=0)
    {
        return new StockSignal
        {
            ItemId=id, Kind=kind, Behavior=behavior, Owned=owned, ExistingTarget=target,
            EffectiveOwned=effectiveOwned, CoverageTarget=coverage, FixedSpareTarget=spare,
            DurableLossEma=loss, InCart=Math.Max(0,inCart),
            Available=available, UnitPrice=price, RegularPrice=regular,
            IsNovelType=novel, EquipmentCompatible=compat, IsManualTarget=manual,
            LearnedAverageConsumption=avg, RecentPeakConsumption=peak, NearEmptyRate=near
        };
    }

    static PurchasePlan Plan(
        SupplyProfile profile,
        int balance,
        int ownedTotal,
        double environmentRisk,
        StockSignal[] signals,
        double recentStress=0,
        bool delegateDurable=false,
        bool allowNewNovelTypes=true)
    {
        return SmartBuyPolicy.BuildPlan(new SmartBuyContext
        {
            Profile=profile,
            Balance=balance,
            ManagedOwnedTotal=ownedTotal,
            DepartureEnvironmentRisk=environmentRisk,
            RecentOperationalStress=recentStress,
            DelegateDurableExecutionToTradePolicy=delegateDurable,
            AllowNewNovelTypes=allowNewNovelTypes
        }, signals);
    }

    static void Main()
    {
        Assert(new SmartBuyContext{Profile=SupplyProfile.Quick,Balance=100000}.SpendableBudget==40000, "quick reserves 60%");
        Assert(new SmartBuyContext{Profile=SupplyProfile.Standard,Balance=100000}.SpendableBudget==70000, "standard reserves 30%");
        Assert(new SmartBuyContext{Profile=SupplyProfile.Combat,Balance=100000}.SpendableBudget==90000, "combat reserves 10%");


        var dockEnv=new DepartureEnvironmentInput{CurrentLevelDifficulty=20};
        foreach(var d in new[]{10.0,30.0,50.0,70.0}) dockEnv.ReachableConnectionDifficulties.Add(d);
        Assert(Math.Abs(SmartBuyPolicy.EstimateDepartureEnvironmentRisk(dockEnv)-0.425)<1e-9, "dock-time environment uses reachable distribution without route selection");

        var dockEnvHunt=new DepartureEnvironmentInput{CurrentLevelDifficulty=20,ReachableHuntingGroundConnections=2};
        foreach(var d in new[]{10.0,30.0,50.0,70.0}) dockEnvHunt.ReachableConnectionDifficulties.Add(d);
        Assert(Math.Abs(SmartBuyPolicy.EstimateDepartureEnvironmentRisk(dockEnvHunt)-0.475)<1e-9, "reachable hunting grounds add only aggregate local pressure");

        Assert(Math.Abs(SmartBuyPolicy.EstimateDepartureEnvironmentRisk(new DepartureEnvironmentInput{
            CurrentLevelDifficulty=40
        })-0.40)<1e-9, "current level is final dock-time fallback");

        var noDeficit=Plan(SupplyProfile.Standard,10000,100,0,new[]{S("fuel",SupplyKind.Critical,10,10)});
        Assert(noDeficit.Lines.Count==0, "repeated invocation without consumption buys nothing");

        var baseSignals=new[]{
            S("med",SupplyKind.Medical,0,10),
            S("ammo",SupplyKind.Ammo,0,10)
        };
        var lowRisk=Plan(SupplyProfile.Standard,100000,100,0,baseSignals);
        var environmentRisk=Plan(SupplyProfile.Standard,100000,100,1,baseSignals);
        var stressRisk=Plan(SupplyProfile.Standard,100000,100,0,baseSignals,recentStress:1);

        Assert(environmentRisk.Lines.Single(x=>x.ItemId=="med").Target > lowRisk.Lines.Single(x=>x.ItemId=="med").Target, "dock-time environment raises medical target without route selection");
        Assert(environmentRisk.Lines.Single(x=>x.ItemId=="ammo").Target > lowRisk.Lines.Single(x=>x.ItemId=="ammo").Target, "dock-time environment raises ammo target without route selection");
        Assert(stressRisk.Lines.Single(x=>x.ItemId=="ammo").Target > lowRisk.Lines.Single(x=>x.ItemId=="ammo").Target, "recent operational stress raises relevant demand");
        Assert(Math.Abs(environmentRisk.ForecastRisk-0.40)<1e-9, "environment-only signal carries secondary 40% forecast weight");
        Assert(Math.Abs(stressRisk.ForecastRisk-0.60)<1e-9, "recent stress is primary 60% forecast weight");

        var env25=Plan(SupplyProfile.Standard,100000,100,.25,baseSignals);
        var env75=Plan(SupplyProfile.Standard,100000,100,.75,baseSignals);
        Assert(env75.Lines.Single(x=>x.ItemId=="med").Target >= env25.Lines.Single(x=>x.ItemId=="med").Target, "medical target is monotonic with dock-time environment risk");
        Assert(env75.Lines.Single(x=>x.ItemId=="ammo").Target >= env25.Lines.Single(x=>x.ItemId=="ammo").Target, "ammo target is monotonic with dock-time environment risk");

        var safeLowBloat=Plan(SupplyProfile.Standard,100000,100,0,new[]{
            S("critical-safe",SupplyKind.Critical,0,20),
            S("medical-safe",SupplyKind.Medical,0,20)
        });
        var safeHighBloat=Plan(SupplyProfile.Standard,100000,7000,0,new[]{
            S("critical-safe",SupplyKind.Critical,0,20),
            S("medical-safe",SupplyKind.Medical,0,20)
        });
        Assert(safeHighBloat.Lines.Single(x=>x.ItemId=="critical-safe").Target == safeLowBloat.Lines.Single(x=>x.ItemId=="critical-safe").Target, "inventory bloat never cuts critical safety target");
        Assert(safeHighBloat.Lines.Single(x=>x.ItemId=="medical-safe").Target == safeLowBloat.Lines.Single(x=>x.ItemId=="medical-safe").Target, "inventory bloat never cuts medical safety target");

        var learnedStress=Plan(SupplyProfile.Standard,100000,100,0,new[]{
            S("med-hot",SupplyKind.Medical,0,20,avg:12,peak:18,near:.8),
            S("ammo-hot",SupplyKind.Ammo,0,20,avg:10,peak:16,near:.7)
        });
        Assert(learnedStress.RecentOperationalStress>0.50, "v1.5 consumption history derives recent stress without new telemetry");
        Assert(learnedStress.ForecastRisk>0, "history alone can raise forecast before route or mission selection is known");

        var manual=Plan(SupplyProfile.Combat,100000,100,1,new[]{
            S("manual-ammo",SupplyKind.Ammo,0,20,manual:true)
        });
        Assert(manual.Lines.Single().Target==20, "manual target remains authoritative");

        var durableCovered=Plan(SupplyProfile.Standard,100000,100,1,new[]{
            S("wrench",SupplyKind.Tool,6,0,behavior:StockBehavior.Durable,coverage:4,spare:2)
        });
        Assert(durableCovered.Lines.Count==0, "durable gear at coverage plus spare does not rebuy");

        var delegatedDurable=Plan(SupplyProfile.Standard,100000,100,0,new[]{
            S("delegated-wrench",SupplyKind.Tool,0,0,behavior:StockBehavior.Durable,coverage:4,spare:1),
            S("delegated-med",SupplyKind.Medical,0,5)
        },delegateDurable:true);
        Assert(!delegatedDurable.Lines.Any(x=>x.ItemId=="delegated-wrench"), "v1.7 mode prevents v1.6 from emitting durable purchase lines");
        Assert(delegatedDurable.Lines.Any(x=>x.ItemId=="delegated-med"), "v1.7 durable delegation leaves consumable purchasing active");

        var durableMissing=Plan(SupplyProfile.Standard,100000,100,1,new[]{
            S("wrench",SupplyKind.Tool,5,0,behavior:StockBehavior.Durable,coverage:4,spare:2)
        });
        Assert(durableMissing.Lines.Single().Quantity==1 && durableMissing.Lines.Single().Target==6, "durable deficit buys only missing coverage/spare");

        var durableCondition=Plan(SupplyProfile.Standard,100000,100,1,new[]{
            S("welder",SupplyKind.Tool,5,0,behavior:StockBehavior.Durable,effectiveOwned:4.2,coverage:4,spare:2)
        });
        Assert(durableCondition.Lines.Single().Quantity==2, "condition-weighted durable stock can trigger replacement without treating charge as consumption");

        var durableRiskLow=Plan(SupplyProfile.Standard,100000,100,0,new[]{
            S("dive-suit",SupplyKind.Critical,4,0,behavior:StockBehavior.Durable,coverage:6,spare:1)
        });
        var durableRiskHigh=Plan(SupplyProfile.Standard,100000,100,1,new[]{
            S("dive-suit",SupplyKind.Critical,4,0,behavior:StockBehavior.Durable,coverage:6,spare:1)
        });
        Assert(durableRiskLow.Lines.Single().Target==durableRiskHigh.Lines.Single().Target, "durable target is not inflated by combat/environment risk");

        var durableLoss=Plan(SupplyProfile.Standard,100000,100,0,new[]{
            S("scooter",SupplyKind.Tool,3,0,behavior:StockBehavior.Durable,coverage:3,spare:1,loss:.6)
        });
        Assert(durableLoss.Lines.Single().Target==6, "confirmed durable loss EMA adds small bounded reserve");

        var durableLossCapped=Plan(SupplyProfile.Standard,100000,100,0,new[]{
            S("scooter",SupplyKind.Tool,3,0,behavior:StockBehavior.Durable,coverage:3,spare:1,loss:9)
        });
        Assert(durableLossCapped.Lines.Single().Target==7, "durable loss reserve is hard capped");

        var durableBloat=Plan(SupplyProfile.Standard,100000,7000,0,new[]{
            S("tool-bloat",SupplyKind.Tool,3,0,behavior:StockBehavior.Durable,coverage:4,spare:3)
        });
        Assert(durableBloat.Lines.Single().Target==4, "extreme inventory bloat removes optional durable spares but never required coverage");

        var durableHistoryOnly=Plan(SupplyProfile.Standard,100000,100,0,new[]{
            S("durable-hot",SupplyKind.Tool,0,0,behavior:StockBehavior.Durable,coverage:2,spare:1,avg:50,peak:80,near:1)
        });
        Assert(Math.Abs(durableHistoryOnly.RecentOperationalStress)<1e-9, "durable pseudo-consumption never feeds consumable stress forecast");

        var novelRequiredDurable=Plan(SupplyProfile.Standard,100000,100,0,new[]{
            S("modded-suit",SupplyKind.Utility,0,0,novel:true,behavior:StockBehavior.Durable,coverage:2,spare:1)
        });
        Assert(novelRequiredDurable.Lines.Single().Quantity==3, "novel durable with explicit coverage need is not suppressed as random novelty");

        var novelUnneededDurable=Plan(SupplyProfile.Standard,100000,100,0,new[]{
            S("novel-gadget",SupplyKind.Utility,0,0,novel:true,behavior:StockBehavior.Durable,coverage:0,spare:0)
        });
        Assert(novelUnneededDurable.Lines.Count==0, "novel durable without coverage need is not collected");

        var staleLegacyDurable=Plan(SupplyProfile.Standard,100000,100,0,new[]{
            S("legacy-tool",SupplyKind.Tool,0,99,behavior:StockBehavior.Durable,coverage:0,spare:0,avg:50,peak:80,near:1)
        });
        Assert(staleLegacyDurable.Lines.Count==0, "durable goods ignore stale consumable targets when no explicit coverage exists");

        var bloat=Plan(SupplyProfile.Standard,100000,2500,0,new[]{
            S("novel-mat-a",SupplyKind.Material,0,20,novel:true),
            S("novel-mat-b",SupplyKind.Material,0,20,novel:true),
            S("known-mat",SupplyKind.Material,0,20,novel:false)
        });
        Assert(!bloat.Lines.Any(x=>x.ItemId.StartsWith("novel-mat")), "bloated inventory blocks novel materials");
        Assert(bloat.Lines.Any(x=>x.ItemId=="known-mat"), "bloated inventory does not erase learned known material need");

        var equipment=Plan(SupplyProfile.Combat,100000,100,1,new[]{
            S("compatible-ammo",SupplyKind.Ammo,0,20,novel:true,compat:true),
            S("wrong-ammo-a",SupplyKind.Ammo,0,20,novel:true,compat:false),
            S("wrong-ammo-b",SupplyKind.Ammo,0,20,novel:true,compat:false)
        });
        Assert(equipment.Lines.Any(x=>x.ItemId=="compatible-ammo"), "installed equipment compatible ammo is selected");
        Assert(!equipment.Lines.Any(x=>x.ItemId.StartsWith("wrong-ammo")), "unrelated novel ammo is rejected when compatible ammo exists");

        var fallback=Plan(SupplyProfile.Standard,100000,100,0,new[]{
            S("fallback-a",SupplyKind.Ammo,0,20,novel:true,compat:false,price:90),
            S("fallback-b",SupplyKind.Ammo,0,20,novel:true,compat:false,price:100),
            S("fallback-c",SupplyKind.Ammo,0,20,novel:true,compat:false,price:110)
        });
        Assert(fallback.Lines.Count(x=>x.ItemId.StartsWith("fallback"))<=1, "no equipment match allows at most one conservative novel ammo fallback");

        var frozenNovelty=Plan(SupplyProfile.Standard,100000,100,0,new[]{
            S("existing-novel-mat",SupplyKind.Material,0,10,novel:true,inCart:3),
            S("new-novel-mat",SupplyKind.Material,0,10,novel:true),
            S("existing-novel-ammo",SupplyKind.Ammo,1,4,novel:true),
            S("new-novel-ammo",SupplyKind.Ammo,0,4,novel:true)
        },allowNewNovelTypes:false);
        Assert(frozenNovelty.Lines.Any(x=>x.ItemId=="existing-novel-mat"), "station-frozen novelty still tops up already chosen material");
        Assert(frozenNovelty.Lines.Any(x=>x.ItemId=="existing-novel-ammo"), "station-frozen novelty still tops up already chosen ammo");
        Assert(!frozenNovelty.Lines.Any(x=>x.ItemId=="new-novel-mat"), "station-frozen novelty blocks new material type on repeated F8");
        Assert(!frozenNovelty.Lines.Any(x=>x.ItemId=="new-novel-ammo"), "station-frozen novelty blocks new ammo type on repeated F8");

        var materialPortfolioCap=Plan(SupplyProfile.Standard,100000,100,0,new[]{
            S("mat-a",SupplyKind.Material,1,2,novel:true),
            S("mat-b",SupplyKind.Material,1,2,novel:true),
            S("mat-c",SupplyKind.Material,1,2,novel:true),
            S("mat-d",SupplyKind.Material,1,2,novel:true),
            S("mat-new",SupplyKind.Material,0,2,novel:true)
        });
        Assert(materialPortfolioCap.Lines.Any(x=>x.ItemId=="mat-a"), "existing novel material remains top-up eligible at portfolio cap");
        Assert(!materialPortfolioCap.Lines.Any(x=>x.ItemId=="mat-new"), "four stocked novel material types consume standard portfolio cap");

        var ammoPortfolioCap=Plan(SupplyProfile.Standard,100000,100,0,new[]{
            S("ammo-existing",SupplyKind.Ammo,1,4,novel:true,compat:false),
            S("ammo-new",SupplyKind.Ammo,0,4,novel:true,compat:false)
        });
        Assert(ammoPortfolioCap.Lines.Any(x=>x.ItemId=="ammo-existing"), "existing unmatched novel ammo remains top-up eligible");
        Assert(!ammoPortfolioCap.Lines.Any(x=>x.ItemId=="ammo-new"), "stocked unmatched novel ammo consumes conservative fallback slot");

        var poverty=Plan(SupplyProfile.Standard,1000,100,0,new[]{
            S("critical",SupplyKind.Critical,0,5,price:100),
            S("material",SupplyKind.Material,0,5,price:100)
        });
        Assert(poverty.TotalCost<=700, "budget truncation respects standard reserve");
        Assert(poverty.Lines.First().ItemId=="critical", "insufficient funds prioritize critical stock");

        var sale=Plan(SupplyProfile.Standard,100000,100,0,new[]{
            S("sale-tool",SupplyKind.Tool,0,2,price:50,regular:100),
            S("normal-tool",SupplyKind.Tool,0,2,price:50,regular:50)
        });
        Assert(sale.Lines.First().ItemId=="sale-tool", "sale advantage breaks otherwise equal priority");

        var deterministicSignals=new[]{
            S("b",SupplyKind.Tool,0,2,price:100),
            S("a",SupplyKind.Tool,0,2,price:100)
        };
        var deterministicA=Plan(SupplyProfile.Standard,100000,100,0,deterministicSignals);
        var deterministicB=Plan(SupplyProfile.Standard,100000,100,0,deterministicSignals);
        Assert(string.Join(",",deterministicA.Lines.Select(x=>x.ItemId))==string.Join(",",deterministicB.Lines.Select(x=>x.ItemId)), "plan ordering is deterministic");


        // Seeded randomized invariant pass: exercises thousands of mixed inventory/store states.
        var rng=new Random(1606);
        for(int caseNo=0;caseNo<2000;caseNo++)
        {
            var profile=(SupplyProfile)rng.Next(0,3);
            int balance=rng.Next(0,250000);
            int ownedTotal=rng.Next(0,7000);
            double environment=rng.NextDouble();
            double recent=rng.NextDouble();
            var signals=new List<StockSignal>();
            int n=rng.Next(1,36);
            bool forceCompatNovelAmmo=(caseNo%7)==0;

            for(int i=0;i<n;i++)
            {
                var kind=(SupplyKind)rng.Next(0,7);
                bool novel=rng.NextDouble()<0.35;
                bool compat=rng.NextDouble()<0.20;
                if(forceCompatNovelAmmo && i==0)
                {
                    kind=SupplyKind.Ammo;
                    novel=true;
                    compat=true;
                }
                int target=rng.Next(0,121);
                int owned=rng.Next(0,141);
                bool isManual=rng.NextDouble()<0.10;
                bool durable=rng.NextDouble()<0.18;
                int coverage=durable ? rng.Next(0,12) : 0;
                int spare=durable ? rng.Next(0,4) : 0;
                double effective=durable && rng.NextDouble()<0.6 ? rng.NextDouble()*Math.Max(1,owned) : -1;
                signals.Add(S(
                    "case"+caseNo+"-item"+i,
                    kind,
                    owned,
                    target,
                    available:rng.Next(0,121),
                    price:rng.Next(1,5001),
                    novel:novel,
                    compat:compat,
                    manual:isManual,
                    avg:rng.NextDouble()*12,
                    peak:rng.NextDouble()*20,
                    near:rng.NextDouble(),
                    regular:rng.Next(1,6001),
                    behavior:durable?StockBehavior.Durable:StockBehavior.Consumable,
                    effectiveOwned:effective,
                    coverage:coverage,
                    spare:spare,
                    loss:durable?rng.NextDouble()*1.5:0));
            }

            bool allowNewNovelTypes=rng.NextDouble()>=0.30;
            var ctx=new SmartBuyContext{
                Profile=profile,
                Balance=balance,
                ManagedOwnedTotal=ownedTotal,
                DepartureEnvironmentRisk=environment,
                RecentOperationalStress=recent,
                AllowNewNovelTypes=allowNewNovelTypes
            };
            var p=SmartBuyPolicy.BuildPlan(ctx,signals);
            Assert(p.ForecastRisk>=0 && p.ForecastRisk<=1,"fuzz "+caseNo+" forecast risk bounded");
            Assert(p.TotalCost<=ctx.SpendableBudget,"fuzz "+caseNo+" budget never exceeded");
            Assert(p.RemainingSpendableBudget==ctx.SpendableBudget-p.TotalCost,"fuzz "+caseNo+" budget accounting exact");
            Assert(p.Lines.All(x=>x.Quantity>0 && x.TotalCost==x.Quantity*x.UnitPrice),"fuzz "+caseNo+" positive/exact line costs");
            Assert(p.Lines.Select(x=>x.ItemId).Distinct(StringComparer.Ordinal).Count()==p.Lines.Count,"fuzz "+caseNo+" no duplicate purchase lines");

            var byId=signals.ToDictionary(x=>x.ItemId,StringComparer.Ordinal);
            Assert(p.Lines.All(x=>byId.ContainsKey(x.ItemId) && x.Quantity<=byId[x.ItemId].Available),"fuzz "+caseNo+" stock availability respected");
            Assert(p.Lines.Where(x=>byId[x.ItemId].IsManualTarget).All(x=>x.Target==byId[x.ItemId].ExistingTarget),"fuzz "+caseNo+" manual targets preserved");
            Assert(p.Lines.Where(x=>byId[x.ItemId].Behavior==StockBehavior.Durable && !byId[x.ItemId].IsManualTarget).All(x=>x.Target>=byId[x.ItemId].CoverageTarget),"fuzz "+caseNo+" durable required coverage never undercut");

            if(!ctx.AllowNewNovelTypes)
            {
                Assert(!p.Lines.Any(x=>{
                    var z=byId[x.ItemId];
                    return z.IsNovelType &&
                           (z.Owned+z.InCart)<=0 &&
                           (z.Kind==SupplyKind.Material || z.Kind==SupplyKind.Ammo);
                }),"fuzz "+caseNo+" station-frozen novelty blocks fresh ammo/material types");
            }

            if(profile==SupplyProfile.Quick)
            {
                Assert(p.Lines.All(x=>{
                    var z=byId[x.ItemId];
                    return !z.IsNovelType ||
                           z.Kind==SupplyKind.Critical ||
                           z.Kind==SupplyKind.Medical ||
                           z.Kind==SupplyKind.Tool ||
                           (z.Behavior==StockBehavior.Durable && z.CoverageTarget>0);
                }),"fuzz "+caseNo+" quick mode blocks novel discretionary types");
            }

            if(ctx.InventoryPressure>=0.25)
            {
                Assert(!p.Lines.Any(x=>
                {
                    var z=byId[x.ItemId];
                    return z.IsNovelType &&
                           z.Kind==SupplyKind.Material &&
                           (z.Owned+z.InCart)<=0 &&
                           !(z.Behavior==StockBehavior.Durable && z.CoverageTarget>0);
                }),"fuzz "+caseNo+" bloat blocks novel materials except explicit durable coverage");
            }

            bool anyCompatNovelAmmo=signals.Any(x=>x.IsNovelType && x.Kind==SupplyKind.Ammo && x.EquipmentCompatible && x.Available>0);
            if(anyCompatNovelAmmo)
            {
                Assert(!p.Lines.Any(x=>byId[x.ItemId].IsNovelType && byId[x.ItemId].Kind==SupplyKind.Ammo && !byId[x.ItemId].EquipmentCompatible),"fuzz "+caseNo+" compatible ammo excludes unrelated novel ammo");
            }

            var p2=SmartBuyPolicy.BuildPlan(ctx,signals);
            string sig1=string.Join("|",p.Lines.Select(x=>x.ItemId+":"+x.Quantity+":"+x.Target+":"+x.TotalCost));
            string sig2=string.Join("|",p2.Lines.Select(x=>x.ItemId+":"+x.Quantity+":"+x.Target+":"+x.TotalCost));
            Assert(sig1==sig2,"fuzz "+caseNo+" deterministic");
        }

        TradePolicyTests.Run(Assert);

        if (failures>0) Environment.Exit(1);
    }
}
