GOAL. A ruling, with numbers, on two scorer questions that the builder's stored-file measure raised (pcb-uls7, word
PLACER-SHORT; comms/handoffs/builder/2026-10-12-pcb-uls7.md). No routing, no tools/holdout call, NO edit under
eval/ (a hidden test may be live: this task is made to run beside it). A change, if you want one, is a request to
the human, not an edit.

WHAT IS KNOWN (builder's and lead's reads of stored files; informational; check them, do not trust them).
- place-v2, clock_cb2 under placement-v4, runs 1 and 2 (runs/eval/placement-v4-place-v2-e7-r1 and -r2,
  place-v2/clock_cb2/p0_drc.json and routed_drc.json): 5 shorting_items entries, pad 1 of R4 (net PROG_VCC) on 5
  netless F.Cu segments of C7's footprint; in the placed board before routing and still in the routed board. The
  human-placed board has none (runs/referee/place-v2-release/drc/clock_cb2/p0_reference.json). P0 reads ok and
  T1_shorts reads 0.
- Why, as read in the code: eval/placement.py:371-382 and 422-423 turn only courtyards_overlap, the outline,
  keep-outs and parse differences into P0 reasons; eval/metrics.py:201-206 counts a short group as (nets touched
  minus 1), and a net pad on a netless item touches 1 net.
- NavigationThing under placement-v4 reads T1 1: pads of two nets on the board text 'Robotika Brno' (clearance
  entries at 0 mm, no shorting_items entry). Grid packing reads T1 3 there and has 2 shorting_items entries on
  clock_cb2 before routing (runs/builder/pv2-input-errors/pairs.tsv, table.tsv).

QUESTION 1 (T1). Do C7's netless segments touch C7's own pads in the stored routed board of clock_cb2 (read the
footprint's segments and pads with a small script or tools/board_summary.py; never the whole board file)? If yes,
PROG_VCC is joined to C7's pad nets through the segment and T1 0 is a miss of the scorer: say which line would
have to count it. If no, say what the 5 entries cost the board in the goal contract's order as scored today
(a DRC error only, tier zero DRC errors).

QUESTION 2 (P0). Should P0 fail a placement whose DRC before routing has a shorting_items entry, or a clearance
entry at 0 mm between a pad and netless copper, that the human-placed board lacks? Rule on it from
docs/PCB_END_TO_END.md's P0 definition and the goal contract (illegal copper never counts; a shorted pad is an
error no router can remove). Write the ruling with file and line.

THE COUNT, before you write any request. Replay, from stored DRC JSON only, what your ruling would change over
every stored e7 row of place-v1 and place-v2 (the grid bar runs, placement-v4, placement-v5, joint-search-v2):
one row per board and side whose P0 or T1 would flip, to a file under runs/referee/. Fixed before the count: a
ruling that flips a grid row changes a published bar, so it needs a release with the bars published again; a
ruling that flips only placer rows still needs a release (any eval/ edit does).

DELIVER. (1) A note on this bead: both answers, the flip count per suite and side, the file. (2) If you want a
change: a request to the human under comms/rfc/ (skill: write-rfc; it starts with the plain paragraph "In
short: ..."), the diff as a patch file beside it, NOT applied, and what it costs (which bars are run or scored
again; no monthly hidden-test run). If you want none: the reasoning in the note, and close.
NOT IN THIS TASK: the hidden test of pcb-ne85 does not wait for it (both sides are scored by the same released
check). No verdict, bar or champions.json changes here.

LOAD. Any replay on CPUs 8-15 and 24-31 (os.sched_setaffinity inside the script), foreground, each call under 10
minutes. If pcb-ne85 is your in-progress task, its one bare status call comes first in the step, as it says.
DONE WHEN. The note exists and either the request is filed or "no change" is written with its reason; close.
BUDGET. One step, 40 tool calls.
