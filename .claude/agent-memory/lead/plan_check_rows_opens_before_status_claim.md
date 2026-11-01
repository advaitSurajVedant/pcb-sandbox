---
name: plan-check-rows-opens-before-status-claim
description: STATUS said "only 1 of 15 unclean placed boards misses a connection"; rows.jsonl unconnected_legal showed opens on all 15 (237); the place-v2 autopsy summary read 0 opens because it was blind
metadata:
  type: feedback
---
Before writing how many boards miss connections, sum `tiers.detail.unconnected_legal` in the run's rows.jsonl. An empty autopsy summary (opens 0, boards {}) means the tool did not process the run, not that the boards have no opens.

**Why:** 11-01 PLAN: E307 was built on "only 1 of 15 misses a connection". In fact v9 had 237 opens on all 15 boards (v5 e12 414), and the learned pick's real effect (opens nearly halved) was hidden by the clean count.

**How to apply:** on a placement or any new suite, jq the rows for unconnected_legal per board at PLAN. Compare versions under one evaluator only: v5 was scored at e10/e11/e12 (329/397/414), v9 at e14. Related: [[plan-partial-rows-decide-diagnose-early]].
