---
name: plan-cluster-from-stored-routes-rescored
description: PLAN c20261015-051844 - a side block due while the new release's rows are hours away: re-score the line's stored Referee routes under the new scorer (e2e.score route_fn) instead of routing targets twice
metadata:
  type: project
---
When a plateau note says "cluster from the new release's rows, else route the targets twice", and those rows are
hours away, the cheaper step 1 is a re-score of stored routes: runs/eval/<version>-<suite>-<rel>-r1..r3 keep
placed.kicad_pcb and routed.kicad_pcb per board; eval.place_suite.one_board(bid, cfg, score_fn=partial(e2e.score,
route_fn=stored), place_fn=stored) scores them with the committed scorer, no routing (pcb-mufj).
**Why:** 3 stored routes give the noise picture for free, and no routing means no load beside a background batch.
**How to apply:** pick the routes of the version the block changes (not the champion's); fix the classes and the
cluster rule in the spec; in REVIEW recount the classes from rows.jsonl. Related: [[review-designer-copper-control-through-full-scorer]].
