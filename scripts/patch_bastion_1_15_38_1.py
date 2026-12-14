#!/usr/bin/env python3
import pathlib,re,sys

root=pathlib.Path(sys.argv[1])
vault=root/'CSharp/Shared/VaultStock.cs'
cabin=root/'CSharp/Shared/CabinLayout.cs'
routing=root/'CSharp/Shared/StorageRouting.cs'

def rw(p, fn):
    s=p.read_text(encoding='utf-8-sig')
    n=fn(s)
    if n==s:
        raise SystemExit(f'no change applied to {p}')
    p.write_text(n,encoding='utf-8')

def patch_vault(s):
    bind_old='Bind(typeof(Item), "Load", nameof(Read), false, new[]{ typeof(ContentXElement), typeof(Submarine), typeof(IdRemap), typeof(bool) });'
    bind_new='Bind(typeof(Item), "Load", nameof(Read), false, new[]{ typeof(ContentXElement), typeof(Submarine), typeof(IdRemap), typeof(bool), typeof(bool) });'
    if bind_old not in s: raise SystemExit('VaultStock Item.Load hook anchor missing')
    s=s.replace(bind_old,bind_new)

    old='var obj=Item.Load(new ContentXElement(prefab.ContentPackage,xml),box.Submarine,IdRemap.DiscardId,deferPropertyEvents: GameMain.NetworkMember?.IsServer == true);'
    new='''var load5=typeof(Item).GetMethod("Load",new[]{typeof(ContentXElement),typeof(Submarine),typeof(IdRemap),typeof(bool),typeof(bool)});
                var load4=typeof(Item).GetMethod("Load",new[]{typeof(ContentXElement),typeof(Submarine),typeof(IdRemap),typeof(bool)});
                var load=load5 ?? load4 ?? throw new MissingMethodException("Compatible Barotrauma.Item.Load not found");
                var loadArgs=load5!=null
                    ? new object[]{new ContentXElement(prefab.ContentPackage,xml),box.Submarine,IdRemap.DiscardId,GameMain.NetworkMember?.IsServer == true,false}
                    : new object[]{new ContentXElement(prefab.ContentPackage,xml),box.Submarine,IdRemap.DiscardId,GameMain.NetworkMember?.IsServer == true};
                var obj=(Item)load.Invoke(null,loadArgs);'''
    if old not in s: raise SystemExit('VaultStock Item.Load creation anchor missing')
    return s.replace(old,new)

def patch_cabin(s):
    old='AccessTools.Method(typeof(Item),"Load",new[]{typeof(ContentXElement),typeof(Submarine),typeof(IdRemap),typeof(bool)})'
    new='AccessTools.Method(typeof(Item),"Load",new[]{typeof(ContentXElement),typeof(Submarine),typeof(IdRemap),typeof(bool),typeof(bool)})'
    if old not in s: raise SystemExit('CabinLayout Item.Load patch anchor missing')
    return s.replace(old,new)

def patch_routing(s):
    pat=re.compile(
        r'AccessTools\.Method\(typeof\(Barotrauma\.PerkBehaviors\.SpawnItemPerk\),\s*"SpawnItem",\s*'
        r'new\[\]\s*\{\s*typeof\(ItemPrefab\),\s*typeof\(int\),\s*typeof\(Submarine\),\s*'
        r'typeof\(Identifier\),\s*typeof\(Identifier\),\s*typeof\(bool\),\s*typeof\(bool\)\s*\}\)')
    repl=('AccessTools.Method(typeof(AutoItemPlacer), "SpawnInSuitableContainers", '
          'new[] { typeof(ItemPrefab), typeof(int), typeof(Submarine), typeof(Identifier), '
          'typeof(Identifier), typeof(bool), typeof(bool) })')
    n,count=pat.subn(repl,s)
    if count!=1: raise SystemExit(f'StorageRouting SpawnItem anchor count={count}')
    return n

rw(vault,patch_vault)
rw(cabin,patch_cabin)
rw(routing,patch_routing)
print('BASTION_1_15_38_1_COMPAT_PATCH_APPLIED')
