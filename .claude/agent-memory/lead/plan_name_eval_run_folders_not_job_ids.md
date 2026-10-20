---
name: plan-name-eval-run-folders-not-job-ids
description: When a bead reads stored suite runs, name the runs/eval/<run id> folders (the first argument in the job's cmd.txt), not job ids; runs/jobs/<job> holds only logs
metadata:
  type: feedback
---
A spec that points a builder at stored runs must name the folders that hold boards: runs/eval/<run id>/<suite>/<board>/
(placed.kicad_pcb, routed.kicad_pcb, routed.required.json, summary.json) and <run id>/<suite>/rows.jsonl.
The job folder runs/jobs/<job id>/ holds only cmd.txt, out.log, exit_code. The run id is cmd.txt's first argument
(e.g. job pin34-js5-r3-20261016-202122 -> runs/eval/joint-search-v5-place-v2-rs-e9-pin34-r3). A screen job's run is "-r1".

**Why:** pcb-3i4h (pin-rows step 1, PLAN c20261020-031346) said "pin34-js5-r1/r2, find by the same prefix"; no such
folders exist, r1 was the screen job, and nothing under runs/jobs/ has boards. Caught at PLAN c20261020-084515 with
4 calls (find runs -name '*js5*'; cat cmd.txt; ls runs/eval/<id>).

**How to apply:** before a bead names stored runs, `ls -d runs/eval/<line>*` and put the exact paths in the spec.
Fastest lookup: rg the RUNS constant in the last step's script (scripts/pin_rows_check.py line 15). STATUS.md still
names js-v5's runs by job id, so I nearly repeated this at PLAN c20261020-085330 (caught by one ls).
