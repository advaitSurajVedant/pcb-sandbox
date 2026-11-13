---
name: plan-trigger-threshold-from-old-version
description: Run-signal trigger calibrated on an older version never fired (E524: 20 from v68's 76, v69 base 15) and builder harness did not reproduce Referee's ExG (4 v 12)
metadata:
  type: project
---
E524 (11-13): a trigger "legalize deletes >= 20" set from v68 (76/run on ExG) fired on 0 of 18 rows on v69 base (ExG 15, Thinker 13), and the read rule had no "0 fired rows" branch. The builder harness also gave ExG 4 open (all free) every run while the Referee's v69 autopsy had 12 (walled 7).
**Why:** the base changed (rings) between calibration and launch; harness differs from Referee's scoring.
**How to apply:** for any run-signal trigger, require the launch bead to dry-run the signal on the SAME base version and print it before launch; add a 0-fired branch. Before gating on a board, check the harness's base number against the newest Referee autopsy for that board. Free replicate band from E524 (6 same-code runs): P8000 2-6, mppt 1-5, Thinker 0-3, ExG 4. Related: [[plan-static-predicate-failed-use-run-signal]].
