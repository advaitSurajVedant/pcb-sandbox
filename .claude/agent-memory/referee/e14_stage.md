---
name: e14-stage
description: pcb-ke52 (E161) e14 = 6 s/connection, 4 h cap: CUT 10-27 08:15 (metrics, PROTOCOL §19, tests green, canaries 29/29); NEXT RELEASES line step
metadata:
  type: project
---
Done in the cut step: EVALUATOR e14, PROTOCOL §19, test_budget autouse e13 fixture (e13 tests pin e13), pin_e13.py rerun,
pytest -q eval green, canaries 29/29. NEXT (separate RELEASES-only step, after the driver commits): append
`e14 <release commit> <approved commit b2a68b42> comms/rfc/2026-10-27-e14-release.md` to eval/RELEASES (no scoring in
that step), then v40 x3 under e14 via gpu-run AFTER job e13-v41-20261027-020609 ends (pcb-3zp4); then close pcb-ke52.
