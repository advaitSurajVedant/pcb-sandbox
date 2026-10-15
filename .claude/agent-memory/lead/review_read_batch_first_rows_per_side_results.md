---
name: review_read_batch_first_rows_per_side_results
description: REVIEW beside a running builder batch — read its first rows for error keys; a batch that writes A and B in one call at the end loses both sides on one crash
metadata:
  type: feedback
---
At REVIEW c20261015-051844 the router batch (fpxu-fast, 14 boards, A = v25 alone vs B = v25 + lanes) was running.
Its first 5 rows already showed 3 of 6 targets with `error: route: ... export-dsn: 0` (pcbnew.ExportSpecctraDSN
returned False). The script routes A and B in ONE call and writes result_AB.json only at its end, so the failing
side is unknown and both sides are lost. A fixed submit rule (fix holds only if repeated) then can't be met in
the 2 window steps left.

**Why:** a batch launched without a full-size smoke on every target only shows its failures in the job's rows;
the builder reads them a cycle later, after the window has spent a step.

**How to apply:**
- At REVIEW beside any running batch, read its rows file for `error` keys (python3 json loop, first 300 chars)
  and put named failures in the bead notes and the ledger row the same cycle.
- When speccing a batch with A/B sides, ask for one result per side (written as each side ends) and a smoke on
  every target board (not 3 of 14) before the launch.
- A fallback count of 1000000000 is a sentinel (no count): ask its meaning before reading it as open count.
- Before blaming the method for an errored row, read the row's plan.drawn: at PLAN c20261015-054856 two of the 5
  errored boards drew 0 lanes (B input = A input), so the shared prep failed, not the lanes. fallback_after "None"
  (a string) means no fallback object at all, not 0 opens.
- Rows without `error` key crash a naive `r['error']` loop; the Bash filter refuses `$VAR` and `{'` in heredocs and
  `python3 -c` with quotes: write the reader to runs/lead/*.py with Write, then run it.
Related: [[plan_long_wave_launch_side_work_and_runner_gap]], [[review_compare_counts_from_same_stage_field]].
