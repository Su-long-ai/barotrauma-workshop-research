# QYZ IO Storage AI Cache Bridge 0.1.0: sealed pre-release package

**Staged, not uploaded and not added to the collection.** This is the server-only Cache Bridge, not the [separate Quick Buy 1.9.6.3 public update](WORKSHOP_PUBLICATION_1_9_6_3_2026-12-17.md).

- Candidate source: PR #198 head `5ad193a1735781346007a6c2182bf1c4e16f7d29`; bridge source git blob `2179d132c0b699cea900336c947a114fe1b27514`. Native Windows DedicatedServer 1.15.40.0 reference executable SHA-256 `835c3c94dc9a0f0e492d464e1007105696cbbf7ba9c3c01b0ee91285b20ef484`. Build receipt SHA-256 `c4e5898092714b11f60250406ba430c23158c067f0ada9eb93e955dc4f319eda`.
- The archive contains exactly `filelist.xml`, `PluginInfo.xml` and `bin/QYZIOStorageAICacheBridge.dll`. The plugin declarations are server-side only for Linux and Windows; no test probe, private logs, game binaries, or third-party package bytes are included. The manifest only advances declared compatibility to 1.15.40.0; build input, binary, and plugin file are unchanged. Boot still requires the LuaCs server runtime plus IO Storage, and the relevant transitive Workshop dependencies are separate.
- Each hash was re-checked from the full staged archive, not inferred from branch names or sizes.

| Packaged file | SHA-256 |
| --- | --- |
| `filelist.xml` | `06045bb8a7a03e4bf770b69a983e43b361776aed838797728eb76d97b6806528` |
| `PluginInfo.xml` | `212557b4ff4458ce4389dc155bcea31d3004feef2bbdb1be934b94c665ce9310` |
| `bin/QYZIOStorageAICacheBridge.dll` | `430422344f4487ceab3a2eebe3344edd9c8d6be6dc22bad465b98ae35acf3b0d` |
| Whole ZIP | `e76581841c190c4acd3c6ae0d3271678ccf6d62633c54d7f74818c36b264ec2b` |

The [native component matrix](https://github.com/Su-long-ai/barotrauma-workshop-research/actions/runs/50070398774) independently shows 11/11 cases successful, including 500,000/12-bot pure bump and 1,000,000/12-bot adaptive. Its separate resource-soak and campaign-persistence jobs were skipped in this specific run; earlier runs are separate evidence. This is not the combined collection's R21/R23 gate or an owner Steam item/read-back. The existing release plan requires exact composition qualification before publishing/binding this support package. No collection write, normal game operation, or graphical acceptance was attempted.
