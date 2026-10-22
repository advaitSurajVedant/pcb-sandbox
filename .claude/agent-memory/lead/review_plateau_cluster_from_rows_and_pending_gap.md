---
name: review-plateau-cluster-from-rows-and-pending-gap
description: REVIEW at a line's plateau with a version just registered - read the bar run's rows for the best case and the cluster; check registry/pending.txt for the version
metadata:
  type: feedback
---
At a plateau where the builder just registered a version (bundle routing, 2026-10-21, v37): read the bar run's
results.jsonl (`runs/eval/<run id>/<suite>/results.jsonl`, per board `tiers.detail.unconnected_legal`,
`tiers.T3_drc_errors`, `tiers.detail.counted_types`) to (1) bound the version's best case against the gain bar (v37's
stub cleanup could only help the one unclean board with 0 opens: exactly the bar), and (2) pick the next window's
cluster: unclean boards with 0 counted errors and 1-2 opens that the line's lever never targeted. One short script in
runs/lead/ does both (stub_only_e10.py). Also `tail registry/pending.txt`: the builder may register without appending
there, and the Referee reports "nothing pending".

**Why:** the plateau rule wants a cluster in <= 5 lines; guessing it from builder tables misses boards (the close 4 vs
the 9 e10 close boards). A missing pending.txt line can leave the screen untasked.

**How to apply:** write the cluster + park clause in the ledger cell and the bead notes; tell PLAN the screen task must
name `<cand>@vN` itself. Related: [[review-plateau-before-first-score]], [[review-designer-own-errors-from-referee-tiers]].
