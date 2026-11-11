---
name: plan-diag-fix-repeats-old-version-scope-it
description: Builder's diag proposes a fix that an old version already shipped (E506 s1 "pad clearances into DSN" = E082 v48) → scope it + canary boards the old one lost
metadata:
  type: feedback
---
When a diagnose step ends with "fix: do X", run `lab.py exp similar` on X before writing the fix bead. E506 s1 proposed sending pad-local clearances into the DSN; E082's v48 already did that for every pad (P8000 17->5 opens, but suite free opens 416->640 and 4_digit_hex + 74Logic lost clean).
**Why:** an unscoped repeat would re-lose the same boards; the new part was only the 2.3 um rounding margin and scoping to pads whose clearance exceeds their class.
**How to apply:** spec the fix scoped to the pads/nets the diag named, add the boards the old version lost as canaries in the same job, and flag-split arms (margin only / margin + scoped rule). Also check whether the referee's long job is still alive each PLAN (e14-bol1 was killed, exit 137, at 51/56). See [[plan-diag-rediscovers-old-cause-read-neighbours]].
