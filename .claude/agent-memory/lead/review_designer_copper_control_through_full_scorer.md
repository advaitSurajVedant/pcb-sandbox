---
name: review-designer-copper-control-through-full-scorer
description: REVIEW: a scorer release's connectivity control (designer copper fully connected) can pass while the same copper through the full scorer (rule set + pruning) fails; rule the explaining measure first
metadata:
  type: project
---
On 2026-10-14 (REVIEW c20261014-221729) e9's control "designer copper reads fully connected, 91 of 91" held at step 2-i, but at 2-ii the same copper through metrics.tiers with the per-board rule set read T3 385 and T2 .28 after pruning on AmpOne: the "designer's own errors" list was built from the unrouted board, so none of the designer's copper errors were forgiven.

**Why:** a connectivity check skips the legality pruning; only the full scorer path shows whether the clean rule is reachable at all.
**How to apply:** when speccing a scorer release, require as a canary the designer's routed board scored end to end (rule set, pruning, every tier) on a few boards per suite; when it fails, put the error-type measure first (P0) and hold the record until it is explained. See [[review-count-condition-needs-stored-detail-key]].
