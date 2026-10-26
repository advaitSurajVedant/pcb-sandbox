---
name: plan-learn-use-fails-at-reach-change-signal-restore-env
description: 5th use of the corridor network (E115 rip-up) failed at the step's reach, not the network; next learn exp changes the training signal (partial score) and the environment (designer boards with nets removed), picks only among legal candidates, s1 headroom gate
metadata:
  type: feedback
---

When a learned model's use fails because the step around it barely runs (E115: tried 7 of 29 wires opens; capped,
child crashes, windows too big; network 1 freed vs plain 2), stop it on the plain arithmetic (even full reach at that
success rate can't meet the bar) and do not try a 6th use of the same imitation model. Open a learn exp that changes
what it learns from: E120 removes nets from designer boards (training authors), the finisher puts them back from up to
8 legal candidates, label = board partial score (D009), D006's "data/method/environment" answered by that setup,
D003 as a measure-only bundle-vs-single item in s1. Gate s1 on headroom (another candidate beats the plain pick on
10%+ of picks) so a no-headroom setup stops after one step.

**Why:** E076/E084/E098/E115 all imitated corridors and failed in the step that used them; the owner (D006, D009)
asked for a scored environment, not another use.
**How to apply:** E115-type job reads: the job's numbers are the last `{"arm"...}` JSON line of each
runs/builder/<exp>/<arm>_<board>.log; arms.json can be the earlier smoke run (300 s). Related: [[plan-learn-carrier-ended-directives-orphaned-new-use]].
