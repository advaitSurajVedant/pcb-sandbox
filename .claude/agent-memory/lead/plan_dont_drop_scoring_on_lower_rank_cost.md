---
name: plan-dont-drop-scoring-on-lower-rank-cost
description: Keep a waiting version's Referee scoring when its own run cut opens, even if a diagnose shows a cost on a lower-ranked measure (v65 kept 11-07)
metadata:
  type: feedback
---
Don't stop a scoring-only experiment because another diagnose shows a cost on a lower-ranked measure (E415: v65 loses side-by-side length) or an oracle on other runs (E417) says the idea frees nothing, when the version's own run cut opens (E398 51->44).
**Why:** order is lexicographic (completion above length); the accepted RFC took scoring-only exps off the cap, so slot pressure is no reason either.
**How to apply:** let the Referee decide. Also: when both gpu slots are busy and only launch beads are ready, give the builder a P0 no-job core step (E430 diagnose, budget 1) and check every waiting version has a referee bead with a dep on its gate (v67 had none).
