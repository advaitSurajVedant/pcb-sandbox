---
name: plan-oracle-gate-twice-final-bar
description: E344 learned fan-out passed a thin oracle gate (designer fan-out +.058 coverage vs bar .05) and the model got +.03, same as a plain rule; set oracle gates at about twice the final bar and compare part-oracles (fan-out .338 vs whole path .557) first
metadata:
  type: feedback
---

A learned model recovers about half of its oracle's headroom (E344: designer fan-out ceiling +.058 coverage over our
search; model +.030, plain exit rule +.032, sign test p=.19). A gate of oracle >= final bar leaves no room.
Comparing oracles for each part (designer fan-out only .338 vs designer whole path .557, E346 arm P) shows where the
length is lost before a model is trained for a part that holds little of it.

**Why:** two learn exps (E342, E344, 12 builder steps) were spent on a part whose full oracle was worth only +.06.

**How to apply:** for a learn exp, step 1 = oracle of the part on the current plan; gate at >= 2x the final bar
(E347: CP - SP >= .05 gate for a .03 final bar is the minimum; prefer the larger part's oracle). Always include a
plain-rule arm in the gate step. See [[plan-learn-pick-already-best-oracle-gate]].
