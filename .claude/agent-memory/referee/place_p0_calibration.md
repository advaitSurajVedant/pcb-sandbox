---
name: place-p0-calibration
description: P0 (eval/placement.py) vs human references - 139 real boards, pad-box readings (board frame 55, own frame 59, shared area 61 pass), how to rerun the calibration
metadata:
  type: project
---

P0 calibration of eval/placement.py on the builder's human references (pcb-n03, 2026-10-09, e6 draft, informational):
step 1c draft 55 pass / 84 fail of 139; step 1b with ADR-0007 as written (own-frame pad box as an oriented
rectangle; no extent for a footprint with no courtyard and no pads) 59 / 80, not the 61 I had predicted.

**Why:** the own-frame pad box is NOT a subset of the board-frame box: on a part with round pads at 45 degrees the
oriented rectangle's corners reach past the box merged from the circles. One reference flipped pass -> fail
(Photodiode_dethead, 0.034 mm2) and one expected flip did not happen (HIDIRT addon, 0.062 mm2). My 1c evidence
looked only at pairs that already overlapped, so it could not see new pairs. The lead had called any pass -> fail
flip a bug to fix; it was the reading itself, so I left the scorer at the ADR and asked the lead (what-if measured:
own-frame box cut to the board-frame box gives 61, exactly the six named boards).

**How to apply:**
- Before predicting what a rule change does to a suite, rerun the whole suite with the change (12 s here); evidence
  on the items that fail today says nothing about items that pass today.
- A flip that follows from the rule's reading is a decision for the lead (ADR), not a scorer fix: measure the
  alternative as a what-if without editing eval/ (runs/referee/p0cal/whatif_1b.py patches placement._GEOM in memory).
- Rerun: `uv run python runs/referee/p0cal/p0cal.py --tag _<name>` (rows p0cal_<name>.jsonl, detail_<name>/), then
  compare_1b.py (edit the file names). Report: scoreboard/reports/2026-10-09-place-p0-calibration.md.
- Pin any command to CPUs 8-15,24-31 with `python3 runs/referee/pin.py <cmd ...>` (taskset is refused,
  see [[bash-permission-check]]).
- Reconcile the builder's row counts with the directories before quoting them: the "140 references" held a stray
  test copy (`t1`), and one "selectable" board had 0 free parts. See [[pcbench-input-errors]].
- No human reference exercises the keep-out rule, and no footprint without pads is free (fixed.json fixes them all).
