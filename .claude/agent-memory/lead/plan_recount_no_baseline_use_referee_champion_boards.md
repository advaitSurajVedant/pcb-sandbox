---
name: plan-recount-no-baseline-use-referee-champion-boards
description: Builder recount under board rules shows big error counts on boards with no plain-router board saved (E161 74Logic 498, Horticulture 229) → baseline = same score() on the Referee's scored champion boards; pre-rule keep key
metadata:
  type: feedback
---
When a builder recount gives large DRC error counts on boards where the champion's own arm was not saved
(E161: kept plan boards 74Logic 498, Horticulture 229 errors, boards the Referee scores clean under v40), don't rule
the errors illegal or harmless. Spec the read to run the same score() on the Referee's own scored champion boards
(the scoring job's out dir) and print errors by DRC type; pre-rule: plan errors above the champion's → keep key
becomes "no short, errors ≤ champion's, then fewer opens" (E148 lesson).
**Why:** a keep key that ranks opens before DRC errors can keep illegal copper; without a baseline the count can't say which.
**How to apply:** any read where a keep/pick rule chose a board with many errors and no same-run compare exists.
