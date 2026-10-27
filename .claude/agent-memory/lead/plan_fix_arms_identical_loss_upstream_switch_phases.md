---
name: plan-fix-arms-identical-loss-upstream-switch-phases
description: A clean-up fix replay gives identical boards both ways (E156 segment vs whole-wire delete) → loss is upstream (Freerouting's illegal copper); diagnose by switching the upstream tool's own phases (E166)
metadata:
  type: feedback
---
When a stage fix's replay gives the same boards in both arms (E156: deleting only DRC-bad segments vs whole wires, ExG 25/25, P8000 29/29, Aleste 747/747 open), stop it: the stage's granularity isn't the loss, its input is (ExG: Freerouting returns 100 DRC, 18 shorts with 1 open).

**Why:** two earlier diagnoses (E147 rule classes, E150 width/import) had already ruled out the hand-off; the remaining untested axis was Freerouting's own phases (optimizer, fan-out), which the freeze allows touching only as a bug fix.

**How to apply:** open a 1-step off-cap diagnose with arms that switch the upstream tool's phases (as now / optimizer off / fan-out off), counts under eval.drc board rules (not plain kicad-cli, see E152), pre-ruled: one switch halves errors+shorts with ≤3 more opens → bug-fix exp on all boards. Link it to the directive the stopped exp carried (D011) and update that directive's plan text. Related: [[plan-router-breaks-own-rule-check-width-import-first]].
