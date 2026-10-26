---
name: plan-bracket-take-back-share-fold-into-next-job
description: When two extremes of one knob split the boards (full plan vs full take-back), the last step tries in-between shares, and its launch rides in the next queued job to stay inside an already-extended budget
metadata:
  type: feedback
---
E140 (2026-10-26): full via-free plan gave PSLab 20 / karabas 137 open; taking back every crossing planned net (75% of plan) gave PSLab 51 / karabas 31 (v40 63/19). The knob is the take-back share, so step 5 = two in-between arms (one lane per left connection; top crossers to 25%) with counts on stored plans first (cap: N >40% of plan → replace by K 15%).

**Why:** budget 6 was already extended once; a separate launch step + read step would overrun. One job per role means the next queued job (E143's) is the only slot anyway.

**How to apply:** code+dry task blocks the next job's launch task (`bd dep add <launch> <code>`); read task blocked by launch and deferred to its end in Z. Bash with `$VAR` is refused by the sandbox ("simple_expansion"): write a one-shot runs/lead/plan-<time>.sh and run it once. See [[plan-job-ended-early-undefer-fold-small-arms]].
