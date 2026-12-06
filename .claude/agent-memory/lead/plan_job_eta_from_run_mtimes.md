---
name: plan-job-eta-from-run-mtimes
description: Referee job ETA must come from results.jsonl mtimes per run (e14 = 4.5 h/run, 6 runs), not a guess; and a time gate needs the stage to act on the board's main cause
metadata:
  type: feedback
---
ETA "~04:00" for job e14-v70-v69 was wrong: runs finish 13:02/17:35/22:06 PST (4.5 h each, Aleste 9900 s sets it), so 6 runs end ~11:40 PST; launch bead deferred to 04:30 would have gone ready mid-job.
Same PLAN: E536 gives e190 more time on Aleste, but v70 Aleste autopsy = via 25 of 36; whether e190 adds vias was left UNKNOWN by the builder → offline replay step (pcb-ziahv) gates the 13 h launch.

**Why:** a wrong ETA wastes a builder step; a time arm on a stage that can't touch the main cause wastes a 13 h job.
**How to apply:** each PLAN with a running job, `ls -l` the per-run results.jsonl, compute per-run time, set defers in ISO Z after the last run. Before a time-shift launch, check the receiving stage can close the board's dominant autopsy class ([[plan-fr-saves-only-at-end-static-split]]).

Update 12-05 (E575 run 2): the launcher's first out.log line gives eta_h_per_arm with arms in parallel; job ETA = the slowest arm (B 4.6 h), not the sum. I deferred the read to 07:30Z, job ended 21:00Z. At every PLAN run `tools/gpu-run --status` on the running job before trusting a deferred read date; rule at PLAN when the gate is numeric.
