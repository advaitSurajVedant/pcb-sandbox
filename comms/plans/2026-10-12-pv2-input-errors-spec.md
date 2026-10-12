GOAL. On place-v2 (35 boards; the suite that decides placement promotions) the tier above completion (zero shorts)
and the clean count rest on readings nobody has explained. A measurement from stored files, no routing, no line.

WHAT THE LEAD READ (PLAN c20261012-080431; stored files, informational; runs/lead/plan-080431/look.py, look.json):
(a) clock_cb2 under placement-v4 (runs r1 and r2): p0_drc.json (the placed board before routing) and routed_drc.json
    each hold 5 violations of type shorting_items; the first pair is "PTH pad 1 [PROG_VCC] of R4" against
    "Segment [<no net>] of C7 on F.Cu". The row reads P0_ok true, tiers.T1_shorts 0, T2 .9912, clean_pass false.
    Grid packing fails P0 on this board in all 3 bar runs.
(b) NavigationThing_NavigationThing under placement-v4: tiers.T1_shorts 1 in both runs, yet neither DRC file holds a
    shorting_items entry. Under grid packing: T1_shorts 3 and p0_drc.json holds 2 shorting_items
    ("Polygon [<no net>] of svg2mod on F.Cu" against "Pad 4 [Net-(LED11-Pad2)] of LED12 on F.Cu").
Questions: does a part placed onto another footprint's copper pass P0 and escape T1; what does T1 count on
NavigationThing; how many of placement-v4's 19 to 20 unclean boards are unclean before the router starts?

INPUTS (read only). For the runs placement-v4-place-v2-e7-r1, placement-v4-place-v2-e7-r2, grid-place-v2-e7-aa1,
grid-place-v2-e7-aa2b, grid-place-v2-e7-aa3b: runs/eval/<run>/place-v2/rows.jsonl (fields P0_ok, tiers.T1_shorts,
tiers.T2_legal_completion, tiers.clean_pass) and per board p0_drc.json, routed_drc.json, placed.kicad_pcb,
routed.kicad_pcb, router.log. eval/suites/place-v2.json (the human-placed source board of each id, as
eval.place_suite resolves it). eval/ code for reading only. tools/kicad-cli for the DRC of a human-placed board (on a
copy under your run folder, with the DRC options the suite runner uses). python3 tools/board_summary.py for a board;
never read a .kicad_pcb whole.

DO (one step; no Freerouting start; no edit under router/, eval/ or data/; scripts under scripts/ or
runs/builder/pv2-input-errors/, each printing at most 20 lines):
1. table.tsv, one line per board and run (35 x 5): P0_ok, T1_shorts, T2, clean_pass; errors (severity error) by type
   in p0_drc.json and in routed_drc.json; how many p0 errors are still in routed_drc.json (same type, same two items).
2. pairs.tsv for every board with T1_shorts > 0 or a shorting_items entry in any of the 5 runs (at least clock_cb2 and
   NavigationThing): each item pair, the nets of both items, and its class: BOARD-OWN (the same pair is in the DRC of
   the human-placed board), PLACER-MADE (in p0_drc.json, not in the human-placed board's DRC), ROUTER-MADE (not in
   p0_drc.json). Name the code line that makes T1_shorts 1 on NavigationThing under placement-v4 and the item it
   counts; say in one sentence, with file:line, why clock_cb2's 5 pairs give T1_shorts 0 and P0_ok true.
3. For placement-v4's run 2: the unclean boards with T2 = 1 (complete, not clean), and the boards with at least one p0
   error that is still in routed_drc.json, each with its class by rule 2 (human-placed DRC only for boards on these
   lists; at most 12 DRC calls).

WORD, fixed before the data (placement-v4's two runs decide; grid's rows are context):
- PLACER-SHORT: at least one PLACER-MADE shorting_items pair on a placement-v4 board.
- PLACER-ERRORS: no such pair, but at least 2 boards whose only errors in routed_drc.json are PLACER-MADE p0 errors
  (a fix would make them clean; Gain rule 2 needs 2 boards).
- INPUT-CLEAN: neither.
WHAT FOLLOWS, fixed here. PLACER-SHORT or PLACER-ERRORS: the next PLAN orders placement-v6 = placement-v4 + the one
cause the table names (the active line's next method step); for PLACER-SHORT the finding also goes to the Referee as
a question about P0 (you create no evaluator task; write it in the handoff under "for the Referee"). INPUT-CLEAN: no
placement step follows; the tables go to the next PLAN and to step 4 of pcb-jy5i (T1 counts of both pipelines per
board). No routed trial follows by itself.

DONE WHEN. runs/builder/pv2-input-errors/ holds table.tsv, pairs.tsv and summary.json (the word, the counts behind
it, the file list); the handoff has the word, the lists of item 3 and the two file:line answers; every number is
labelled informational; `bd close` carries the word.

BUDGET. One step, 40 tool calls, CPUs 8-15,24-31. If the human-placed source board cannot be found through the suite
file within 5 calls: the classes read UNKNOWN, that part is NOT MEASURED, and item 1's table still ships.
