---
name: review-milestone-chain-unreachable-ask-owner-before-park
description: REVIEW with a protected line whose last milestone depends on a line gated by an earlier missed milestone → the park is near-certain; ask the owner what follows one step before it
metadata:
  type: feedback
---
When a protected line's park rule reads "parks after step N with neither M2 nor M3" and M3 needs another line that
only starts at M1 (missed), M3 is unreachable: the park hangs on one pending screen word. Say so in the ledger next
cell, and put a [human] line up BEFORE the last protected step: what follows the park (park as written / N more
protected steps on the cluster that blocked it / start the gated line anyway), with a default = the written rule.

**Why:** bundle core 2026-10-23 (REVIEW c20261023-073524-c1): M1 missed at step 4, M2 missed by v1's Referee table
(2 of 17 large boards vs 8), M3 needs the search line that starts at M1. After a park nothing active is left but
the fallback's small fixes, so the owner needs the question a cycle ahead, not after the park.

**How to apply:** at the REVIEW that counts step N-1, check each remaining milestone's prerequisites; if all but one
pending word are unreachable, write the ledger's park condition and the [human] question that cycle.
Related: [[review-milestone-missed-in-protected-budget]].
