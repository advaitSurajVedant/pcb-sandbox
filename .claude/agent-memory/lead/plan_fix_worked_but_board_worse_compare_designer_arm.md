---
name: plan-fix-worked-but-board-worse-compare-designer-arm
description: PLAN when a legality fix meets its rule bars but the board still ends worse (E096) — read per-stage run.log line 1 yourself, then compare with the designer-copper arm of an older ceiling job before choosing a diagnose
metadata:
  type: feedback
---
When a fix's own bars are met (E096: FR violations 351->6, legalize deleted 0 mm) but the deciding bar (final opens) misses, stop the exp and name the NEW failing part from run.log line 1 per arm (fr_final.unrouted, legalize.deleted, reroute before/after, fallback after): E096 120-ch FR 91 vs 83 unrouted.
Then check the ceiling job's designer-copper arm on the same boards (runs/builder/e077/run.json rows, arm 1 = designer buses kept: 120-ch 0 open) before speccing: it proves the idea can work, so the diagnose measures what differs between ours and theirs (wire type in DSN fix/protect/route, crossing arm-0 paths, length/layer per net).
**Why:** saves a builder read step (lead reads the JSON in ~3 calls) and keeps the directive's carrier moving the same PLAN.
**How to apply:** e077_ceiling jobs: runs/builder/e077/<tag>.json + <tag>/<board>/arm<k>/run.log; bd create output: grep "Created" (tail -n 1 can be blank). Related: [[plan-job-ended-rule-clear-lead-reads-and-stops]], [[plan-stage-table-find-loss-stage-by-copper-drop]].
