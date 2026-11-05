---
name: plan-fewer-fails-less-adjacent
description: E364 reserved-lane lay cut failed bus mm 4277->2922 yet side-by-side share fell .205->.174; finishing wires is not keeping them adjacent
metadata:
  type: project
---
A lay fix that cuts failed wire length can still lower the bundle score: E364 (reserved sibling lanes + growing pop cap)
ended cap failures (14->0 legs) and cut failed mm 4277->2922 on 29/34 boards, but side-by-side share fell .205->.174.
**Why:** failure classes count only unfinished legs; the bundle score counts adjacency of finished ones.
**How to apply:** a core gate on a lay change needs the per-pair adjacency split (failed / other layer / off its lane),
not only the failed-mm classes; E366 measures it. Re-run a builder's gate reader on partial rows at PLAN to decide a stop
(it took 1 call). See [[plan-leg-class-tally-at-stop]].
