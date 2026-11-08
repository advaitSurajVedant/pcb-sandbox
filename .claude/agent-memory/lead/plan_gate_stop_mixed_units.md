---
name: plan-gate-stop-mixed-units
description: Builder STOP on an mm gate may compare our count-once mm with the designer's double-count mm (E465 s1 576 vs 889); re-read the unit before accepting
metadata:
  type: feedback
---
A builder's STOP on a length gate can mix units: E465 s1 laid 731.9 of 889 in the autopsy bundle unit (gate passed) but converted only our side to count-once (~576) and compared with the designer's 889 (double-count). The real fail was 13 hits from unmodelled stubs and a simplify tolerance.
**Why:** accepting it would have stopped the main bet on an arithmetic artifact; the gate was written in the autopsy unit.
**How to apply:** before accepting a STOP/GO on mm, check both sides are in the gate's unit; spec "both units, both sides" in the next bead and record the correction in the bead/STATUS. Also note designer detours (137 mm for 6.5 mm pin gap) cap straight-ribbon reach. See [[plan-keep-needs-planned-mm-first]].
