using System;
using System.Linq;
using System.Reflection;
using Barotrauma;
using Barotrauma.Items.Components;

public static class BastionApiSurfaceProbe
{
    private static string Sig(MethodBase m)
    {
        string vis = m.IsPublic ? "public" : m.IsFamily ? "protected" : m.IsPrivate ? "private" : "nonpublic";
        string pars = string.Join(", ", m.GetParameters().Select(p =>
            $"{p.ParameterType.FullName} {p.Name}{(p.IsOptional ? "=" + (p.DefaultValue ?? "null") : "")}"));
        return $"{vis} {(m.IsStatic ? "static " : "")}{m.DeclaringType?.FullName}.{m.Name}({pars})";
    }

    private static void Dump(Type t, params string[] names)
    {
        Console.WriteLine($"TYPE {t?.FullName ?? "<null>"}");
        if (t == null) { return; }
        var methods=t.GetMethods(BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance|BindingFlags.Static)
            .Where(m => names.Length==0 || names.Any(n => string.Equals(m.Name,n,StringComparison.Ordinal)))
            .OrderBy(m=>m.Name,StringComparer.Ordinal)
            .ThenBy(m=>m.GetParameters().Length);
        foreach(var m in methods) Console.WriteLine("  "+Sig(m));
    }

    public static int Main()
    {
        Assembly asm=typeof(Item).Assembly;
        Console.WriteLine("ASSEMBLY "+asm.FullName);
        Dump(typeof(Item),"Load","OnMapLoaded");
        Dump(typeof(Submarine),"Load");
        Dump(typeof(SubmarineInfo),"GetPrice");
        Dump(typeof(Character),"SpawnInventoryItems");
        Dump(typeof(Deconstructor),"PutItemsToLinkedContainer");
        Dump(typeof(MapEntity),"UpdateAll");

        foreach(string name in new[]{
            "Barotrauma.PerkBehaviors.SpawnItemPerk",
            "Barotrauma.SpawnItemPerk",
            "Barotrauma.Items.Components.SpawnItemPerk"
        })
        {
            Type t=asm.GetType(name,false);
            if(t!=null){Dump(t,"SpawnItem");break;}
        }

        Console.WriteLine("ALL_TYPES_CONTAINING_SPAWNITEMPERK");
        foreach(Type t in asm.GetTypes().Where(t=>t.FullName?.IndexOf("SpawnItemPerk",StringComparison.OrdinalIgnoreCase)>=0))
            Dump(t,"SpawnItem");
        return 0;
    }
}
