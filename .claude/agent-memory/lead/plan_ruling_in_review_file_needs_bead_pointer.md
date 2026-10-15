---
name: plan-ruling-in-review-file-needs-bead-pointer
description: PLAN check — a ruling written only in comms/reviews/ (e.g. R9) is invisible to the Referee unless its bead notes point to it; also cut a fast loop to the boards whose input actually changed
metadata:
  type: feedback
---

At PLAN c20261015-011624 the scorer bead's notes ended with the Referee's own "NEXT 2b-ii" and a supervisor line
naming "R9 item 1 / item 4", but the ruling itself lived only in comms/reviews/2026-10-15-review-c1-005223.md.
A fresh Referee reads the bead, not my review file, so it could have skipped R9.

**Why:** the bead is the spec a fresh agent works from; a review ruling that isn't linked there is lost.
**How to apply:** each PLAN, `bd show <id> --json | jq -r '.[0].notes' | tail -c 2500` on every in-progress bead
and check the last REVIEW's rulings are named there with file + section; if not, `--append-notes` (never `--notes`).

Same PLAN: before ordering a routed off/on fast loop, read the step's own table (e.g. swaps per board) and route only
the boards whose input changed; unchanged boards carry off = on (verify by hash). Cut 16 routes to 6.
Related: [[plan_rescope_method_to_routable_form_and_routes_outlast_steps]].
