---
name: plan-confound-runpath-control-arms
description: Confound diag says ELSEWHERE but names a run-path difference (E490: settings same, plain lost 720 s to 0-accept batches) → control arms unlocked plan + repeat, log fallback waste (E491)
metadata:
  type: feedback
---
When a confound check rules out settings and mechanism but says the run path differs (E490: Freerouting unrouted 71 v 89, plain wasted ~720 s on 0-accept fallback batches), one held arm can't separate "the lock helps" from "any start change helps".
**Why:** seed-0 repeats are deterministic (A/A2 differ 0 opens), so a single perturbed arm may be a lottery draw.
**How to apply:** next diagnose = same plan unlocked (P) + repeat of held arm (C2), call LOCK/START/NOISE with band 7, log fallback batches tried/accepted per arm. If think was queued but the step came as PLAN, bridge with this diag; don't re-log think (cap 3/day). See [[plan-inferred-mechanism-check-confound-before-strategy]].
