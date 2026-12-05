---
name: plan-builder-fix-default-on-changes-old-versions
description: Builder's offline fix landed as a default-on module constant in shared code (E571 HOLE_CLR in maze_finisher) — silently changes scored versions; and "all other boards" replay skipped q1 set
metadata:
  type: feedback
---
A builder GO that edits a shared module (maze_finisher.py HOLE_CLR = True, E571 step 1) changes every scored version that imports it (v71, v73), and the "no board loses a path" replay covered only t-set boards (q1: ExG, 120-ch, Balthazar, PSLab, nunchuk, poncho, pwm in runs/eval/fr-keepout@v73-e14-q1/).

**Why:** scored versions must stay the router the Referee scored; q1 boards (many through-hole pads) are where a hole-clearance block is most likely to cost a path.

**How to apply:** on any offline GO, rg the flag's default; the version-build bead first env-gates it default off, sets it only in the new version's entry file, logs it per arm, and replays the boards the step skipped (glob all run folders t1-t3+q1) as a stop gate before registering. Score bead gets a target-specific rule (expected move ~1 conn can't meet a "-5 total" rule). See [[plan-check-job-board-list-vs-target]].
