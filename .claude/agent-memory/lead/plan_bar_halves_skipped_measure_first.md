---
name: plan-bar-halves-skipped-measure-first
description: Builder step improved one arm but skipped the bar's other halves (E238 s2: SEQUENCE 13->26 on designer plan; arm K and kicad-cli DRC never run) → spec part A = run the missing measurements on the current best before any new code
metadata:
  type: feedback
---
When a bar has several halves (two arms, a DRC check), builders spend the step on code for the arm they can move and
leave the other halves unmeasured (E238 step 2: designer-plan SEQUENCE 13 -> 26/44, own-plan arm K and the kicad-cli
DRC check not run, so the next PLAN cannot tell if the bar's other halves are close).

**Why:** without them, the next step's spec guesses; a pass on one arm can still be a NO-GO on the other.
**How to apply:** in the next bead, PART A = run every missing half of the bar on the current best (named command),
write the table, THEN new code (PART B). Done-when lists each half by name.
