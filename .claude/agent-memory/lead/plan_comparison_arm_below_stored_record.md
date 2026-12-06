---
name: plan-comparison-arm-below-stored-record
description: Control arm scored below the stored record of the same router on the same inputs (E575 A v40 14 v stored 19, shorter walls + more opens) → suspect pin/harness mismatch, 10-min precondition before run 2
metadata:
  type: feedback
---
When a two-arm job's control arm (old router) scores below the official record of that same router on the same inputs,
with SHORTER walls and MORE opens despite a bigger budget (E575 run 1: v40 14 clean v 19 record; DasBlinkinput 84 s/9 opens
v stored 162 s/0; LED_port 44/16 v 256/10), don't explain it as "quits early": suspect the arm is not the pinned router
(command, switches, env, stages, seed; E527/E530 kind). The arm gap (+7) is not a gain.
**Why:** advisor caught it before a 4.6 h identical run 2 would have passed a gate against a broken control.
**How to apply:** make a <=10 min precondition in the read bead (diff the arm's pin v the stored run's pin; rerun one
board alone); run 2 = corrected run if pins differ. Rewrite the bead DESCRIPTION, not notes. Pair the Referee score of a
new version with a baseline at the same budget when the record was scored at another budget. Dry checks use a board the
arms disagree on, not one clean everywhere. Run `exp similar` before promising the owner a "next idea".
CONFIRMED 12-05: the cause was the launcher using e2e.INNER_ROUTER (a module default = v21 plain), not the stored pin.
Any "old router" arm or baseline must name an explicit pin (command, switches, commit); never a pipeline default. Retract
the owner-facing number in STATUS the same PLAN. Re-run gate needs a VALIDITY floor for the control (A >= record - 2).
Look for a stored same-budget record first (runs/eval/joint-search-v9-...-e14-pin40: 20 clean) before asking the Referee.
Also: a job ending hours early → undefer its read bead the same PLAN ([[plan-job-ended-early-reorder-beads]]).
