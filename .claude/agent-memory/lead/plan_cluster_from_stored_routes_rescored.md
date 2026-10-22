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
cluster rule in the spec; in REVIEW recount the classes from rows.jsonl.
Also: a lever that runs AFTER routing (pours, teardrops, a post-pass) is PART 1 on the Referee's stored routes, no job:
runs/eval/<run>/<suite>/<board>/s0/ has input.kicad_pcb (starter), input.kicad_dru (rule set), routed.kicad_pcb (PLAN
c20261021-173011, pcb-bcw0 pours); write the best case vs the gain bar there, PART 2 code only if it reaches the bar. Related: [[review-designer-copper-control-through-full-scorer]].
PART 2 of such a post-pass (the switch): its fast loop is the switch's code path on the same stored routes too; a spec asking 600 s routes "each call under 8 min" contradicts itself, and new router code can't reach a job the same step (REVIEW c20261021-204058-c1, pcb-s3wl note). Write it that way at PLAN.
