# EA 1.46 / medical merchant isolated compatibility fix

**Scope**: Enhanced Armaments Workshop 2764968387, pkg 1.46 / target game 1.15.34.1; one existing NPC XML reference only. No new item prefab, no copied third-party mod assets in this deliverable, no change to installed Workshop/live game or Steam collection.

- [Exact failing Windows job](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48058360624/job/147449664122): startup observed and fresh campaign confirmed; no round marker. Six identical missing-prefab errors attributed to EA `merchantmedical` trying to spawn `scp_357mag`. This rules out this run, not all profiles or seeds.
- Compare raw filelist registrations (non-DLC): `NPCs/outpostnpcs.xml` (NPCSets) and `Weapons/Enhanced_Armaments.xml` (Item). In first file, `outpostnpcs1 → merchantmedical → ItemSet(commonness=0.3) → scp_python` has one outdated child `scp_357mag amount=6`; other sets unchanged. Second file's actual scp_python accepts `357ammo,revolverround`. `scp_357round` really exists in that same non-DLC file, has the `357ammo` tag and explicitly prefers the same scp_python container at min/max=6. The fix restores the existing in-game load-out intent; it neither defines ammunition nor invents a quantity.
- Queried declared XML files of all 23 active rich Workshop items, plus optional Anomalous Artefacts 1.0.53, directly in the permitted current Steam cache; only EA registered the stale reference, no external prefab `scp_357mag` was found. T.S.M's registered `npc/OutpostNpcsOver.xml` is an alternate `outpostnpcs1/merchantmedical` without that nested item, not a supplier. Thus T.S.M after EA can obscure that path; it is not a dependency or a fix. No-T.S.M variants can succeed on different randomized load-outs; no inference about a separate failure or all 13 combinations.
- Input version, registration, file bytes, intended prefab, tag, existing count, and exact path all fail closed on drift. Output differs by one identifier in one XML; no package load-order changes and no Workshop write-back. Source hash and patched content hash belong in the run receipt, since the profile XML alone is unchanged by sidecar injection.

## Run in the isolated CI fixture only

Copy `ea_merchant_compat.py` into scripts/. In the explicitly authorized compact patch trial, when `kind == "Workshop"` and `owner == "2764968387"`, after the normal `shutil.copytree(src, out / folder)` and before server startup:

```python
from ea_merchant_compat import patch_runner_copy

rec["ea_merchant_compat"] = patch_runner_copy(server, out / folder)
```

The `out / folder` is the just-created `RUNNER_TEMP/.../LocalMods/preplay_NNN` directory, not the Workshop cache. The tool only writes within this isolated boundary, default audit is read-only. The fixture creates one target item by native console only after the new trial round and its 20-second hold. Evidence requires the Lua item.created hook emitted after that command. Keep the existing strict runtime error classifier unchanged. Require exact 1.15.34.1 and actual round marker after fresh campaign, with no matching-prefab errors; if the failed run did not preserve its seed, repeat independent fresh-start seeds rather than claiming an exact-seed reproduction. Scope the static PASS and first runtime result separately.

Read-only: `python ea_merchant_compat.py --package /path/to/EA-1.46-copy`. No patched upstream XML was published. Synthetic regressions: `python -m unittest discover -s . -p test_ea_merchant_compat.py -v` (hash/registration/load-out, geometric boundary, and no mutation of source/manifest/weapon file).


## First instrumented attempt

[Run 48060348474](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48060348474) established the precise patched bytes, zero material runtime errors, new campaign and true Windows round. Direct Lua registry API instrumentation returned FAIL so the overall run rightly remained failed. The intact upstream metadata expectedhash emitted a mismatch warning because the copy was patched; this is not a stock package and is still not release installation evidence. The successor uses native spawn and observing item.created, an exact item check independent of the sampled merchant loadout.

## Checksum variant, not promoted

[Run 48061099309](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/48061099309) confirmed the Windows fresh round but native spawnitem declined scp_357round, alongside the stale stock manifest checksum warning. The follow-up updates only the manifest's verification metadata to the exact checksum AA3AB448A8717AAA7EA9E5385F10A04B already printed by the engine for the same patched bytes, and checks creation of both scp_python (package-load control) and scp_357round. A checksum mismatch or an uncreated item fails the test. No official installer or default profile uses the generated copy.

## 后续档案

原文件保留上述阶段观察。两档整树锁、中途 rich 失败、两档指定医疗商人成对实测及永久 SHA 收据见 [EA_MERCHANT_REPRO.md](EA_MERCHANT_REPRO.md)。不要把任一实验当成首发安装证据。
