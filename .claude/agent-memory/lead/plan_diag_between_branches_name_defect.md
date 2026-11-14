---
name: plan-diag-between-branches-name-defect
description: Diag result met count gates but failed a legality clause (E537 finisher 14 closed + 4 edge DRC, later an artifact) → stop with KEEPS-ON-COUNT + named defect, follow-up fixes the defect then all-board offline replay
metadata:
  type: feedback
---
When a diagnose result passes its count gates but breaks a legality clause (E537: own finisher closed 14 of 40 on Aleste in 44 s, but 4 copper_edge_clearance errors), rule it at PLAN as "KEEPS-ON-COUNT with a defect", write the legal gain as a range (10-14, since eval treats edge clearance as illegal copper), and open a follow-up whose step 1 fixes the defect under a flag and replays offline on all unclean stored boards x 3 seeds, measured by eval's unconnected_legal (E538).
**Why:** a 13-hour Referee job is a poor filter for a 1-minute offline replay; and the old version (E501/v68) lost because of time taken, not the finisher — why-new must name the mechanism (`exp similar` scored E501 only 0.33).
**Correction (E538, 11-14):** the 4 edge errors were an artifact: DRC ran without the board's .kicad_pro (KiCad default 0.5 mm v rule 0.3). Before ruling a DRC defect, check the DRC ran with the project file and the same rule source as the Referee's e14 DRC.
**How to apply:** also check same-job baseline files (runs/eval/<line>@<v>-e14-t*/…/results.jsonl tiers.detail.unconnected_legal) at PLAN and write numeric rules into the referee bead so the verdict never waits on me. See [[plan-rule-call-from-job-output-close-beads]].
