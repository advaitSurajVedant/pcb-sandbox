---
name: plan-bd-create-deps-blocks-reversed
description: bd create --deps blocks:<old> makes the NEW task block the old one (reverse of intent); use bd dep add <new> <old> and check bd ready
metadata:
  type: feedback
---
`bd create ... --deps blocks:pcb-1gfn` made the new task pcb-ciab BLOCK pcb-1gfn (2026-10-31, c20261031-115255): the follow-on step became ready and the step it needs became blocked.

**Why:** a conditional follow-on bead (E284 s7) must wait for the read step; the wrong direction would hand the builder s7 first.

**How to apply:** create the follow-on bead without --deps, then `bd dep add <new> <old>` ("new depends on old"); confirm with `bd ready -l role:builder` that only the old one shows. Fix a wrong link with `bd dep remove <old> <new>`. See [[plan-bd-defer-minutes-are-months]] for the other bd trap.
