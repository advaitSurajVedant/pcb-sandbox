---
name: plan-job-done-early-valid-check-columns
description: Diagnose job finished ~2 h before its ETA (E581) but valid: per-board route s matched the reference run; rule it and undefer the next machine bead at once
metadata:
  type: feedback
---
A job ending hours before ETA is not void by itself: check per-board route seconds against the reference run (E581 alone v r1: equal within 1%) and that every board has a row. Then rule the CALL at the same PLAN, undefer the deferred machine bead (pcb-1sho4), and keep a caveat for empty columns ("layouts at once ?" -> say "alone = pipeline", not "concurrency costs nothing").
**Why:** ETA was a sum of budgets; boards finish under budget. Deferred beads idle the machine otherwise.
**How to apply:** at PLAN, if gpu-run says finished early, read table + time columns, rule, `bd undefer` the next job bead. Related: [[plan-job-ended-early-reorder-beads]]. Also: a WALL-RULE word needs a base rate on the routed nets before it goes to the owner (E582).
