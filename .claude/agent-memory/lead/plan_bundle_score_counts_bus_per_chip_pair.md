---
name: plan-bundle-score-counts-bus-per-chip-pair
description: autopsy bundles counts a daisy-chained bus once per chip pair (Aleste MA0-6 in 15 bundles, loss 14537 vs 6023 once); E254 planned on the inflated number and stopped
metadata:
  type: project
---
The 8.5 bundle score (tools/autopsy.py bundles) gives each bundle its nets' whole side-by-side length, so a bus that
passes many chips is counted once per neighbouring chip pair. Aleste v40 e14-c2: 70 bundles, 40 distinct net sets,
/RAM/MA0-6 in 15 bundles (575 designer vs 155 ours each); loss 14537 mm summed per bundle, 6023 once per net set.
E254 (Aleste ribbon finisher) was planned on "75% of the gap is Aleste" and stopped at part A (24 of 170 opens in a
bundle): Aleste's loss is in routed wires not kept together, not in opens.

**Why:** a board ranking by lost bundle mm steered the main bet to the wrong target.
**How to apply:** before ranking boards/bundles by lost mm, count each net once (RFC 2026-10-30 asks the tool to);
and check whether a loss is in opens or in routed wires before planning a finisher for it. Diagnose E255 splits it
into other-layer / apart / open. Also: an empty gpu-run out.log is not a stuck job for eval/jobs/aa_runs.py; its
results go to runs/wt/<job>/runs/eval/<id>/<suite>/results.jsonl (count lines). Related: [[plan-bundle-gap-one-board-aim-there]].
