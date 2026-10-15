---
name: plan-share-deadline-in-ledger-beats-bead-addendum
description: PLAN where a bead addendum's step order (launch first, side block later) conflicts with the ledger's side-line share deadline; ledger wins, launch rides the side block's first call
metadata:
  type: feedback
---
At PLAN c20261015-001936 the router bead's addendum (PLAN c235305) said "step 6 launches the batch, then the placement
block", but the ledger's placement row said the block starts "at the latest at the 4th builder step after PLAN c232323",
which was the step before step 6. I first wrote notes by the addendum, then corrected them.

**Why:** the ledger's share deadline is program.md's rule (1 builder step in 4, blocks of 2); an addendum is my own
earlier wording and can drift from it.

**How to apply:** before ordering the side line "after step N", read the side line's row (next column) for its
"at the latest" step and count the steps since. If the main line has a background launch due, let its step leave a
LAUNCH note (committed launcher, not launched) and make the side block's first call run it. Related:
[[plan-rescope-method-to-routable-form-and-routes-outlast-steps]].
