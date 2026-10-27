---
name: e14-stage
description: pcb-ke52 (E161) e14 = 6 s/connection, 4 h cap: staged inert 10-27, RFC open; condition held in v40 e13 runs
metadata:
  type: project
---
Condition HELD (Aleste, 120-channel free-path opens at ceiling in all 3 e13 runs). Staged: eval/budget.py (rate by release,
rec_path -> <suite>-e14.json), 2 e14 records, test_budget e14 test, test_p1_release list edit, pin via
runs/referee/pcb-ke52/pin_e13.py (rerun after any eval/ edit). RFC comms/rfc/2026-10-27-e14-release.md has "Release: e14".
NEXT: confirm full `pytest -q eval` green (slow, ~5+ min, run via tools/q in background); PROTOCOL.md/metrics.EVALUATOR
stay e13 until eval/VERSION = e14 (then cut-evaluator-release: EVALUATOR e14, PROTOCOL §, RELEASES line, 3 v40 runs).
bd pcb-ke52 stays open until released + first run launched.
