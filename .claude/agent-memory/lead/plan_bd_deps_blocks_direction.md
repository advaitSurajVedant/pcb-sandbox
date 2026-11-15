---
name: plan-bd-deps-blocks-direction
description: bd create --deps blocks:X makes the NEW bead block X (backwards for a score bead); use bd dep add <new> <old>; plus early-finished job → rule at PLAN, override clause failed only by control-arm items
metadata:
  type: feedback
---
`bd create ... --deps blocks:pcb-k6z1p` made the new Referee bead block the builder bead (builder showed not ready). Fix: `bd dep remove`, then `bd dep add <waiting-bead> <first-bead>`; verify with `bd ready -l role:<role>`.

**Why:** E560 (11-15) score bead pcb-zikvz briefly blocked its own version step.
**How to apply:** after any gated bead, run bd ready for both roles. Same PLAN: the job finished hours before the bead's defer (ETA 12:45 local = 20:45Z was the same time) — read out.log at PLAN, rule the CALL, close the read bead. A prereg "0 DRC" clause failed only by items present identically in the untouched control arm (courtyards_overlap = input placement) → override with that reason, let the Referee settle. See [[plan-rule-call-from-job-output-close-beads]].
