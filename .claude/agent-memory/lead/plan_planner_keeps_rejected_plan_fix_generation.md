---
name: plan-planner-keeps-rejected-plan-fix-generation
description: E248 s1 full plan check ~360 clashes; planner reused A-end lane order at B end (legs cross) and kept plans its own check rejected; ban re-plan loop didn't converge -> fix legs at generation
metadata:
  type: feedback
---
When a full legality check shows hundreds of clashes concentrated in one geometric part (E248 s1, P8000 PA: same-bus leg-leg 141, leg-spine 59, other-bus leg 95; ban re-plan 411 -> 358, 300 s/round), look for the generator bug before a repair loop: spine.py plan_group offset lanes in A-end order `oa` and drew B-end legs in that order, so where B pin order differs legs cross; check_lanes flagged self/wire at attempt 0 of every bus and the plan was kept anyway.

**Why:** a ban-and-re-plan loop moves spines while the defect is in the legs; it cost a whole step and never converged.

**How to apply:** spec the fix at generation (per-end order, flip/split, non-crossing fan, pad/hole clearance, drop what the planner's own check rejects) with a before/after clash table by kind; only lay literally once all kinds are 0. Also: two builder step notes in one cycle still count twice in lab.py (RFC accepted, not implemented) -> `exp budget --add 1 --why`. See [[plan-check-skipped-same-group-pairs-and-scope-too-wide]].
