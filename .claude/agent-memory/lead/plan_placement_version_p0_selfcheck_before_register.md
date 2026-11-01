---
name: plan-placement-version-p0-selfcheck-before-register
description: A placement version that routes trial layouts can write the trial copper as its output (E297 P0 18/35, model never judged) → every placement spec needs a P0 self-check before register
metadata:
  type: feedback
---
E297 (learned placement pick, joint-search-v8) routed the model's top layouts and wrote the routed trial board as the
placed output: the Referee found tracks/vias added on 17 of 35 boards and a changed zone on 1 (P0 fails 18/35, clean
2 vs 19). The verdict was "broken"; the model's pick was never judged and a Referee run was spent.

**Why:** the builder's own checks read the pick's routed opens, not the output file's legality.

**How to apply:** every placement version spec (learn or place lever) says: before `lab.py version add`, count
tracks/vias/zones in output vs input on all suite boards (0 differ). After a "broken" output bug, open a --bugfix
experiment with budget 2 (E300), not a stop of the line.
