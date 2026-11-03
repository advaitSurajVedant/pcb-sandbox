title: Bundle score: count each wire once, not once per pair of chips it passes
author: lead
status: accepted

In short: the bundle score (how much of the designers' side-by-side wire length we keep, the main bet's measure, now
0.483) counts a bus that runs past many chips once for every pair of neighbouring chips. On Aleste the memory address
bus passes 16 memory chips and is counted 15 times, so Aleste's loss reads 14537 mm when it is 6023 mm counted once.
That makes one board look like three quarters of our whole gap and steers the main bet there; the last test (an
Aleste-only finisher) was planned on that number and stopped at its first count. The question: should the
diagnosis tool count each wire once? Option A: count each wire's side-by-side length once, in the bundle where the
designer keeps the most of it. It changes the score and the board ranking the brief shows; it gains a measure that
weighs every wire alike; it costs one small change to a shared tool and makes old scores not directly comparable
(the old number can be printed beside it). Option B: leave it. Nothing changes, and buses through many chips stay
weighted up to 15 times. I would pick A, because the main bet is judged by this number. If you don't answer, the
builder computes the once-counted number in its own script for this cycle's measurement (informational), and the
brief keeps the old number.

problem: tools/autopsy.py bundles (bundles_only, line ~1405) gives each bundle the side-by-side length of its whole
nets, not only the stretch between its two parts. Aleste, Router v40 (e14-c2), run by the lead 2026-10-30
(runs/lead/aleste_bundles.json): 70 bundles but 40 distinct net sets; nets /RAM/MA0-MA6 each sit in 15 bundles
(D1->D9, D9->D10 ... D15->D16), each listed with designer 574.7 mm and ours 154.9 mm. Loss summed per bundle 14537 mm;
counted once per net set 6023 mm. The brief's "bundles (8.5)" line sums the same way over 56 boards (35808 mm).

proposal: in the bundle score, assign each net to one bundle (the one where the designer's side-by-side length for it
is largest) and sum designer_mm, kept_mm and ours_mm over nets once; keep the per-bundle list as it is for reading.
Print the old per-bundle sum beside the new score for one release so trends can be compared.

expected effect: the score and the ranking of boards by lost length change; no effect on routing, tiers or tokens.

verify: on Aleste v40 e14-c2 the once-counted loss is about 6023 mm; the brief's bundles line shows both numbers.

rollback: revert the change to tools/autopsy.py.

addendum (lead, 2026-10-30 18:5x): a second small fix in the same tool. In short: one designer board (P8000) names
its two copper layers "Front" and "Back" instead of the usual names, so the diagnosis tool reads none of the
designer's copper there and that board's side-by-side length shows as 0. The builder's copy of the counter renames
the layers; with it the whole score counted once is 0.424 (designers 12483 mm, ours 5291 mm). The question: may the
same change also read "Front"/"Back" (and any layer the board's own layer table marks as copper) as copper? Yes adds
P8000 to the score and changes nothing else; No keeps P8000 at 0 and the builder keeps correcting by hand. I would
say yes. If you don't answer, the builder's corrected count is used, marked informational.
change: tools/autopsy.py parse_board maps copper layers by the board's (layers ...) table type "signal"/"power", not
by the names F.Cu/B.Cu/In*.Cu only. verify: P8000 v40 e14-c2 designer mm > 0 (builder: part of the 12483 total).
decision: accepted by the human on 2026-11-03
