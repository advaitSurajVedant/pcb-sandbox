---
name: plan-control-arm-lock-lost-void-call
description: Pre-written call table assumed the comparison arm was locked; offline rescore showed its lock lost (E485 C 432.6->43.5 mm) → strip that arm's branches, open stage-trace diagnose
metadata:
  type: feedback
---
E485 s6's call rules ("C <= A+band and B > A+band -> our path fails") assumed arm C (designer bus locked) held. s5 showed C's bus erased after legalize, so C was just another unlocked run; the call would have fired on a false premise. Also the next-exp idea (our bus in designer's corridor, fewer crossers) rested on C holding and on crossers, both refuted (crossers 9/53).

**Why:** a control arm whose treatment didn't reach the final board answers nothing; reading it mechanically produces a confident wrong call.
**How to apply:** when a table arrives, first check each arm's treatment survived to FINAL (mm/vias by stage). If not: drop its branches in the gate bead, read the valid arm vs plain only, and open a 1-step no-job diagnose (stage trace by coordinates, the surviving arm as control) before any new shape. See [[plan-locked-plan-erased-third-time-stage-split]].
