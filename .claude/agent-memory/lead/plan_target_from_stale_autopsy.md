---
name: plan-target-from-stale-autopsy
description: E512's target (62 free opens) came from the brief's v40 autopsy; v63/v68 had 5-10 free per seed, so the exp was dead on arrival
metadata:
  type: feedback
---
Before `exp new --target`, check the cause count in the NEWEST autopsy (`tools/autopsy.py summary`, v68 on 11-11), not the brief's WHERE IT FAILS line, which still reads v40 (champion question open with the owner).
**Why:** E512 (leftover-time finisher) targeted "62 free opens"; on v63's runs free was 10/9/5 per seed and v68's autopsy 6 of 110, so its own step 1 stopped it. A builder step spent on a stale premise.
**How to apply:** in any PLAN that opens an experiment, run autopsy summary once and quote its numbers in --target; v68 split was wires 58, via 33, walled 13, free 6. Related: [[plan-free-opens-check-runtime-vs-budget]].
