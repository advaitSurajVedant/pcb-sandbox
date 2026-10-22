---
name: plan-cut-self-specced-rescores-when-measuring-above-cap
description: PLAN - a re-score queue I specced (not program.md) is measuring; rg program.md, keep only rows a decision needs, drop the rest while above the cap
metadata:
  type: feedback
---
Before carrying a queue of re-score jobs (e.g. after a pin move), `rg -n -i "re-scor|pin" program.md`: if program.md does not ask for them, they are my own measuring work. While the measuring share is above its cap (program.md: 1 in 5), keep only the rows a decision needs (the bar for a pending screen) and drop the rest in a bead note; put "oldest waiting screen/confirm of a registered version first" as the launch order.
**Why:** PLAN c20261016-174558: pcb-it1r step C queued placement-v4 and grid packing re-scores under pin v34 (~3 h of Referee job time) that no decision used, with measuring at 10 of 20 vs cap 4.
**How to apply:** at every PLAN with a multi-job Referee queue; pairs with [[plan-order-multi-job-rescore-by-deciding-rows]].
2nd case (PLAN c20261021-212905-c1, split of turn-capped pcb-nc4l at 3 of 20): a 1-min re-score that only a later screen needs (and only on one verdict) goes INTO that screen's launch step as a conditional part, so the release's bump request alone is the cap step; `bd dep add <screen> <new bead>` when the old dep closes.
Also: `bd update <id> --append-notes "$(cat file)"` and `bd create ... --body-file file` passed the shell guard (2026-10-16); long specs go in runs/lead/<cycle>/ files.
