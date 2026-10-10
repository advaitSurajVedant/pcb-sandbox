---
name: place-p0-calibration
description: P0 (eval/placement.py) vs human references - 139 real boards, two pad-box artifacts found 2026-10-09, how to rerun the calibration
metadata:
  type: project
---

P0 calibration of eval/placement.py on the builder's human references (pcb-n03 step 1c, 2026-10-09, e6 draft):
eval P0 agreed with the builder's place_p0 on all 139 boards (55 pass, 84 fail); 6 rejects had no rule in
docs/PCB_END_TO_END.md section 3 behind them.

**Why:** two scorer artifacts in the pad-box path for parts without a courtyard: (1) a footprint with no pads and no
courtyard (logo, enclosure or heat-sink drawing) falls back to its whole bounding box; (2) pcbnew
`pad.GetBoundingBox()` is a board-frame box, so the merged box of a part at 45 degrees is about twice the part.
Fixing (2) changes what P0 accepts, so it needs the lead's reading of "pads' bounding box" first.

**How to apply:**
- Rerun after any change to eval/placement.py: `uv run python runs/referee/p0cal/p0cal.py` (move p0cal.jsonl aside
  first; it skips finished boards), then analyze.py and evidence.py. 12 s for all boards. Report:
  scoreboard/reports/2026-10-09-place-p0-calibration.md.
- Own-frame pad box recipe (verified by pad-centre containment): runs/referee/p0cal/skew_check.py.
- Reconcile the builder's row counts with the directories before quoting them: the "140 references" held a stray
  test copy (`t1`), and one "selectable" board had 0 free parts. See [[pcbench-input-errors]].
- No human reference exercises the keep-out rule; only the canary tests it.
