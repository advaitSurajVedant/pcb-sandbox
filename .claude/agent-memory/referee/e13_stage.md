---
name: e13-stage
description: pcb-d7l7 e13 (time budget per board) STAGED 10-25, RFC open; what the bump needs
metadata:
  type: project
---
STEP 1 DONE 10-25: e13 staged inert (budget.live() = EVALUATOR >= e13; EVALUATOR still e12). Files: eval/budget.py,
eval/budget_records/{dev-v2-rs2,place-v2-rs2}.json (required_all from rs2 manifests), hooks in run_suite (row budget_s),
place_suite (cfg suite/hidden_budget), holdout.py (case_budget), holdout_place.py. RFC comms/rfc/2026-10-25-e13-release.md.
- Pins: runs/referee/pcb-d7l7/pin_e13.py (rerun after any eval/ edit; after the bump edits to metrics.py/PROTOCOL.md put
  them in runs/referee/pcb-d7l7/extra_files.json and fix the "not in want" assert).
- Bash harness refuses python heredocs with braces+quotes, and `python3 file`; use `uv run python file` or the Edit tool.
- NEXT after VERSION=e13: cut-evaluator-release, RELEASES-only step, 3 v40 dev-v2 runs (hours; Aleste 83 min) detached,
  autopsy each, scoreboard/reports/e13-champion.md. Then pcb-v5qq (v49 screen) is unblocked.
