---
name: plan-peek-partial-screen-left-reasons-pick-cluster
description: PLAN for a core/milestone step while the Referee's screen runs: peek its partial rows + per-board summary lines, sum the left-reasons, spec the step at the dominant cluster
metadata:
  type: feedback
---
When the Referee's screen of the line's version is half done and the builder step must be picked now, peek its
worktree rows (runs/wt/<job>/runs/eval/<ver>-r1/<suite>/, read_run + clean_set, plus the router's summary line per
board in s0/candidate.log) and SUM the left/handed-off reasons over all boards seen.

**Why:** bcvs step 8 (2026-10-23): my lean from the builder's 2 boards was "exit-check time slice for NRC2016"; the
30-board peek showed core_time_limit = 2,161 of 2,480 left connections and large boards worse than v40, so the step
became core speed (which also covers the NRC case). One script, ~2 calls; label it informational.

**How to apply:** script at runs/lead/<cycle>/peek_*.py (Write it; heredocs with quotes in f-strings are refused by
the guard), per-board lines to a .txt, ≤20 lines printed. Put the numbers in the bead's "Why" so the builder sees them.
Related: [[plan-peek-mid-confirm-run-before-last-launch]].
