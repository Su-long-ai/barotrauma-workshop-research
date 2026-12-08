# Dependency scope semantics fix

Priority audits do not download every known manifest/external target. A known dependency that is outside the current partial target set is now recorded as DependencyScopeIncomplete rather than a false HARD_DEPENDENCY_GAP.

Full scope remains strict: if no listed alternative dependency is successfully audited, the root remains a real hard dependency gap.

This fixes the false red seen in the priority rerun after d40 while preserving the zero-gap result from the authoritative 275-target scope=all run.
