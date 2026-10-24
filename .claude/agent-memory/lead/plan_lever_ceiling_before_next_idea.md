---
name: plan-lever-ceiling-before-next-idea
description: Lever on a long no-gain streak (place 15) and designer files exist -> first step of the next idea measures the lever's ceiling (our router on the designers' placements)
metadata:
  type: feedback
---
When a lever's repeat watch is long (place: 15 in a row without gain, 10-24) and the suite holds the designers' own
result (place-v2: reference.kicad_pcb on all 35), spec the next idea's step 1 as the ceiling check: our router on the
designers' placements of the failing boards (a gpu-run job), with a pre-ruled stop ("designer cleans < 4 of 16 ->
placement is not the gap"). Nobody had measured it in 14 placement tries.
**Why:** E070's bus-crossing table showed per-feature diagnostics can each miss; the ceiling decides the whole lever.
**How to apply:** pair the job (launch step) with a cheap foreground table in the same bead; a big ceiling gap is also
the learning-slot trigger (learn from designers' placements). Related: [[plan-learn-bet-fails-twice-switch-to-dense-target]].
