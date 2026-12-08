# Performance G6 station-transition receipt contract

Performance/infrastructure candidates that are part of a campaign-facing default must satisfy the repository G6 rule on the exact final composition.

A passing performance receipt must cover two consecutive transitions when used for release promotion:

A station -> travel -> B station -> save -> clean exit -> second process reload -> depart B -> travel -> C station.

In addition to the repository-wide G6 fields, performance receipts record lifecycle/resource deltas so a transition that technically completes but leaks tasks, threads or memory cannot be mistaken for a stability pass.

Required JSON fields for `status=PASS`:
- exact game version, profile hash and content/order hash;
- candidate registry IDs present in the exact profile;
- A/B/C location identities;
- first and second real `Round started` markers;
- arrival at B and C;
- save path/hash after B;
- second-process reload of that exact save;
- vessel identity before/after reload when applicable;
- state-preservation checks for mission/economy/reputation/inventory;
- no material errors;
- process responsive after each barrier;
- thread/task/working-set measurements at start, after B reload, and after C;
- no unexplained monotonic thread/task growth;
- freeze witness reference if a stall occurred.

G6 evidence never substitutes for client render/FPS/input gates.
