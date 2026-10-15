---
name: plan-owner-test-after-blind-side-changes
description: PLAN when a side line's last changes hit the same open-connection cluster and failed - block step 1 = owner test (grid A* with/without tracks) on the Referee's stored routes; e9 place-v2 run takes ~19 min
metadata:
  type: feedback
---
When two placer changes in a row (corridor room v9, escape halo v10) aimed at the same open-only boards and moved
opens only within route noise, don't name a third blind change at the PLAN. Make block step 1 an owner test on the
Referee's newest stored routes, no routing: per open required join, grid A* with only pads/holes/zones/edge as
obstacles (no path = PLACER), with tracks too (blocked only then = ROUTER), else OTHER. Step 2 = one change for the
largest PLACER group, or close after step 1 if PLACER is the smaller share (the table goes to the router line).
**Why:** PLAN c20261015-144836: every unclean placement-v4 board under e9 had open joins, and room changes had not
told placement causes from router causes; the router already has the A* (fallback.py, ripup.py).
**How to apply:** also order the router step behind it with `bd dep add <router> <placement>` so claim order holds.
Fact: an e9 place-v2 run (35 boards, 4 jobs) took 19 min (14:29-14:48), so the Referee can launch the next run and
write the table in one or two steps. A usage-limit-cut PLAN may have committed only tokens.jsonl: start over.
Related: [[plan-cluster-from-stored-routes-rescored]], [[review-split-cluster-by-owner-stage]].
