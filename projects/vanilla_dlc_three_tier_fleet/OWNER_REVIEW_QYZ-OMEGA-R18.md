# QYZ-OMEGA Owner Review R18

Status: **OWNER_REVIEW_READY / STATIC_MASTER_PASS / NO_RUNTIME_TESTS**

## Current artifact

- Desktop: `C:\Users\33086\Desktop\QYZ-OMEGA_OWNER_REVIEW_R18.sub`
- Game submarine directory: `D:\Steam\steamapps\common\Barotrauma\Submarines\QYZ-OMEGA_OWNER_REVIEW_R18.sub`
- SHA256: `82314f301a8479587f9768d70993b751ebb9c58458c48750e1667abe76cbee9d`
- Physical envelope: **103.69 m × 16.80 m**
- Tier 3 Attack; recommended crew 8–16
- Dependencies: Vanilla + Home & Harbor Expansion

## Visual design

R18 is based on the mature official `DAVDisproportionateEscalation` bow/stern engineering language, with an original five-deck QYZ flagship core and five-to-three-deck transition shoulders.

The design was repeatedly rendered with the external real-sprite QYZ Viewer. R1–R9 were rejected for box-like, disconnected or over-repetitive shell language. R10–R17 converged the mother-hull splice, five-deck core, systems, wiring, AI routing and damage-control layers. R17/R18 passed assistant visual review before owner review.

## Static master gate

All checks PASS:

- scope-aware entity IDs/references, including linked official turret namespace
- 390/390 main-sub wires have exactly two endpoints
- 5/5 linked-turret wires have exactly two endpoints
- 40 real ULD = 480 cargo
- >=2556 known fixed-storage slots
- one conventional reactor + one Singularity reactor + three stabilizers
- 12 batteries; 4 oxygen generators
- two large engines + one plasma thruster
- >=8 ballast pumps + 12 small sump pumps + 16 water detectors
- 24 diving-suit lockers + 12 oxygen shelves + 24 extinguishers
- 16 actual mounted weapons
- 4 docking/hatch interfaces
- 2 navigation terminals with manual mutually exclusive main/backup helm failover
- 6 cargo spawn points
- central AI path graph connected to both official-end path graphs
- no custom-core invulnerability
- exact UTF-8 name, current dimensions, cargo metadata and DLC dependency metadata
- inherited mother-hull preview removed

Evidence: `evidence/QYZ_OMEGA_R18_MASTER_RECEIPT.json`.

## Remaining gate

No Barotrauma client, editor, Dedicated Server, campaign, save/reload, Endgame Fit or graphical runtime acceptance has been executed on R18.

Because the hull is 103.69 m wide, the official >80 m design warning is expected. This is not treated as a hard load/save/build failure; **Endgame Fit remains explicitly untested** and must be evaluated only after owner design acceptance.

Next action: owner opens R18 in the game/editor and accepts or rejects the design. Runtime testing remains blocked until explicit acceptance.
