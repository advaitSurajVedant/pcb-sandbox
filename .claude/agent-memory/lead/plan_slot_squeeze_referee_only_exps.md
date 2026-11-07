---
name: plan-slot-squeeze-referee-only-exps
description: lab.py caps 3 open non-diagnose exps; two exps only waiting on the Referee (E327, E329) left no slot for the learning bet when its gate passed (E343 F-S .060, 11-04)
metadata:
  type: feedback
---
lab.py `exp new` refuses a 4th open non-diagnose experiment (MAX_RUNNING, line ~396). The brief's "FOR THE REFEREE" list shows a version only while its experiment is status "scoring", so stopping a scoring experiment drops its versions from the Referee's list.

**Why:** 11-04 06:33 the fan-out learning gate passed (E343 step 1: F-S .060 >= .05) but E327 (champion 3 runs) and E329 (v61 screen) only waited on the Referee and E343 held the core slot; the learning bet (D006) had to wait one cycle for E343's slot.

**How to apply:** when a gate for a new experiment can pass in the coming step, give the running core experiment's step a clear end ("this is its last step") so its slot frees next PLAN; don't open a second core experiment while one core version is still scoring; never stop a scoring experiment to free a slot. Builder logging `exp step` twice in one step burns budget: say "log once" in the spec. Related: [[plan-learn-pick-already-best-oracle-gate]].

Follow-up 11-04 06:50: with E327/E329 scoring and the learn exp in the 3rd slot, the main bet got a diagnose exp instead (E345, diagnose doesn't count toward the cap), no job, paired in one builder step with the learn exp's short gpu-run launch so core still gets every other step.

11-07 again: lab.py exp new ENFORCES the cap (rc 2 "3 experiments are open already"). With E396/E398 Referee-only (v63 scoring took ~23 h), D015 fix ran as a --lever diagnose scripts-only test (E410). RFC 2026-11-07-referee-only-exps-hold-slots asks scoring-only exps stop counting. Do not stop the diagnose you might extend before checking the cap.
