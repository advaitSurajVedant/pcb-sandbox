---
name: plan-bars-met-on-oracle-input-rerun-without-referee-launch
description: Main-bet bars met but the run read the designer's solved board (E121 PCB_E119_DES via spots) → budget +2, STEP 0 of the other bet's task reruns the gate without it, Referee launches the job after the commit
metadata:
  type: feedback
---
When a builder reports bars met but the run used a designer-board input (E121: vip.py took each pad's via spot from
PCB_E119_DES, the designer's finished board; the launcher hard-coded it), the result is an oracle, not a version.
**Why:** routers see no designer board in a scored run; E119/E121 were built on "copy the designer's via-in-pad" and
nobody re-checked the input until registration (2026-10-25, c211825).
**How to apply:** at the plan that copies a designer's choice, write in the check "then rerun without the designer file".
When found late: exp budget +2; STEP 0 of the other bet's task = remove the input from the launcher + quick foreground
gate (same bars as step 1) + exp step note "GATE MET/MISSED"; gpu-run refuses any uncommitted router/ change, so the
Referee (idle slot) launches the job in the same cycle after the builder's commit (referee task blocked-by the builder
task, launches only on "GATE MET"); builder read task blocked-by the launch. See [[plan-launch-script-uncommitted-extend-and-gate-read]].
