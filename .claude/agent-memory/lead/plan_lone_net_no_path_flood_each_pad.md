---
name: plan-lone-net-no-path-flood-each-pad
description: PLAN rule when a net searched alone on a near-empty board still finds no path (E114 0/41 at 16x cap) — next diagnose floods from each pad separately and pre-rules sealed pad vs wall vs end-test bug
metadata:
  type: feedback
---
When a diagnose shows a net searched ALONE (no other nets' copper) still ends with no path after the search
exhausts its cells (E114: 0 of 41 on 120-channel, ~180k cells each, 16x cap), the room is not the problem: our own
rules seal it. The next diagnose (E116) floods from pad a and pad b separately with the search's blocked-cell rules,
records region sizes, whether they meet, and boundary cells by type; pre-ruled: small region at a pad -> legal pad
escape (counted core exp); two big regions that never meet -> a wall (zone outline, capacity cap) -> bugfix;
regions meet -> end-test bug. Add control nets the router does lay (their regions must meet).

**Why:** E113 (cap) and E114 (order) each spent a step ruling out room causes without naming the sealing cell type;
the builder skipped "cell type where it ran out" because the spec buried it in a list.
**How to apply:** put the per-cause measurement in Done when, not just the change text. Related:
[[plan-skip-reason-name-check-code-meaning]] — draw.py:101 sets no_path_room after both the one-layer stub and the
via route2 fail and the cap flag is off.
