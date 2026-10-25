---
name: plan-core-count-rose-but-handoff-unproven-diagnose-handoff-first
description: When a core exp misses its count bar but its count rose a lot and the hand-off to the champion has never been shown to help, stop it per rule and open a diagnose that hands the partial output to the champion before widening the core
metadata:
  type: feedback
---
A core experiment that misses its pre-ruled count bar is stopped by the rule even when the count jumped (E091: bus nets laid 8 -> 50 of 226, bar 60). Before the next core exp widens the count again, open a diagnose (budget 2: launch + read) that hands the partial output to the champion (arm 3 vs arm 0, opens AND errors per board), with the next step pre-ruled both ways (helps -> widen the top funnel stage; no help -> fix the hand-off).

**Why:** the core line had 9 no-gains in a row and no run ever showed its output helps the champion finish; pushing the count higher is wasted if the hand-off loses (E086 tested arm 3 only when the core laid 2 nets).

**How to apply:** E086's arm 3 harness is reusable; FR runs need tools/gpu-run (builder launch step), so pair it with a foreground task (card, stored-run diagnose) while the job runs. Also: the biggest WHERE-IT-FAILS board without an experiment (Aleste 604 free) gets a 1-step diagnose from stored runs, not an FR-settings change. See [[plan-launch-step-pairs-with-other-experiment]].
