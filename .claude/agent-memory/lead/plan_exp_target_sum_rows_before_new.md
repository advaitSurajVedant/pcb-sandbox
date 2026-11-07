---
name: plan-exp-target-sum-rows-before-new
description: exp new --target is not editable afterwards; E407 target said "10 opens, wires 4" while the table summed to 12 (wires 6), so sum the table's rows first and correct in the bead
metadata:
  type: feedback
---
Sum the source table's rows (per arm, incl. the base opens) before writing --target in `lab.py exp new`; lab.py has no edit for it.
**Why:** E407 (11-07) target mixed two counts (10 new opens from E406 s1 vs merge-C causes 12 incl. base 2, wires 6); only the bead spec carries the right numbers.
**How to apply:** when a target quotes a builder table, add the cells first; if wrong after creation, put the corrected counts in the bead -d and the next step note.
