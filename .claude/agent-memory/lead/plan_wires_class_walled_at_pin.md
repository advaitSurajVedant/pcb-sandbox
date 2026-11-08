---
name: plan-wires-class-walled-at-pin
description: E421 shove 0/6 because 4 "wires" opens had no path with all copper passable; check that before a wire-moving repair. Also brief open count ignores the scoring-free cap rule.
metadata:
  type: project
---
Before a wire-moving repair (lift, shove) on autopsy "wires" opens, ask whether a path exists with every other net's copper passable. E421 (11-07): 4 of 6 (poncho GND, PSLab MICout, SDA, SCL) had none: walled at the pin (pad start cell, edge/keep-out/hole cells), so lift (E418-E420) and shove could never close them. E422 diagnoses which (neck, pour-only join, grid fault).

**Why:** three experiments spent steps on repairs whose ceiling was set by the pin, not the blockers.
**How to apply:** spec "relaxed path with all copper passable" as the first column of any wires-repair table.

Cap rule (RFC accepted 11-07): `lab.py exp new` skips scoring exps with no [E<n>] builder bead; `lab.py brief` still prints them in "N of at most 3". Trust exp new, not the brief count. Related: [[plan-blockers-by-lift-test-not-hit-list]]
