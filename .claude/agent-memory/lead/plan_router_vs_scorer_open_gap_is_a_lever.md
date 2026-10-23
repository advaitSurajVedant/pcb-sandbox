---
name: plan-router-vs-scorer-open-gap-is-a-lever
description: Hunting a lever for unclean boards → compare the router's own end-state opens (candidate.log JSON retry_final) with the scorer's tiers.detail.unconnected_legal; a gap = scorer pruned copper (track_dangling → deleted_copper) the router can't see
metadata:
  type: feedback
---
When a cluster of unclean boards seems to have "no shared lever", print per board the router's own final [shorts, opens, errors] (candidate.log JSON, `retry_final` or fallback `after`) beside the Referee row's 1-T2, tiers.detail.unconnected_legal, error_types and deleted_copper.
**Why:** 10-22 (PLAN c230658): Horticulture read "flip by spread" for 6 steps; the row showed router 0 opens vs scorer 1 open + 1 track_dangling, 46 copper pieces pruned — the router's whole-route retry never fired because it saw nothing wrong. The other 4 boxed-in boards matched (router = scorer), so no lever there. Scripts: runs/lead/peek_router_vs_scorer.py, peek_hort_detail.py.
**How to apply:** do it before calling a board "spread" or "no lever"; a gap names the lever (make the router's end check see what the scorer prunes); spec an OFFLINE fix on the stored failing boards first (deterministic), fresh runs second (pcb-evgl).
