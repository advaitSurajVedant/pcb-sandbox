---
name: plan-launch-step-pairs-with-other-experiment
description: PLAN when a builder's new router code must be run end to end - Freerouting cannot start in the Bash sandbox and gpu-run refuses uncommitted code, so it is code step, launch step, read step; pair the launch with another experiment's step
metadata:
  type: feedback
---
A builder test run of new router code that calls Freerouting takes 3 steps: write code (the driver commits it), launch via
tools/gpu-run, read the rows. Background or foreground Bash runs are void (java X11 error, handoff_rc 2 in ~1 s).
**Why:** E059 step 1 (pcb-ce1o, 10-23) spent a budget step on 10 void background runs.
**How to apply:** in a code step's spec, say "no end-to-end run this step; the next step launches it". In the launch step's
notes, have the builder do another open experiment's step in the same session while the job runs (10-23: E060 data).
Count that step for the other experiment (write "do NOT lab.py exp step <launching exp>"), so the read stays inside
the launching experiment's budget (10-23: E059 step 4 of 4 = e059-c read; launch step counted for E062).
Also for ANY new job script (not only router code): E071 step 1 (pcb-4vdk, 10-24) specced "write the script and launch
it" in one step; the launch was refused (not at HEAD) and the step ended with no job. Never spec write+launch together.
Related: [[plan-builder-fast-loop-via-aa-runs-plan]].
