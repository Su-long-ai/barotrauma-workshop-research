# More Content for Europa decision V2

Target: Barotrauma 1.15.34.1  
Workshop: 3696204435 — More Content for Europa

## Decision

**Tier: EXPERIMENTAL_CURRENT_CAMPAIGN_PASS / CONTENT_GENERATION_PENDING.**

More Content is no longer a static-only candidate. Direct current-version evidence shows that the selected MAIN V6 stack can create, start, save and reload a fresh campaign with More Content enabled.

It is not promoted to OPTIONAL yet because current public Home & Harbor issue reports still exist and the package has a large generated-world surface. The next gates are package-specific generation and submarine/outpost identity collision checks.

## Current campaign evidence

Run **47984794296**:
- Dedicated Server: **1.15.34.1**
- More Content loaded: yes
- MAIN V6 New Wrecks loaded: yes
- M&S loaded: **no**
- fresh campaign created: yes
- initial real round started: yes
- severe content/Lua errors: **0**
- campaign save written: yes
- second server process loaded the save: yes
- round auto-start after reload: yes
- campaign location restored: yes

Save artifact:
- file: `qyz-world-ci.save`
- size: 83,897 bytes
- SHA-256: `CB4CA029A0E421CFBE5B97EFA5AA9F3D29290C70AA9E719D75FD81392D2255B3`

No log line matching the current detector indicated a Home & Harbor/outpost/map/upgrade failure in this run.

Evidence:
- `cloud_more_content_campaign/MORE_CONTENT_CAMPAIGN_GATE.json`
- `cloud_more_content_campaign/PTY_MORE_CONTENT.json`
- `cloud_more_content_campaign/PTY_MORE_CONTENT_RELOAD.json`
- `cloud_more_content_campaign/SAVE_ARTIFACTS.json`

## What this does and does not prove

Closed:
- current package parses;
- fresh map/campaign object can be created;
- a real initial round can start;
- save serialization works;
- second-process campaign deserialization works.

Still open:
1. a More Content-specific outpost/beacon/wreck/module must be observed in real generation;
2. current .sub internal-name overlaps against New Wrecks / ADV / SOFA / BOS / T.S.M must be classified;
3. at least one multi-seed generation sample should exercise package-specific world content;
4. public DLC-specific issue reports remain a caution until the relevant generated-content paths are directly exercised.

## Promotion policy

If identity analysis is clean or orderable and package-specific generation succeeds without severe errors, promote toward an OPTIONAL world-bundle profile. Do not treat public Workshop claims alone as stronger than direct selected-stack runtime evidence, but do not ignore still-active DLC reports either.
