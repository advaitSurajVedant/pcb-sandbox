---
name: plan-unmeasured-not-negative-extend-once
description: At budget, a step whose mechanism never fired (E448 s4 bend failed clearance 25/29, gate board not run) is unmeasured, not negative -> extend once with a hard stop rule
metadata:
  type: feedback
---
When an experiment hits its budget but the change never took effect (E448 s4: per-gap bend failed clearance at 25/29,
0/29 in gap; gate board Aleste not run because gpu-run refuses uncommitted code), the check is unmeasured, not failed.
Extend once (+1), spec: launch gate job first (code is committed by then), log why the mechanism fails, try the one named fix.
**Why:** stopping writes an "untested" lesson and blocks a re-try (exp new refuses the same idea).
**How to apply:** hard stop rule in the bead; side effects (more corridors placed) don't rescue it. See [[plan-one-board-gate-pass-with-looseness-caveat]].

Follow-up (E448 s5, 11-08): stop rule met at PLAN while the builder's step was half done (Aleste job still running). Stopped at PLAN and CLOSED the in_progress builder bead in the same call, else the builder resumes the dead experiment first. Didn't open the next core exp in the same PLAN; queued its no-job step 1 in STATUS (designer's segments vs our spacing check).
