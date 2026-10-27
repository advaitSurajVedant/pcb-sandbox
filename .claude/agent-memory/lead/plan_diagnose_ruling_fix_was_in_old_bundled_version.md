---
name: plan-diagnose-ruling-fix-was-in-old-bundled-version
description: Diagnose rules a fix (E170 DSN lacks per-pad clearance) but exp similar shows an old version already carried it bundled with other changes (E082 v48 no-gain); cap full -> off-cap diagnose reads the old version's record on the target board first
metadata:
  type: feedback
---

When a diagnose pre-rules a fix and `exp similar` shows an older experiment already shipped that fix bundled with
other changes that lost overall (E170 -> per-pad clearance in DSN; E082's fr-keepout-v48 had pad clearance + via
padstack + edge gap, no-gain, lost 2 clean boards), do not reopen the bundle. With the cap full (E161, E167, E169
scoring), open a 1-step off-cap diagnose (E171) whose first item is the old version's saved record on the target board,
then the designer's board against the rule, then scope (boards with such pads); pre-rule the fix as "the old part
alone, on the current version" when a slot frees.

**Why:** the bundled loss may hide that the one part worked on the target board; re-running costs nothing if the
Referee's saved run has it. Builder idle until the job ends anyway.

**How to apply:** run `exp similar` on the pre-ruled fix before writing its spec; read the old exp's change field to
see if the fix was a part of it; ask for its per-board record before any new run. Related: [[plan-cap-full-fix-ready-builder-idle-queue-not-diagnose]].
