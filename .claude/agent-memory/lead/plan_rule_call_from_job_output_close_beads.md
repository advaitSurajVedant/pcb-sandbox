---
name: plan-rule-call-from-job-output-close-beads
description: When a builder replay job finished between steps and its out.log/info JSON already decides the pre-registered CALL, the lead rules it at PLAN, stops the exp, closes both beads and hands the builder the next test (E536 → E537, 11-14)
metadata:
  type: feedback
---
If a diag/replay job ended and its own output (out.log, *_info.json, autopsy before/after) already answers the
pre-registered CALL, rule it at PLAN: `lab.py exp stop` with the numbers, close the read bead and the gated launch
bead (close the read bead first; bd refuses to close a blocked bead), and spec the next test the same PLAN.

**Why:** 11-14 E536: e190 replay out.log said kept 0 of 36 (no_path 35) = NOTHING; waiting for the builder to write
replay.md would have spent a builder step on a known answer. The NOTHING also repeats E435/E265: the autopsy's
"via" cause on Aleste has no legal path under the real gap, so finisher-time levers fail there.

**How to apply:** check `tools/gpu-run --status <job>` and the job's output files at PLAN for any running builder job;
next test on the same stored board reuses its runs/builder/<exp>/replay/ copy (E537 own-finisher replay).
