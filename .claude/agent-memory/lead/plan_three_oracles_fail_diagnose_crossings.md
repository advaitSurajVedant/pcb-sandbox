---
name: plan-three-oracles-fail-diagnose-crossings
description: After 3 designer oracles failed to lift the bundle plan (E215 layer, E219 via rows, E220 corridors 53<60) and bundle-first full route lost (E216 5x opens), learn slot → diagnose of OTHER nets crossing bundles (E221), not another bundle-path model
metadata:
  type: project
---
When every designer oracle for the bundles' own paths fails (E215 layer, E219 via rows 58<60, E220 whole corridors 53 vs 60, wrong-corridor 52), stop the learn exp and do NOT train a bundle-path model. The main bet's failure (E216: bundles laid first → karabas 122-127 opens vs v40 22, P8000 32-34 vs 18, FR to the clock) points at the nets that must CROSS bundles. Learn slot → a budget-1 diagnose on designer boards (E221): who changes layer at each crossing, 3 plain rules, 90% bar → rule into core, else labels for the next model.

**Why:** the plan's paths weren't the limit; walling of the single nets is the new suspect, and no experiment had counted crossings.
**How to apply:** chain beads read (main bet) → diagnose → main-bet fix (p0, made next PLAN with dep on the diagnose) → side exp (p1). Use separate bd create calls (no $(...) in Bash: the hook refuses it), then bd dep add. See [[plan-partial-oracles-fail-test-full-path-ceiling]].
