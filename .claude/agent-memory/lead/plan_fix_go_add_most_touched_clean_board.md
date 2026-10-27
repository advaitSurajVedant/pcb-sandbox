---
name: plan-fix-go-add-most-touched-clean-board
description: When a stage fix passes on the target board's saved file, add the clean board the fix touches most as a full-run no-regression check before the Referee scores it (E169 wavegen)
metadata:
  type: feedback
---
A bug fix in one stage passed its replay on the target board (E169: ExG 100 errors+18 shorts -> 0, opens 24 -> 1), and the builder counted which boards the stage touches (7 of 56; wavegen most, 42 wires, clean under v40). The planned full-run check had only the target and a control the fix never touches (P8000, 0 necked wires), so it could not catch a regression.

**Why:** a 3-run Referee score on 56 boards costs hours; a clean board that loses clean under the fix is the cheapest NO-GO to find in one foreground step.

**How to apply:** in the full-board step after a GO replay, run target + untouched control + the clean board the fix changes most, in one foreground pool; pre-rule "register only if that board stays 0 open / 0 shorts / 0 DRC". Related: [[plan-diagnose-finds-our-postprocess-moves-copper]].
