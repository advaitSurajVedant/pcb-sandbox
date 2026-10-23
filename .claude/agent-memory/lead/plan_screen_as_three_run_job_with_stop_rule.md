---
name: plan-screen-as-three-run-job-with-stop-rule
description: With the owner's gpu-run --stop (2026-10-22), spec a candidate's screen as one 3-run job stopped by written rule at a NO GAIN screen; bar picked from a pending re-bar's word
metadata:
  type: project
---
Since the owner approved `tools/gpu-run --stop` (2026-10-22 17:35, only on a written task rule, logged), a candidate's
screen can be one 3-run job: read r1 at the first step it has all rows; NO GAIN -> stop the job, report, close; GAIN ->
r2/r3 run on, confirm read after r3. Saves the confirm's launch step and its wait (pcb-3dsf, v43, PLAN c20261022-175937-c1).

**Why:** program.md screens with one run and runs 3 only to confirm a gain; a stop at a NO GAIN screen keeps that
while the gain path loses no cycle to a second launch.

**How to apply:** when a re-bar or other job will set the bar, pre-create the screen blocked by both the build and
that job, pre-rule the bar for each of its words (and the carrying board), and ask that job's close reason to state
its word plainly. Screens/confirms of candidates are not measuring. Related: [[plan-superset-version-screen-replaces-parent-confirm]].
