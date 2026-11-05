# Builder handoff (informational): pcb-vbgsd (E360 step 3, partial) still in progress
- Job e360-20261104-165434 still running (23 of 68 rows at 17:15). No gate call yet.
- Partial read of 11 paired boards: runs/builder/e360/partial.txt (script scripts/e360_partial.py).
  - Mean capped coverage SW1T .507 vs RES .491; RES lower on 6, higher on 4, equal on PICA.
  - Biggest drops: RZA1 .294->.219, FreeSmartEEG .548->.457.
  - noMgSame is 0 for all failed legs in both arms, so it does not measure the own-bundle class.
    Failed mm sits in noMgOther / neither: RES loses wires to other nets' space, not to its own later legs.
  - RES lay is slower on 5 boards (RZA1 217->354 s).
- Next: poll `tools/gpu-run --status e360-20261104-165434`. When ended, run the full 34-board read
  with the real same_bundle_other_net_legs reader (E348), pooled side-by-side, lay secs, clearance on the 4 gate
  boards; give the pass/fail call with numbers in the bead notes (runs/builder/e360/read.txt, <= 40 lines).
- E360 step 3 logged. Bead left open.
