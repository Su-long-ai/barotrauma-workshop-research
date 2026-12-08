# Route State — <ROUTE_NAME>

Updated: YYYY-MM-DD  
Game version: 1.15.34.1  
Owner / agent:  
Branch:  
Baseline commit:  

## 1. Scope

What this route owns, what it does not own, and upstream/downstream dependencies.

## 2. Current decision

| Candidate / profile | Route status | Release activation | Global status | Reason |
|---|---|---|---|---|
| | ROUTE_MAIN / OPTIONAL / EXPERIMENTAL / HOLD | RELEASE_DEFAULT / NOT_DEFAULT | GLOBAL_READY / BLOCKED / PENDING | |

Keep ROUTE_MAIN, RELEASE_DEFAULT and GLOBAL_READY separate. Never infer one from another.

## 3. Completed this round

List concrete source/package/runtime work completed. Include changed behavior, not only “audited”.

## 4. Evidence

| Gate | Target version | Environment | Profile SHA256 | Result | Evidence path |
|---|---|---|---|---|---|
| Metadata | | | N/A | | |
| Static XML / dependencies / overrides | | | | | |
| Build / compile | | | | | |
| Dedicated Server start | | | | | |
| Round-start / lifecycle | | | | | |
| Windows client | | | | | |
| Gameplay / save / reload | | | | | |
| Chinese / visual | | | | | |
| Performance / multiplayer | | | | | |

Use PASS only for the exact test shown. If profile contents change, compare SHA256 and mark old runtime evidence STALE when it no longer matches.

## 5. Blockers

| Blocker | Impact | Evidence | Exit condition | Owner |
|---|---|---|---|---|
| | | | | |

## 6. Next executable actions

1. 
2. 
3. 

Order by value and dependency. Each action must be directly executable.

## 7. Changed files

| Path | Purpose | Commit |
|---|---|---|
| | | |

## 8. Handoff

What the next agent should read first and the exact first action to continue without repeating work.
