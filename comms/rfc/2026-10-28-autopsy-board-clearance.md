# RFC: the autopsy should use the board's own clearance from its project file

Status: open · From: lead · 2026-10-28 · Needs: owner (tools/ is human-only)

In short: the autopsy, the tool that gives each open connection one cause (a free path existed, it needs a via, other
nets' wires block it, or pads or the edge wall it in), checks paths with a 0.15 mm gap on newer boards. Those boards
keep their real gap (0.2 mm or more) in their project file, which the tool does not read. So it calls some
connections "free" that the board's own rules would block: the builder measured 4 such on Aleste, and on the P8000
board the "free" count drops from 8 to 5 under the board's value. We plan from these counts, so wrong counts send work
to the wrong place. The question: may the tool read the project file's gap? Option A (I pick this): read the default
and per-class clearance from the project file (.kicad_pro, net_settings) and the board's rule file (.kicad_dru) when
they are next to the board, and only fall back to 0.15 mm when neither has one; it costs a small change and a re-run of
the autopsy on the scored boards (minutes). Option B: leave it; we then correct the counts by hand in each plan, which
is slow and easy to forget. If you don't answer, the counts stay as they are and the lead notes the overcount in plans.

## Problem
`tools/autopsy.py board_rules()` (lines 518-555) takes the clearance from a rules JSON if given, else from net classes
written in the board text (KiCad 5 only), else `PCB_AUTOPSY_CLEARANCE` or 0.15 mm. KiCad 6+ boards keep net classes in
`<board>.kicad_pro` (`net_settings.classes[].clearance`) and extra rules in `.kicad_dru`, so they get 0.15.
Evidence: E188 (runs/e188/summary.json, `autopsy_classes.clearance`): Aleste free 22 -> 18 with the netclass 0.2 mm;
P8000 (0.254) free 8 -> 5; ExG (0.203) unchanged.

## Proposed change
In `board_rules()`, before the 0.15 default: if `input_path.with_suffix('.kicad_pro')` exists, take the Default
class clearance (and per-net class clearances if the grid supports them; else the largest class clearance used by a
routed net); if a `.kicad_dru` has a `(constraint clearance (min ...))`, take the larger. Record `source`.
Test: Aleste, P8000, ExG autopsy free counts match E188's clearance column.

## Cost and risk
Free counts on the scored boards drop a little; older autopsy records are not comparable on "free" without a re-run.
