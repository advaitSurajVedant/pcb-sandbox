---
name: plan-fast-loop-read-runtime-vs-suite-first
description: Before ruling on a builder fast loop, compare each row's total_s with the same board's suite runtime_s; 2x or more = VOID (contention), not "no lever"
metadata:
  type: feedback
---
Before a builder fast loop's pre-ruled read (register / "no lever"), compare every row's runtime with the same
board's runtime_s in the base version's suite rows (runs/eval/<line>@vN-eX-rK/<suite>/results.jsonl). If they run
2x or more slower, the read is VOID by CPU contention: time-capped stages (Freerouting, a retry's time guard) cut
short, clean controls lose opens. Re-rule it as a foreground stored-state check with an unbinding budget plus suite
time arithmetic, not a close.

**Why:** pcb-oz62 v43-fast (10-22): 11 processes on CPUs 0-7,16-23 beside the Referee's job ran 2-4x slow (Hort
480 s vs 226-254, srambo 372 vs 101); 74Logic and dropbot (clean in all 3 v40 runs) lost 12/27 opens; the retry's
try 2 was skipped for time on the 2 failing Hort runs, so the lever never acted. My PART 4 had no VOID clause.

**How to apply:** when speccing a fast loop, cap concurrent runs near 5 beside a Referee job, and write a VOID
clause (runtime over 1.5x the suite's, or a clean control lost). Related: [[plan-reopen-rerun-beside-job-needs-control-void-clause]], [[plan-time-share-arithmetic-then-park-and-wait]].
