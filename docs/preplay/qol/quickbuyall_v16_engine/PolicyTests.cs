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
        else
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

    static PurchasePlan Plan(SupplyProfile profile, int balance, int ownedTotal, double risk, params StockSignal[] signals)
    {
        return SmartBuyPolicy.BuildPlan(new SmartBuyContext
        {
            Profile=profile,
            Balance=balance,
            ManagedOwnedTotal=ownedTotal,
            MissionRisk=risk
        }, signals);
    }

    static void Main()
    {
        Assert(new SmartBuyContext{Profile=SupplyProfile.Quick,Balance=100000}.SpendableBudget==40000, "quick reserves 60%");
        Assert(new SmartBuyContext{Profile=SupplyProfile.Standard,Balance=100000}.SpendableBudget==70000, "standard reserves 30%");
        Assert(new SmartBuyContext{Profile=SupplyProfile.Combat,Balance=100000}.SpendableBudget==90000, "combat reserves 10%");

        var noDeficit=Plan(SupplyProfile.Standard,10000,100,0,S("fuel",SupplyKind.Critical,10,10));
        Assert(noDeficit.Lines.Count==0, "repeated invocation without consumption buys nothing");

        var lowRisk=Plan(SupplyProfile.Standard,100000,100,0,
            S("med",SupplyKind.Medical,0,10),
            S("ammo",SupplyKind.Ammo,0,10));
        var highRisk=Plan(SupplyProfile.Standard,100000,100,1,
            S("med",SupplyKind.Medical,0,10),
            S("ammo",SupplyKind.Ammo,0,10));
        Assert(highRisk.Lines.Single(x=>x.ItemId=="med").Target > lowRisk.Lines.Single(x=>x.ItemId=="med").Target, "mission risk raises medical target");
        Assert(highRisk.Lines.Single(x=>x.ItemId=="ammo").Target > lowRisk.Lines.Single(x=>x.ItemId=="ammo").Target, "mission risk raises ammo target");

        var manual=Plan(SupplyProfile.Combat,100000,100,1,
            S("manual-ammo",SupplyKind.Ammo,0,20,manual:true));
        Assert(manual.Lines.Single().Target==20, "manual target remains authoritative");

        var bloat=Plan(SupplyProfile.Standard,100000,2500,0,
            S("novel-mat-a",SupplyKind.Material,0,20,novel:true),
            S("novel-mat-b",SupplyKind.Material,0,20,novel:true),
            S("known-mat",SupplyKind.Material,0,20,novel:false));
        Assert(!bloat.Lines.Any(x=>x.ItemId.StartsWith("novel-mat")), "bloated inventory blocks novel materials");
        Assert(bloat.Lines.Any(x=>x.ItemId=="known-mat"), "bloated inventory does not erase learned known material need");

        var equipment=Plan(SupplyProfile.Combat,100000,100,1,
            S("compatible-ammo",SupplyKind.Ammo,0,20,novel:true,compat:true),
            S("wrong-ammo-a",SupplyKind.Ammo,0,20,novel:true,compat:false),
            S("wrong-ammo-b",SupplyKind.Ammo,0,20,novel:true,compat:false));
        Assert(equipment.Lines.Any(x=>x.ItemId=="compatible-ammo"), "installed equipment compatible ammo is selected");
        Assert(!equipment.Lines.Any(x=>x.ItemId.StartsWith("wrong-ammo")), "unrelated novel ammo is rejected when compatible ammo exists");

        var fallback=Plan(SupplyProfile.Standard,100000,100,0,
            S("fallback-a",SupplyKind.Ammo,0,20,novel:true,compat:false,price:90),
            S("fallback-b",SupplyKind.Ammo,0,20,novel:true,compat:false,price:100),
            S("fallback-c",SupplyKind.Ammo,0,20,novel:true,compat:false,price:110));
        Assert(fallback.Lines.Count(x=>x.ItemId.StartsWith("fallback"))<=1, "no equipment match allows at most one conservative novel ammo fallback");

        var poverty=Plan(SupplyProfile.Standard,1000,100,0,
            S("critical",SupplyKind.Critical,0,5,price:100),
            S("material",SupplyKind.Material,0,5,price:100));
        Assert(poverty.TotalCost<=700, "budget truncation respects standard reserve");
        Assert(poverty.Lines.First().ItemId=="critical", "insufficient funds prioritize critical stock");

        var sale=Plan(SupplyProfile.Standard,100000,100,0,
            S("sale-tool",SupplyKind.Tool,0,2,price:50,regular:100),
            S("normal-tool",SupplyKind.Tool,0,2,price:50,regular:50));
        Assert(sale.Lines.First().ItemId=="sale-tool", "sale advantage breaks otherwise equal priority");

        var deterministicA=Plan(SupplyProfile.Standard,100000,100,0,
            S("b",SupplyKind.Tool,0,2,price:100),
            S("a",SupplyKind.Tool,0,2,price:100));
        var deterministicB=Plan(SupplyProfile.Standard,100000,100,0,
            S("b",SupplyKind.Tool,0,2,price:100),
            S("a",SupplyKind.Tool,0,2,price:100));
        Assert(string.Join(",",deterministicA.Lines.Select(x=>x.ItemId))==string.Join(",",deterministicB.Lines.Select(x=>x.ItemId)), "plan ordering is deterministic");

        if (failures>0) Environment.Exit(1);
    }
}
