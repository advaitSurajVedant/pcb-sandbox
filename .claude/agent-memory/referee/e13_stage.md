---
name: e13-stage
description: pcb-d7l7 e13 (time budget per board): release edits DONE 10-26 step 2; RELEASES line + 3 v40 runs next
metadata:
  type: project
---
STEP 2 DONE 10-26 (uncommitted until the driver commits): EVALUATOR=e13, PROTOCOL.md §18, test_p1_release/test_holdout
edits, repin via runs/referee/pcb-d7l7/pin_e13.py (+extra_files.json = PROTOCOL.md, metrics.py; test_holdout.py in FILES).
pytest eval green, canaries 29/29 under e13, budget check ok.
- NEXT step 3: RELEASES-only step: line `e13 <release commit> <approved commit 029fb548> comms/rfc/2026-10-25-e13-release.md`
  (release commit = the driver's commit of step 2; get with git log). Then 3 v40 dev-v2 runs under e13 (hours; Aleste 83 min)
  detached via tools/gpu-run (alone in its call), autopsy each, scoreboard/reports/e13-champion.md. Then pcb-v5qq / pcb-eq5p.
- Bash harness refuses python heredocs/`cat <<` with braces+quotes and `cd x && sed relative`; use Edit/Write/Read.
