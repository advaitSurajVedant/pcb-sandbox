---
name: plan-learn-pick-already-best-oracle-gate
description: Before more learning on a pick or on designer spots, check the pick vs best per board and an oracle run first (E311 pick = best 3/4; E219 designer via rows no gain)
metadata:
  type: feedback
---
A learned pick that already equals the best routed option on most boards has no room: stop, don't extend.
E311 (11-03): joint-search-v9 pick = best layout on 120ch 18, TMC261 34, newer-motor 39 (spread 2); only bobc 58 vs 47.
A model that copies designer choices can gain no more than the designers' own choices do in our pipeline (the
oracle). E219: designer via-row spots on karabas laid 58/87 vs 60 today, 59.5 random → no ceiling there.

**Why:** 58 learn steps without a gain; most failed because the target had no headroom, which a cheap
per-board pick-vs-best or oracle run would have shown first.
**How to apply:** at PLAN, jq the per-board pick vs min before extending a learn exp; gate any "learn designer
X" training on an oracle run with designer X fixed (E316 gated on E315 a_FIX). Related: [[plan-learning-headroom-before-training]].
