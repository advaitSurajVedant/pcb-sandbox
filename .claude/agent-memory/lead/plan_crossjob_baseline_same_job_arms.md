---
name: plan-crossjob-baseline-same-job-arms
description: A diag call (E491 START) resting on a plain baseline from another job with a known run-path gap → same-job plain+seed+own-plan diag (E492) before strategy; bd create --deps blocks:X makes X wait on the NEW bead (wrong way)
metadata:
  type: feedback
---
E491 called START (designer bus movable 30, held 29) against plain 45/45 from E487's job, which lost ~720 s to 0-accept fallback (fr_unrouted 89 v 71/72). The call can't be stronger than "lock not needed" until plain runs in the same job.

**Why:** the whole bus-seed signal could be run path; the strategy step would pick a main bet on a confound.
**How to apply:** when a diag's gain rests on a cross-job baseline, the next diag puts plain + the winning arm + our own version in ONE job, with pre-stated bands (E492: A<=37 run path; A>=40 & P<=33 seed real; O<=33 own plan works). Name prior suite results for the same idea (E363/v61 own movable trunks 119 > 106) in STATUS.

bd: `bd create ... --deps blocks:<s1>` made s1 blocked by the new launch bead. Use `bd dep add <later> <earlier>` (later depends on earlier) and check `bd ready`. See [[plan-self-collision-gate-same-ruler]].
