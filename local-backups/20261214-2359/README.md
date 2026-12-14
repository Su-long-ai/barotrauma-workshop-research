# Local shutdown backup — 2026-12-14 23:59 +08:00

Exact git format-patch --binary backups of local commits not patch-equivalent to current remote product branches.

- 0139b36 — QYZ OMEGA R39/R40 runtime .sub files, builders, validators, static evidence.
- 8b93c4b2 — performance stability gate/protocol/resource-soak probe changes.
- 6b2d156a — performance G6 harness, save inspector, protocol/transition/server probes and workflow changes.

Restore with git am <patch-file>, or inspect/apply selectively.

Already present on GitHub separately:
- backup/local-sync-20261214-qba-buildfix (4d8067a)
- backup/local-sync-20261214-r21-cache (358486f)
- QBA virtual-cache local head is patch-contained by remote feature/qba-virtual-cache-20261214.
- The local QYZ OMEGA cloud-workflow patch is patch-contained by newer remote agent/qyz-omega-2026-12-12.
