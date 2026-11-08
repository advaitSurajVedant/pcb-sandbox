---
name: plan-gap-fix-board-only-open
description: E423 GO failed 1/4 but the 1 was poncho's only open → check a board's open list before stopping a partial fix; one-class boards (PSLab) can't have a max-class gap fault
metadata:
  type: feedback
---
A fix that fails its GO count can still turn a board clean: E423 closed 1 of 4 sealed ends, and that one (GND) was ponchoeduciaaiot's only open in v63 run 3, so the follow-up bugfix (E424) gates on "poncho clean or >= 2 closes".
Also: a "max net-class gap" fault can't exist on single-class boards (PSLab, one class 0.156), so check class count before blaming the gap.

**Why:** a lexicographic gain is a whole board clean; per-end counts hide it.
**How to apply:** at a stop, `rg -o '"net": ?"[^"]+"'` the board's autopsy JSON (runs/autopsy/<run>/dev-v2-rs2/) to see its open list; the cause key isn't "cause" there.
