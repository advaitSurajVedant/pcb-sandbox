---
name: plan-oracle-fails-on-lay-move-learning-to-lay
description: When the designer's own plan does worse than no plan (E337 O 0.184 vs D 0.252), the lay is the failing part; move the learn bet to the lay (E338) and check E213 before any wire-by-wire spec
metadata:
  type: feedback
---
The designer-plan oracle (E337) lowered lay coverage (0.184 vs 0.252 default, 0/34 boards gain): the rigid full-width ribbon finds no path even inside the designer's corridor (387 no-path). Same finding as E133 (120-channel, 10-2x).

**Why:** every learn step since E335 ranked choices for a lay that can't lay the designer's own buses, so all were capped at 0.25.

**How to apply:** for D006 keep a learn exp on the failing part (E338: wire-by-wire lay, each wire = neighbour offset by one pitch as a HARD follow). E213 already tried wire-by-wire with lane distance as a COST weight (laid 74/87 but only 19% beside the neighbour; weights 5, 20 didn't pull in) — any wire-by-wire spec must say how it differs from E213. Related: [[plan-oracle-whole-plan-before-choice-search]].
