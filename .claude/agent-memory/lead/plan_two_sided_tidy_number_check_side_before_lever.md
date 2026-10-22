---
name: plan-two-sided-tidy-number-check-side-before-lever
description: Before speccing a lever that pushes a two-sided "closer to designer" number one way (e.g. fewer bends), count small boards where ours sits above vs below the designer; the median only moves if most sit on the lever's side
metadata:
  type: feedback
---
A lever that moves a two-sided tidiness number in one direction (straightening cuts bends) can act on almost every
board and still read M = 0: tidy-small step 4 (pcb-mi9j, 593d1075) changed 24 of 25 small boards, bends went
11 closer | 12 further, because our router already bends LESS than the designers on many boards.

**Why:** the Referee's tidy rule reads the median board per band against the designer, both ways for m3/m5/m6
(only vias and main-axis share are one-sided). Overshooting past the designer counts as further.

**How to apply:** at PLAN, put "per board, is ours above or below the designer on <number>?" in PART 1 (stored
routes, no routing), and require that more than half sit on the lever's side before the lever is built. Do it PER BAND for every chosen
number: the gain needs 2 numbers in ONE band, and a number with many equal-at-0 boards can't move that band's median
(PLAN 142800, 10-22: small m6 9 below/6 above/10 equal -> no; medium m5 7/11 + m6 6/11 below -> aim the pack pass
at small+medium). Result (pcb-n6c8, d82e55e7): packing's upper bound moved m5 in BOTH bands but m6 in neither (pairs,
not 3+ bundles) -> one number short. A lever aimed at 2 numbers usually moves 1: spec the PART 1 upper bound per
number and plan the 2nd number's lever for the SAME band (stacked on the 1st) before the line's last step. Source: runs/referee/pcb-932l/numbers.jsonl (side r1 vs designer, field clean, band). Related:
[[plan-tidy-candidate-check-referee-median-rule]], [[review-closer-to-designer-one-sided-for-owner-reduce-numbers]].
