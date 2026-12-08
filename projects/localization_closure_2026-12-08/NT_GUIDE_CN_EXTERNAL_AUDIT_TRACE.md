# Neurotrauma Guide external CN audit intake

Candidate Workshop: 3723353679
Root: 3689560523

Reason for intake:
- Steam page explicitly declares the root as required.
- Community author states the package is a Simplified-Chinese translation with manual proofreading.
- Root itself already contains partial Simplified Chinese, but current closure reports substantial unique-key drift and hard-coded UI strings.

Acceptance criteria:
1. actual package downloads and parses;
2. root + patch composed key coverage materially exceeds the root-only coverage;
3. placeholder parity remains safe;
4. patch does not inject gameplay definitions/code unexpectedly;
5. hard-coded root Lua UI remains separately reviewed rather than being hidden by XML coverage.
