---
name: plan-finisher-fails-no-path-not-time
description: Before a learned search guide for a finisher, check its own seconds vs budget; own-finisher v1 used 20 of 600 s on Aleste (fails on no path), so a guide has no room
metadata:
  type: feedback
---
A learned heuristic/guide for a search stage only helps if the stage stops on its time or expansion cap. Own-finisher v1 on Aleste (c3): "seconds": 20 of budget 600, kept 25 of 62 opens: it fails on no path at its grid, not on time (see [[plan-finisher-grid-stricter-than-autopsy]]).

**Why:** I nearly specced a cost-to-go model for the finisher (D006 learning bet, 10-31); one grep of candidate.log's `own_finisher:` line showed no room.

**How to apply:** for any "learn to search faster/better" idea, read the stage's seconds vs budget in candidate.log first. Instead, E290 (10-31) learns from stored routed candidate placements (joint-search-v5, ~26/board, 923 on place-v2), where the routing time per candidate caps the search width.
