---
name: plan-via-opens-have-no-blockers-rip-nothing
description: E242 s1 ripped a 3 mm window around via spots (36-133 nets) and lost 40-280 opens, though autopsy via-cause opens have blockers [] — rip nothing for via cause
metadata:
  type: project
---
For via-cause opens the autopsy lists `blockers: []` (runs/autopsy/<run>/<suite>/<board>.json, `list[]` records with
`class`, `a`, `b`, `blockers`). A path with one layer change fits around the copper already laid, so a finisher for
that cause should lock all copper and rip nothing. My E242 bead added a 3 mm rip window the exp's `change` text never
had; it touched 36-133 nets per board and every arm ended 40-280 opens worse (M beat R/N by only 10-15).

**Why:** I specced from my memory line ("local finisher w/ rip window") instead of reading the cause's own record.
Rip windows suit the wires cause (blockers non-empty), not via.

**How to apply:** before speccing a finisher, open one autopsy record of the target cause and check `blockers`; rip
only what the record names. If a lock-all route still fails on via opens, test the autopsy's own path for legality
(E242 s2 arm A, pcb-rfh0) before blaming the router: the via class may be mislabelled. Related: [[plan-post-route-stage-budget-frozen-go-local]].
