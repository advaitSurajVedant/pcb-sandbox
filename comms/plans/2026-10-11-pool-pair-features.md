GOAL. A lead for the next placement step on the kind of board the second placement set (place-v2, not released yet)
will hold. Task pcb-ypc4 routed the human placement of the 22 pool boards that placement-v4 + the pinned router leave
open: the human placement completes 4 (PLACEMENT-BOUND), 1 is MIXED, 17 stay open (ROUTER-BOUND), and on those 17 the
human placement leaves fewer connections open on 11, as many on 3, more on 3. So the human placement routes better on
16 boards (group H) and not on 6 (group N). Question: which static feature of a placement, compared inside one board
between the two placements, goes with H and not with N? Measurement, no method line, counts on none.

NO ROUTING. No Freerouting, no eval.e2e route, no placer run, nothing in the background: the Referee launches a
hidden-test job in this cycle and the machine must stay quiet. Only file reads and pcbnew reads of stored boards;
every call under 2 minutes, at most 4 processes at once.

INPUTS. runs/builder/pool-ref-route/table.tsv, summary.json and README.md (22 boards: class, open connections per
side, where each side's placed and routed boards are stored); scripts/pool_ref_route.py for the paths. A board whose
placed board is not stored for one side is "not measured": no re-placing.

ITEM 0, before any feature is computed. Write runs/builder/pool-pair-features/groups.tsv: board, class, open_human,
open_v4, group (H when open_human < open_v4, else N; take placement-v4's open count from the same table, and where it
has two routes use their mean). Expected H 16, N 6. If your counts differ, write yours beside these and go on with
yours.

FEATURES, per board for both placements (millimetres, KiCad coordinates; free parts = the parts that the board's
fixed.json does not fix).
f1 total half-perimeter wire length over all nets with 2 or more pads (pad centres).
f2 the same over only the nets that have an open connection in placement-v4's stored route (from the stored routed
   board's unconnected items; say in the README where you read them).
f3 the bounding-box area of all free parts' courtyards divided by the board area.
f4 the median, over free parts, of the distance to the nearest other part's courtyard (0 when they overlap).
f5 the number of free parts on the back side.
f6 the largest number of pads of different nets inside any 5 x 5 mm window on one copper layer (windows on a 2.5 mm
   grid).
Not a feature, one more column: p0_human (does the human placement pass P0, and which check it fails), from the stored
value.

READING, fixed now. For f1 to f4 and f6 the direction "human lower" holds on a board when the human value is at least
10 % below placement-v4's. For f5 the direction "human uses the back more" holds when the human has more free parts on
the back. A feature SEPARATES when its direction holds on 12 or more of the 16 H boards and on 2 or fewer of the 6 N
boards (with other group sizes from item 0: three quarters or more of H, one third or fewer of N). Word:
SEPARATES: <features>, or NO-FEATURE. Also print the direction counts for the 4 PLACEMENT-BOUND + 1 MIXED boards alone;
no word comes from 5 boards.

OUTPUT. scripts/pool_pair_features.py; tests/test_pool_pair_features.py (the feature functions on a made-up board of 3
parts with values checked by hand; it must fail when a feature is computed on the wrong set of parts);
runs/builder/pool-pair-features/groups.tsv, features.tsv, summary.json, README.md (first line = the word). The script
prints at most 20 lines.

WHAT IT IS NOT. Informational, builder's numbers, 22 boards, one route per side on most. pcb-spy found no static number
that separates losers ACROSS boards on place-v1 (AUC .45 to .69); this is the paired form of that question. SEPARATES
names a lead for one trial, not a cause; write that under the word.

DONE WHEN. Closed with the word and, per feature, "H x of 16, N y of 6".
BUDGET. One step, 40 calls. At call 35 write what exists and close with "PARTIAL: <features done>".
