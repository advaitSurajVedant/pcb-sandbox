---
name: plan-learn-gate-fails-candidates-missing-diagnose-search-limit
description: Learn gate fails twice on picks (E120 2%, E122 0.6%) while 37% of conns have no candidate and 25% of those have a legal designer path → diagnose which search limit loses them before any learned guide
metadata:
  type: feedback
---
When a learning gate on "which legal path to pick" fails again (E122: 1 of 161, bar 10%) but the replay shows the
designer's own path passes all our rules for many no-candidate connections (77 of 310 "pass", 48 "grid snap"), do not
open a learned guide at once: open a diagnose (budget 2, not counted in the cap) that reruns each miss with one limit
lifted (node cap x4/x16, deadline off, layers, vias, half pitch). Pre-rule: node cap >= 50% → learn exp (guide map from
designers' paths, Neural-A*-like, held-out authors vs plain search at x16); else time or rule-fix exp.
Fold a bundle directive (D003) into it as a measure-only item (bundle shift vs one-wire shift where our laid copper refuses).

**Why:** E063's route-map net already lost to plain shortest path (10 boards); a learned guide only pays if the search
runs out of nodes, and a plain bigger cap is the baseline it must beat.
**How to apply:** E122→E123 (10-25). Long lab.py args: runs/lead/<cycle>.py with steps (stop/new/link/task), run
"new" first and check the id from `exp list` before linking. See [[plan-learn-gate-no-headroom-check-candidates-not-picks]].
