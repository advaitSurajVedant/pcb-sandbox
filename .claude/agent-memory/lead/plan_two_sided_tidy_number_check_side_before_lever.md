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
routes, no routing), and require that more than half sit on the lever's side before the lever is built. Related:
[[plan-tidy-candidate-check-referee-median-rule]], [[review-closer-to-designer-one-sided-for-owner-reduce-numbers]].
