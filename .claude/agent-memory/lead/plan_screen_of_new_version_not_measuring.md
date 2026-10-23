---
name: plan-screen-of-new-version-not-measuring
description: A Referee screen of a newly registered router version is NOT measuring (program.md cap = measuring, re-measuring, scorer work); say so in the bead so it runs at the cap
metadata:
  type: feedback
---
A screen of a new candidate version scores builder work, so it does not count against the 1-in-5 measuring cap; pin moves, re-bars, noise files and releases do.
**Why:** pcb-cfpw's spec (10-22) called the v44 screen "MEASURING" while the REVIEW ruled it not; a fresh Referee at the cap would hold it back for 7 steps.
**How to apply:** every conditional screen bead says "NOT counted as measuring, goes before <measure task>"; reuse the STEP 0 "nothing registered" close + written --stop rule (pcb-gw0s). Fast-loop template for v40-based switches: scripts/v40_fast.py + v42_launch.sh pattern, extra switches via argv (pcb-u9ks).
