---
name: plan-gate-on-other-measure-rebase
description: A gate written in absolute share from one script's measure gets read by another script with a different baseline (E368 .225 bar vs plain .205; builder measured plain .167) — write gates as "arm >= plain + X on the same script"
metadata:
  type: feedback
---
Write oracle/lay gates as a margin over the plain arm measured by the same script on the same boards, not an absolute share copied from an earlier exp.

**Why:** E368 step 1 (11-04): bar .225 came from E364's read (plain .205); builder's e368_pick.py measured plain .167, pick .193 → "FAIL" by number though +.026 beat the bar's intent (+.020). Lead re-based and continued (budget +1).

**How to apply:** in --check, say "pick >= plain + .02 (same script)"; at PLAN, if a builder's plain differs from the one the bar came from, re-base to intent before stopping. Related: [[plan-compare-same-measure-same-boards]].
