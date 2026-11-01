---
name: plan-bd-deps-blocks-direction
description: bd create --deps blocks:X makes the NEW bead block X (not wait on it); for "launch after prep" use bd dep add <new> <prep> and check bd ready
metadata:
  type: feedback
---
`bd create ... --deps blocks:pcb-sc0t` made the new launch bead (pcb-btp4g) block the prep bead sc0t, the reverse of what I meant (11-01 PLAN c20261101-004014-c1). Fixed with `bd dep remove pcb-sc0t pcb-btp4g; bd dep add pcb-btp4g pcb-sc0t` (btp4g depends on sc0t).

**Why:** the wrong direction would have put the launch bead first in the builder's ready queue, before the job script it launches existed.

**How to apply:** for a chain "prep then launch", create the launch bead without --deps, then `bd dep add <launch> <prep>`, and confirm with `bd ready -l role:builder` that only the prep is ready. Related: [[plan-multi-arm-long-runs-one-job-launcher]].
