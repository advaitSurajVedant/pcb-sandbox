---
name: plan-bd-deps-blocks-direction
description: bd create --deps blocks:X makes the NEW bead block X (inverted for a launch-after-write pair); use bd dep add <launch> <write> instead
metadata:
  type: feedback
---
`bd create ... --deps blocks:pcb-WRITE` made the write bead wait on the new launch bead (11-05, E383 pcb-ub7w0/pcb-esrar).
**Why:** the write bead dropped out of bd ready; the builder would have idled.
**How to apply:** create both beads, then `bd dep add <launch-id> <write-id>` and check `bd ready -l role:builder` shows the write bead.
