---
name: plan-located-miss-vs-failed-oracle-check-rule
description: When a diagnose locates the miss (E446 corridor far) but the oracle for that thing already failed (E381/E220), look for the planner rule that forces it (ribbon = one band) instead of a third oracle
metadata:
  type: feedback
---
E446 said our bus trunks run 22-24 mm from the designer's corridor; E381 and E220 had already handed designer corridors to the planner and lost. Instead of a third corridor oracle, compare the designer's shape (one wire per pin gap, 527/528) with our planner's rule (lanes offset from one spine, width = n x pitch) and diagnose whether the rule forbids the designer's shape (E447).

**Why:** a located miss plus a failed oracle means the planner can't use the right answer even when given it; repeating the oracle is what D005 complains about.
**How to apply:** at PLAN, run `exp similar` on the located fix; if an oracle failed, rg router/ for the structural rule and spec a count that tests it (budget 1, no job).
