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
        int regular=100)
    {
        return new StockSignal
        {
            ItemId=id, Kind=kind, Owned=owned, ExistingTarget=target,
            Available=available, UnitPrice=price, RegularPrice=regular,
            IsNovelType=novel, EquipmentCompatible=compat, IsManualTarget=manual,
            LearnedAverageConsumption=avg, RecentPeakConsumption=peak, NearEmptyRate=near
        };
    }

    static PurchasePlan Plan(
        SupplyProfile profile,
        int balance,
        int ownedTotal,
        double routeRisk,
        StockSignal[] signals,
        double recentStress=0,
        double missionRisk=0)
    {
        return SmartBuyPolicy.BuildPlan(new SmartBuyContext
        {
            Profile=profile,
            Balance=balance,
            ManagedOwnedTotal=ownedTotal,
            RouteRisk=routeRisk,
            RecentOperationalStress=recentStress,
            MissionRisk=missionRisk
        }, signals);
    }

    static void Main()
    {
        Assert(new SmartBuyContext{Profile=SupplyProfile.Quick,Balance=100000}.SpendableBudget==40000, "quick reserves 60%");
        Assert(new SmartBuyContext{Profile=SupplyProfile.Standard,Balance=100000}.SpendableBudget==70000, "standard reserves 30%");
        Assert(new SmartBuyContext{Profile=SupplyProfile.Combat,Balance=100000}.SpendableBudget==90000, "combat reserves 10%");


        Assert(Math.Abs(SmartBuyPolicy.EstimateRouteRisk(new RouteRiskInput{
            SelectedConnectionDifficulty=80
        })-0.80)<1e-9, "selected route difficulty is used directly");

        var unselectedRoute=new RouteRiskInput{CurrentLevelDifficulty=20};
        foreach(var d in new[]{10.0,30.0,50.0,70.0}) unselectedRoute.ReachableConnectionDifficulties.Add(d);
        Assert(Math.Abs(SmartBuyPolicy.EstimateRouteRisk(unselectedRoute)-0.50)<1e-9, "unselected route uses 75th percentile reachable risk");

        Assert(Math.Abs(SmartBuyPolicy.EstimateRouteRisk(new RouteRiskInput{
            CurrentLevelDifficulty=40
        })-0.40)<1e-9, "current level is final route-risk fallback");

        Assert(Math.Abs(SmartBuyPolicy.EstimateRouteRisk(new RouteRiskInput{
            SelectedConnectionDifficulty=80,
            HasHuntingGrounds=true
        })-0.95)<1e-9, "hunting grounds adds bounded environmental pressure");

        var noDeficit=Plan(SupplyProfile.Standard,10000,100,0,new[]{S("fuel",SupplyKind.Critical,10,10)});
        Assert(noDeficit.Lines.Count==0, "repeated invocation without consumption buys nothing");

        var baseSignals=new[]{
            S("med",SupplyKind.Medical,0,10),
            S("ammo",SupplyKind.Ammo,0,10)
        };
        var lowRisk=Plan(SupplyProfile.Standard,100000,100,0,baseSignals);
        var routeRisk=Plan(SupplyProfile.Standard,100000,100,1,baseSignals);
        var stressRisk=Plan(SupplyProfile.Standard,100000,100,0,baseSignals,recentStress:1);
        var missionOnly=Plan(SupplyProfile.Standard,100000,100,0,baseSignals,missionRisk:1);

        Assert(routeRisk.Lines.Single(x=>x.ItemId=="med").Target > lowRisk.Lines.Single(x=>x.ItemId=="med").Target, "route risk raises medical target before mission acceptance");
        Assert(routeRisk.Lines.Single(x=>x.ItemId=="ammo").Target > lowRisk.Lines.Single(x=>x.ItemId=="ammo").Target, "route risk raises ammo target before mission acceptance");
        Assert(stressRisk.Lines.Single(x=>x.ItemId=="ammo").Target > lowRisk.Lines.Single(x=>x.ItemId=="ammo").Target, "recent operational stress raises relevant demand");
        Assert(routeRisk.ForecastRisk > missionOnly.ForecastRisk, "route signal outweighs optional mission signal");

        Assert(Math.Abs(missionOnly.ForecastRisk-0.10)<1e-9, "mission-only signal is capped to 10% of forecast");
        Assert(Math.Abs(routeRisk.ForecastRisk-0.55)<1e-9, "route-only signal carries primary 55% forecast weight");

        var route25=Plan(SupplyProfile.Standard,100000,100,.25,baseSignals);
        var route75=Plan(SupplyProfile.Standard,100000,100,.75,baseSignals);
        Assert(route75.Lines.Single(x=>x.ItemId=="med").Target >= route25.Lines.Single(x=>x.ItemId=="med").Target, "medical target is monotonic with route risk");
        Assert(route75.Lines.Single(x=>x.ItemId=="ammo").Target >= route25.Lines.Single(x=>x.ItemId=="ammo").Target, "ammo target is monotonic with route risk");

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
        Assert(learnedStress.ForecastRisk>0, "history alone can raise forecast before route/mission is known");

        var manual=Plan(SupplyProfile.Combat,100000,100,1,new[]{
            S("manual-ammo",SupplyKind.Ammo,0,20,manual:true)
        });
        Assert(manual.Lines.Single().Target==20, "manual target remains authoritative");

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
            double route=rng.NextDouble();
            double recent=rng.NextDouble();
            double mission=rng.NextDouble();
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
                    regular:rng.Next(1,6001)));
            }

            var ctx=new SmartBuyContext{
                Profile=profile,
                Balance=balance,
                ManagedOwnedTotal=ownedTotal,
                RouteRisk=route,
                RecentOperationalStress=recent,
                MissionRisk=mission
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

            if(profile==SupplyProfile.Quick)
            {
                Assert(p.Lines.All(x=>{
                    var z=byId[x.ItemId];
                    return !z.IsNovelType || z.Kind==SupplyKind.Critical || z.Kind==SupplyKind.Medical || z.Kind==SupplyKind.Tool;
                }),"fuzz "+caseNo+" quick mode blocks novel discretionary types");
            }

            if(ctx.InventoryPressure>=0.25)
            {
                Assert(!p.Lines.Any(x=>byId[x.ItemId].IsNovelType && byId[x.ItemId].Kind==SupplyKind.Material),"fuzz "+caseNo+" bloat blocks novel materials");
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

        if (failures>0) Environment.Exit(1);
    }
}
