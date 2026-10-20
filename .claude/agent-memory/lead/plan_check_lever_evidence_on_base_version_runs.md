---
name: plan-check-lever-evidence-on-base-version-runs
description: Before speccing a change on version B from a lesson measured on version A's runs (e.g. "the first pass eats 214-235 s"), check the number on B's stored Referee runs first
metadata:
  type: feedback
---
A lever's evidence must come from the base version's own runs. At PLAN c20261016-000437 I specced fr-keepout-v33
(stop Freerouting's first pass early, base v30) from v32's table, whose "214-235 s" came from runs of v25's command.
On v30 r1 the near boards finished that pass in 2-70 s and had 206-274 s left; the builder's precheck closed it
negative after 1 step (cheap only because the spec had a precheck).

**Why:** a lever borrowed from another base wastes a 2-step block and a window step.
**How to apply:** at PLAN, one jq over the base version's Referee results.jsonl for the lever's field (time:
`candidate_info.reroute.remaining_s`, `candidate_info.total_s`) on the target boards before writing the spec; keep
a no-routing precheck as step 1 anyway. Related: [[plan-cluster-from-stored-routes-rescored]].

2nd use (PLAN c20261016-011333), two stored-run checks that set the plan in minutes:
- Two branch versions screened (v30, v31): set differences of their clean boards (v31 not v30 = 5, v30 not v31 = 4,
  union 45) made the merge the next version. Read both raw results.jsonl when the 2nd job exits, before the word.
- A "re-route / retry" lever: group the stored rows by `sha256.placed` across runs (place-v2 rows.jsonl). Under e9
  the pin repeated the same open count on the same bytes in 4 runs, so only new placed bytes can move a count.
  Script pattern: runs/lead/plan-011333/{cmp,place_spread}.py (the Bash filter blocks inline python with f-strings
  and `$d` loops: write a file).

3rd use (PLAN c20261016-061442): a sibling version passed its screen while its confirm ran (v34 = v30 + v31's
switches). The waiting step's targets were from v30's runs; 3 of 6 were already clean in v34 r1. Re-order the step's
PART 1 targets by the likely-next-best's stored run (bead note), keep the base rule ("on v34 only if confirmed").

4th (REVIEW c20261016-174558): a learned head's output must OVERLAP the failures it is to fix. pcb-ksyd's PART 1
(opens inside predicted bundles, stored v34 runs) gave 0 on all 3 large targets, so the builder closed without a
fast loop. For a model-driven step, spec PART 1 as "count target failures the model's output touches; 0 = close".

5th (REVIEW c20261020-164026): a builder's NAMED change can duplicate a parked stage. pcb-n67j named "--fb-ripup"
(grid rip-up per open) = v28's router/fr_keepout/ripup.py (flag repair.RIPUP, negative). Before the build: rg the
router for the lever's kind (RIPUP, *_ripup), then read the OFF run's candidate.log stage dicts ("fr_ripup":
attempts, kept, "stopped": "time") on the targets: v34's own rip-up kept 0 on 2, never ran on 2 (no time). Bead
note = reuse the module, name a time reserve, park clause "0 kept on all targets".
