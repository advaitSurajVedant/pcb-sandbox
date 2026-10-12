---
name: pad-on-netless-copper-ruling
description: pcb-x3di ruling (2026-10-12) on a placer's pad sitting on netless copper: T1 and P0 stay as released; the replay tools and what the question's P0 rule would have flipped
metadata:
  type: project
---

Ruling of 2026-10-12 (pcb-x3di, closed): a placement that puts a pad on netless copper is NOT a P0 failure and
not a short unless two nets are joined. Both answers NO, no request filed.

- T1: clock_cb2 under placement-v4 (place-v2, r1..r3): C7's 5 netless F.Cu lines touch R4 pad 1 only; gaps to
  C7's own pads .40 mm and more. One net on netless copper = a T3 error (eval/metrics.py:180-182, 204-206).
- P0: a closed list (docs/PCB_END_TO_END.md:70, 77-81; program.md:9-12). Widening it changes program.md's Goal
  contract (program.md:17): the human's decision, through the lead.

**Why:** the contract already ranks each contact (two nets = T1, one net = T3) on the routed board, which keeps
the placed pads; voiding a board for a DRC error would rank one contact by its author and make P0 read the human
placement. The question's P0 rule would flip 21 main rows (place-v1 grid 6, place-v2 grid 9, placement-v4 on
place-v2 6) and move both grid bars (.722373 -> .666784, .598461 -> .527425).

**How to apply:** if the question comes back (placement-v6 = copper contact, or a new suite), point to
runs/referee/pcb-x3di/ruling.md and re-run the tools there instead of ruling again:
- q1.py: geometry of a footprint's copper lines against its own pads (scorer's pad model); count.py: candidate
  rules replayed over the stored e7 placement rows from DRC JSON alone; verify.py --check: every cited number.
- Nets can be read from DRC item descriptions ('[NET]', '[<no net>]', text items have no bracket): count_shorts
  replayed that way gave the stored detail.shorts on 444 of 444 rows. Keep that check; it can fail.
- A stored p0.json says how P0 measured a part (geometry.parts: courtyard false, extent "pad box").
- Open limit, not checked: whether KiCad reports a footprint's copper line touching its OWN pad; the bridge count
  takes nets from KiCad's entries only (eval/metrics.py:205). No stored row shows such a bridge. A fix = a release
  with a canary.
- Lessons: verify per run before writing "in all three runs" (clock_cb2's T3 is 15, 15, 14); a `cd` before jq in
  a compound command is refused (one call lost); a ruling of "no change" still owes the count of what a yes
  would flip.

Related: [[place-v2-version-runs]], [[place-p0-calibration]], [[kicad-cli-drc-quirks]]
