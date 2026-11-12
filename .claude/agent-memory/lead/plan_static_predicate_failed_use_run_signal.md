---
name: plan-static-predicate-failed-use-run-signal
description: When no static board check scopes a fix (E523 margin for ExG), trigger it from a run signal (legalize deletions, E524); step notes are builder-only in lab.py
metadata:
  type: feedback
---
A fix that helps one board and hurts others (E506/E508 margin: ExG 9->2, 74Logic 0->1, mppt 1->3) could not be scoped by any static pad check on the bare board (E523 NO-PREDICATE). A run signal did split them: plain-pass legalize deletions ExG 41-76, P8000 147, ThinkerShield 11, 0 on every hurt/clean board (E524 s1, T=20, restart fits budget).
ExG rounding/width mismatch is refuted three times (E147/E150/E506): don't reopen it.

**Why:** two cycles were spent on static predicates; the deciding difference was in what our own pipeline does to the board, not in the pads.
**How to apply:** when scoping a fix, first ask which logged stage count already differs between gain and loss boards. Read rule for a triggered arm: split rows by fired/not-fired, not by board name; a restart over budget = TIME, read apart. Base of the same-job test must already carry the parts not under test (rings in v69), else gains get mis-attributed. `lab.py exp step` is builder-only: the lead puts its notes on beads/STATUS. Related: [[plan-canary-loss-split-rule-parts-scope]].
