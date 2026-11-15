---
name: plan-check-other-board-dru-before-reusing-fix
description: Same symptom (legalize-born opens) on a second board ≠ same cause; read its .kicad_dru and the version map before extending a fix (Aleste vs ExG, E555/E556)
metadata:
  type: feedback
---
When a fix for one board's legalize losses (ExG dru neck, E555) looks like it would cover another board with the same symptom (Aleste +17 born at legalize), first grep the other board's input.kicad_dru for rule names/constraints and the version map (lab/versions/fr-keepout-v71.json) for margin/rings. Aleste had only 3 net width rules (no neck) and v71 no margin, and its gaps (0.08-0.17 mm) were not rounding, so a separate diagnose (E556, geometry match, not uuid) was the right step.
**Why:** memory already caught "diag CALL = existing dropped switch" once; one rg of the dru took 1 call and split the causes.
**How to apply:** at PLAN, `grep -o '(rule "[^"]*"'` and `(constraint ...)` on the board's dru + rg the version map before writing a fix or diag bead. Also: `bd update --notes` replaces notes; use --append-notes.
