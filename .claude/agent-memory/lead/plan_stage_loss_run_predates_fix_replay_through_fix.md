---
name: plan-stage-loss-run-predates-fix-replay-through-fix
description: PLAN when a stage-count diagnose blames a clean-up stage on a run made before a just-landed fix to that stage's input (E174 legalize 17->67 on E161's 01:28 run; v41 import fix at 01:55) → first step replays the saved session through the fixed code
metadata:
  type: project
---

When a measure step names a post-router stage as the loss (E174: legalize deleted ~50 of 120-channel's plan connections, 17 → 67 open), compare the run's file times with the commits of fixes to that stage's input before speccing a new fix. E161's plan run was at 01:28; v41's import (widen) fix landed at 01:55, so the deletions may already be fixed.

**Why:** the builder recommended a planner-margin fix from an older lesson (E151), but E151 had found 120-channel's planner copper legal; the cheaper untested cause was the import bug just fixed in another experiment (E168/E169).

**How to apply:** `ls --time-style` the run's fr-work files vs `git log -- router/` for the fix; if the run predates it, step 1 = foreground replay of the saved session (board.ses/dsn/kicad_pcb) through current vs legacy code, classify each deleted connection by copper source and shortfall, with a pre-ruled branch (fix carries it → full run; else the other fix). Done as E175 (pcb-b2ey). Related: [[plan-diagnose-finds-our-postprocess-moves-copper]], [[plan-diagnose-ruling-fix-was-in-old-bundled-version]].
