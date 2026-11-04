---
name: plan-handoff-survives-but-plan-below-plain
description: E333 — movable plan copper survived FR (94-105%) yet only 1 of 3 boards gained, because the lay's own side-by-side mm was below what plain FR keeps; compare planned mm vs plain before picking boards; fold a new board into the pending version
metadata:
  type: feedback
---
Before naming boards for a plan hand-off version, compare the plan's own side-by-side mm with what the plain router keeps on that board, not only "does the plan survive import".
E333 (11-04): whole laid wires survived 94-105% on Control_20Board, srambo_1, karabas-nano, but planned 828/852 mm vs plain 996/928, so only karabas gained (+108 mm).

**Why:** a survival check passes even when the plan is worse than doing nothing; the limit was the lay, not the hand-off.
**How to apply:** spec hand-off diagnoses with three columns per board (planned / plain / arm) and gate on arm > plain. When one board passes while another version waits for the Referee, add it to that version (per-board plan, others untouched) so one screen scores both (E329 v61 = v60 + karabas). Related: [[plan-count-plan-coverage-before-multiboard-launch]].
