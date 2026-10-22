---
name: review-repoint-live-metric-to-measured-gap
description: REVIEW of a measure-then-lever task: the "live" metric named before the data may target no gap; re-point it to the measured top gaps, checked on the chosen test boards
metadata:
  type: feedback
---
When a builder task's PART 1 measures gaps (ours vs designer) and PART 2's "live if metric X moves 20%" was written
before the data, check X against PART 1 at REVIEW: in tidy-small (pcb-7rus, 2026-10-22) the spec named m1/m4, but m4
(on-axis) had no gap (ours was better), and m5 (side by side, the top gap overall) was REVERSED on the 3 rendered test
boards (ours above the designer). Re-pointed PART 2 to vias + bends via a bead note.
**Why:** a lever judged on a number with no gap on its test boards can't show "live", and a builder step is wasted.
**How to apply:** at REVIEW print the test boards' rows (python one-liner on metrics.jsonl) per number, and append a
ruling naming the target numbers and boards before the next builder step. Related: [[plan-test-lever-inertness-before-building]].
