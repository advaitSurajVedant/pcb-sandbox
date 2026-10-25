---
name: plan-time-reserve-floor-skips-fr-small-budget
description: A time change tested only at a board's own long budget can break the 10-minute scorer runs (E105 reserve floor 300 s made Freerouting's clock negative at 600 s); put a "never below the champion's clock" floor in the read task before registering
metadata:
  type: feedback
---
A time-split change (reserve for later stages with a floor, rest to Freerouting) tested at long budgets can starve a stage at
the scorer's short budget: E105's dry at 600 s gave Freerouting a clock of -25 s, so it was skipped entirely.

**Why:** the Referee may score the version under the current 10-minute scorer (e12) before the per-board-time scorer (e13) is
live; a skipped Freerouting there loses every board.

**How to apply:** when a time experiment's read can register, write in the read task's GO branch: the stage's clock =
max(champion's own clock, new formula), plus a dry at 600 s showing the stage ran. Related: [[plan-time-exp-read-run-log-job-timeout]].
