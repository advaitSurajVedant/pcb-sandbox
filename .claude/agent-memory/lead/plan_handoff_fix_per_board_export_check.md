---
name: plan-handoff-fix-per-board-export-check
description: Lane hand-off check per board before launch (E313 sc0t: P8000 129 mm "missing") — but the alarm was the check's own bug (hsnx5: DA2 lane saved as net DA0 + planned end trims); fix step verifies the check first
metadata:
  type: feedback
---
The E308 hand-off fix (lanes reach Freerouting as fix wire) read 0 missing on karabas; on P8000 the export check said
missing_mm 129.1 on 8 of 9 lane nets (ungated 0). The no-routing fix step (pcb-hsnx5, 11-01) found NO lost copper: the
check summed copper by net on ribbon.kicad_pcb, where KiCad saved the /DA2 lane (starts inside D1-2's pad) as /DA0
(80.7 mm), and the rest were the planned end trims at the stand-in pads. All 9 fix wires were in the DSN at full length.

**Why:** E306 showed copper missing from the dsn is where Freerouting lays other nets on our lanes (63/68 clashes), so a
launch with real missing copper wastes a 2 h job slot; but a check bug costs a cycle too.

**How to apply:** before any lane launch on a new board, run the 1 s export check on THAT board, read total missing_mm.
Over 5 mm: one capped no-routing step whose FIRST item is "compare planned lane length vs the fix wire in the DSN per
net" (is the check right?), only then hunt lost copper. Launch anyway the step after. Related:
[[plan-fr-ignores-fixed-copper-start-at-pad]].
