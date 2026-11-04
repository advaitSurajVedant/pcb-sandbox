---
name: plan-untested-return-path-check-while-long-run
description: Long run launched with an untested put-back (E322 T: fixed trunks merged after SES import, no doubles check, legalize not locked) → 1-step offline diagnose (E325) while the slot is held
metadata:
  type: feedback
---
When a multi-hour run starts and the builder's handoff lists "not tested" parts on its return path (E322 s3: SES import -> trunk_fix.merge adds all 1968 kept segments with no doubles check -> legalize may remove unlocked trunks), open a 1-step diagnose that runs that path offline on a short Freerouting result (pass limit 1-2) while the job holds the slot. E322 could not be extended a second time, so a separate diagnose (doesn't count toward the 3) carried it (E325, pcb-zdvbk, 11-03 16:00).

**Why:** the builder is idle for hours otherwise, and a broken return path voids the long run's read; finding it at 19:00 costs another 3-hour run.
**How to apply:** at the PLAN after a long launch, read the launch handoff's "not verified/not tested" line and the code at the hook (rg the env flag in router/); spec the check as "count each item once / twice / missing at each stage"; forbid killing the running job in the spec. Related: [[plan-validate-long-run-input-while-it-routes]].
