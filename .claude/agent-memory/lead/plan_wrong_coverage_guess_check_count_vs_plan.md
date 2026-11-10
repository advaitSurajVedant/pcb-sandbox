---
name: plan-wrong-coverage-guess-check-count-vs-plan
description: Lead guessed "plan covered 1 of 3 bus nets" from an import measure; builder found plan file had all 3 (E492 s3) - open a 1-step no-job count before strategy
metadata:
  type: feedback
---
When a bus measure at import shows a planned net short (E492 arm O: KK0 35 / KK2 29 mm), don't write "the plan didn't carry it" from that number: the plan file had all three nets at ~230 mm and the import log 0 dropped wires.
**Why:** the measure, the import or the plan's coords can each explain it; strategy built on the wrong one picks the wrong main bet.
**How to apply:** check the plan file before stating coverage; if plan and measure disagree, a 1-step no-job diagnose (pcbnew mm per net/layer vs plan vs measure, call MEASURE BUG / IMPORT LOSS / PLAN ELSEWHERE) before the strategy step (E493). Related: [[plan-planned-gap-check-plan-file-per-layer]].
