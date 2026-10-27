---
name: plan-drc-count-check-rule-source-before-ruling
description: Before ruling on a builder's DRC error count, check which rules the DRC call used (plain kicad-cli on a copied board = KiCad default 0.2 mm; legalize/Referee = eval.drc rules_from=input + POLICY)
metadata:
  type: feedback
---

A builder's DRC error count can come from a different rule set than the one the Referee scores with. E151 and E148's reads
ran plain `tools/kicad-cli pcb drc` on boards in run dirs (no project file -> KiCad default 0.2 mm clearance) and found
454-475 clearance errors on PSLab's plan arm; legalize (eval.drc.run rules_from=input_board, severity_overrides=metrics.POLICY,
the Referee's way) saw 0 clearance, 8 courtyard. I ruled E151 (a) and ordered a 0.05 mm planner margin before noticing.

**Why:** a phantom error count sends a fix at the wrong part (margin costs room) and a pick key built on it can reject the
better arm.

**How to apply:** when a diagnose or read reports DRC errors that legalize "did not see", `rg -n "drc" scripts/e<N>_*.py`
first; if the call is plain kicad-cli, open a 1-step off-cap diagnose (E152 pattern) that counts both ways on the same
board, pre-ruled, before the launch. Specs that count errors should name eval.drc.run(rules_from=input, POLICY).
Related: [[plan-router-breaks-own-rule-check-width-import-first]].
