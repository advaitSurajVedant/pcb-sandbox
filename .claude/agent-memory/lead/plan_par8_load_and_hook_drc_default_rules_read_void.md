---
name: plan-par8-load-and-hook-drc-default-rules-read-void
description: PLAN — a builder STOP read can rest on a job that did not measure its bar (E161: par 8 load, hook DRC at 0.2 mm default) → extend once, recount saved boards under board rules, re-run only the bar boards at par ≤4
metadata:
  type: feedback
---
E161 (v40 then via-free plan in the 6 s time) read STOP on 120ch 50 > 45 and PSLab DRC 519 vs 8. Both numbers were broken:
- par 8 (my own earlier choice to save wall time) wrecked the v40 arm: 74Logic 231 open (Referee: clean), Nunchuk 40 (2), PSLab v40x2 at 6 s 112 vs 62 at 3 s.
- router/fr_keepout/e161.py score() passed rules_from = run dir's input.kicad_pcb, which has no .kicad_pro beside it → KiCad 0.2 mm default, the same error E152 found (PSLab plan copper 0 errors under its 0.156 rule).
Also checked: the plan path does use its whole added time (routed file written at ~2x budget), so "plan quits early" was not the cause.

**Why:** stopping on numbers that don't measure the pre-rule would kill the first plan result that cut opens a lot (PSLab 34 vs 62) for a measuring reason; re-measuring costs 2 steps and ~40 min of the gpu slot.
**How to apply:** before accepting a STOP/GO read, check (1) the in-job control vs the harness/Referee numbers on boards the Referee scores clean (big gap = load), (2) where the hook's DRC takes its rules from (rg rules_from; needs .kicad_pro beside it). If either is broken: extend once (+2), recount saved boards under board rules now, re-run only the bar boards at par ≤4, same bars, and queue the learn launch right after (short delay). Don't pick par 8 for a comparison job again. See [[plan-diagnose-ruling-a-measuring-error-fold-into-tasks]], [[plan-doubled-budget-vs-new-rule-floor-boards]].
