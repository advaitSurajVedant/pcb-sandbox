GOAL. Whether placement-v4 and joint-search-v2 could each be promoted on place-v1 as far as the suite's own comparison
goes (eval/PROTOCOL.md section 6 and what section 11 says for place-v1), before a hidden-test run is spent on a
promotion. No promote decision exists yet for a placement or search version: the e7 reports hold a line_gain only.
Stored rows only: NO routing, NO eval/ edit. It may run beside a live hidden-test job (it calls no tools/holdout).
Measurement, no method line, counts on none.

INPUTS (e7 rows, each <run>/place-v1/rows.jsonl under runs/eval/).
grid packing: grid-place-v1-p1-aa1-e7, -aa2-e7, -aa3-e7 (bar file scoreboard/baselines/grid-e7-place-v1.json).
placement-v4: placement-v4-place-v1-p1-e7, placement-v4-place-v1-p1-aa2-e7, placement-v4-place-v1-p1-aa3-e7.
joint-search-v2: joint-search-v2-place-v1-p1-e7 and joint-search-v2-place-v1-p1-rr-e7 (the second holds only the 8
boards run again).

ITEMS.
1. The path. Does the released comparison (eval.compare.decide, or whatever section 11 names for place-v1) read
   place-v1 rows as they are stored, and which suite role does place-v1 have for it (may it promote)? If it cannot read
   them without an eval/ edit: do NOT edit eval/. Evaluate the five conditions of section 6 with a script under
   scoreboard/ or runs/referee/ that imports the released functions it can use, mark the result "by the conditions,
   not by decide()", and write what a release would have to add. That outcome is the word NO-PATH plus the table.
2. Before reading any decision, fix in a note on this bead which runs stand for each side (the candidate: its first
   run, or all; the champion: its 3 runs as seeds, or the bar), by the protocol's text.
3. Per candidate against grid packing: conditions 1 to 5 with their numbers, the boards named for condition 4, and
   the word PROMOTE, REJECT or INCONCLUSIVE.
4. Write the result where a promote decision of a placement version belongs by your protocol (a section of each
   version's e7 report through its generator, with a test if the generator changes; or one new report).
   scoreboard/champions.json stays as it is: a promotion also needs the hidden test's not-worse, and the PLAN orders it.

THE LEAD'S OWN READ (runs/lead/plan-185357/look.py over clean_pass and P0_ok of the rows above; a prediction, not a
result; say where yours differs). The grid has 8 boards clean in all 3 runs. placement-v4 has one of them,
kitspace_aquarius, not clean in any of its 3 runs (copper_edge_clearance 1, on the placed board), so condition 4 would
fail. joint-search-v2 has all 8 clean in both runs, 22 of 34 clean, no P0 failure; it is clean in both runs on 3 boards
where placement-v4 is clean in none (a123-battery-integration_BCM, kitspace_aquarius, rgb-led_rgb-led-v2) and unclean
on none that placement-v4 has clean in all 3 runs.

DONE WHEN. Closed with the two words and the condition-4 boards, or with NO-PATH, the table and what is missing.
BUDGET. One step, about 25 calls. If you are at call 25 or earlier when it closes, go on with pcb-g10x in the same step
(its note of PLAN c20261011-185357 says in which mode).
