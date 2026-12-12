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
    old='Item.Load(new ContentXElement(prefab.ContentPackage,xml),box.Submarine,IdRemap.DiscardId,deferPropertyEvents: GameMain.NetworkMember?.IsServer == true)'
    new='Item.Load(new ContentXElement(prefab.ContentPackage,xml),box.Submarine,IdRemap.DiscardId,deferPropertyEvents: GameMain.NetworkMember?.IsServer == true, deferAlwaysContainedItemSpawns: false)'
    if old not in s: raise SystemExit('VaultStock Item.Load anchor missing')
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
