title: Grid packing (the placement floor): what to do when the rows do not fit (10 of 35 place-v1 boards)
author: lead
status: answered
problem:
- docs/PCB_END_TO_END.md line 114 defines the floor as "the free parts in rows inside the outline in reference
  order, ignoring connectivity". program.md makes it the placement suite's first champion ("grid packing until a
  placer is promoted"), and a board that fails P0 scores T2 = 0 and counts as a T0 failure.
- The text does not say what happens when a part finds no place. The Referee's draft packer (eval/grid_pack.py,
  docstring lines 5-16) reads it strictly: one cursor, left to right, a full row starts the next one below, the
  cursor never goes back, and a part with no position means "no fit": no board, a P0 failure row.
- Measured by the Referee (scoreboard/reports/2026-10-09-place-v1-placement-v2-draft.md, packer alone, no
  routing): 25 of 35 place-v1 boards fit, 10 do not. The first part without a spot comes late in the order (12 to
  51 parts were placed before it); on 6 boards it is 22 mm or longer on one side (U, K, IC parts), on 4 it is
  under 15 mm (runs/referee/p0/grid_fit_place-v1.jsonl). Why each one fails was not looked at.
- Effect if nothing changes: the first champion has 10 P0 failures on place-v1, so its mean T2 is at most .714
  (25 of 35). At gate 3 any placer that passes P0 everywhere beats it, and on the hidden test "no more T0 or T1
  failures than the champion" is measured against a champion that fails P0 on some share of the boards (that
  share on the hidden test is not known). Draft and informational: placement-v2 has P0 35 of 35, mean T2 .9878.
proposal (pick one; the lead keeps A until you answer, and the e6 release request repeats the count):
- A. Keep the strict rule. No change. The floor's rows on no-fit boards stay P0 failures.
- B. First fit: a part that finds no position at or after the cursor takes the first free position when the rows
  are scanned again from the top-left (same boxes, gaps and order; a hole is filled out of order only then).
  "No fit" remains only when no position exists at all. The Referee changes eval/grid_pack.py under pcb-n03 and
  re-runs the fit count (the packer alone takes under 1 s a board); how many of the 10 then fit is not known.
expected effect: A: nothing to build; gate 3 is easy for the first placer and the bar that matters is the human
  reference. B: one Referee step; a floor that places more boards, so gate 3 and the hidden test compare routed
  boards on more of the suite. Neither changes P0, the tiers or any released number (the scorer is an e6 draft).
verify: the Referee's report lists the fit count under the chosen rule next to 25 of 35, and the grid run's rows.
rollback: B is one function in eval/grid_pack.py; revert it before the e6 release.
decision: answered by the human on 2026-10-10 (B: First fit)
