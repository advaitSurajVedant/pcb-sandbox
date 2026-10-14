# Track-width release: the patched scorer on fr-keepout-v25's 9 stored trial boards (pcb-n0h7 step 5)

INFORMATIONAL (Referee, 2026-10-13). No row is scored or published, no verdict, no floor; nothing was routed, nothing
was applied, the hidden-test tool was not called; eval/VERSION reads e7 and nothing under eval/ or tools/ changed.

**In plain words.** fr-keepout-v25 is the router version that widens the wires Freerouting drew a little too thin
up to the width of their net's class. The lead asked two things about its 9 trial boards (the builder's folder
runs/builder/v25-trial, side on2, one route a board): does the release's scorer count what the builder counted, and
does the widening cost anything in other errors (a wider wire can come too close to its neighbour). The answer to
both is the good one: the scorer agrees with the builder on all 9 boards, and the widening shows no cost. No board
has more copper spacing or contact errors on the widened side than on the side before the fix, and none of the
errors that are there names a routed wire.

**Word 1 = AGREE** (the builder's v25 table against the scorer; form i = the release's generated files, letter 1B).
On all 9 boards the scorer refuses 0 pieces for width and closes exactly the builder's C_1B: 965 of 1063 in sum
(the builder: 0 thin pieces, 965). No SCORER row: 0 pieces refused at or above their limit, 0 kept below it and 0
thin-then-wide refusals on an exempt net in 36 calls. The thin-then-wide check refuses 0 pieces under 1B. The
cause-control forms read the same (generator's file without necks file: 0 refused, 965 closed; the trial's own
file: 0 refused, 965 closed). The trial's rule file equals the generator's in every net's width and in the minimum
on 9 of 9 boards.

**Word 2 = NO-COST** (what the widening costs; form i, letter 1B; T0 read in form t, see the limits).
Widened boards = the 4 whose router log reads ses_widened above 0 (wavegen 23, NavigationThing 6, WeatherSpot 3,
iCE40-IO 2: the order's list, read again from the logs); control boards = the 5 that read 0. Copper errors = the
errors of the first rule check of the types clearance, shorting_items, tracks_crossing, hole_clearance and
copper_edge_clearance. d = copper errors(on2) - copper errors(on).
- d = 0 on all 9 boards; the largest d among the 5 control boards is 0, so no widened board is above it.
- No new T0 failure: T0 is true on 9 of 9 boards on both sides (form t). No new T1 failure: T1 is 1 on
  NavigationThing on both sides and 0 on the other 8 boards on both sides.
- The copper errors are 15 on each side, equal per board and per type: NavigationThing clearance 3, WeatherSpot
  copper_edge_clearance 3, clock_cb2 hole_clearance 4 and shorting_items 5. From the kept first reports of on2:
  none of the 15 names a routed track or via (30 items, all of them items of the placed board, which the two sides
  share byte for byte). So on these boards the widening added no copper error at all, also at item level.
- No type outside the five rises on any board. The only type whose count changes between the sides is the
  scorer's own width check: 58 on side on, 0 on on2. T3 in sum: 82 on side on, 24 on on2.

What was done: step 4's tool, with the trial folder made an argument (step5/stored5.py + cfg.json; it imports
step4/stored.py), in the kept side copy runs/referee/pcb-n0h7/s4-dryrun/wt (checked first: patch 4a4aa07a
reverse-applies clean, 8 paths under eval/). Side on (fr-keepout-v24) was not scored again: its values are step 4's
stored records.

Table 1: side on2 (fr-keepout-v25) in form i against the builder's table; side on (fr-keepout-v24) from step 4's stored records. W = pieces refused for width, N = thin-then-wide refusals.

| board | ses_widened | required | on2 W 1B | on2 N 1B | on2 closed 1B | builder thin 1B (on2) | builder C 1B (on2) | on W 1B | on closed 1B | on2 W 1A | on2 N 1A | on2 closed 1A | builder C 1A (on2) | on W / N / closed 1A | W in / t (1B) | closed in / t (1B) | row |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FlashProgrammer_flash_programmer | 0 | 141 | 0 | 0 | 128 | 0 | 128 | 0 | 124 | 0 | 0 | 128 | 128 | 0 / 0 / 124 | 0 / 0 | 128 / 128 | AGREE |
| NavigationThing_NavigationThing | 6 | 90 | 0 | 0 | 84 | 0 | 84 | 12 | 83 | 0 | 0 | 84 | 84 | 0 / 8 / 84 | 0 / 0 | 84 / 84 | AGREE |
| TMC261-stepstick_TMC261-stepstick-v1.1 | 0 | 242 | 0 | 0 | 178 | 0 | 178 | 0 | 179 | 0 | 0 | 178 | 178 | 0 / 0 / 179 | 0 / 0 | 178 / 178 | AGREE |
| WeatherSpot_Weather_station_unit | 3 | 94 | 0 | 0 | 90 | 0 | 90 | 7 | 89 | 0 | 0 | 90 | 90 | 0 / 2 / 90 | 0 / 0 | 90 / 90 | AGREE |
| avr_frs_shield_avr_frs | 0 | 62 | 0 | 0 | 56 | 0 | 56 | 0 | 56 | 0 | 0 | 56 | 56 | 0 / 0 / 56 | 0 / 0 | 56 / 56 | AGREE |
| clock_cb2 | 0 | 113 | 0 | 0 | 112 | 0 | 112 | 0 | 112 | 0 | 0 | 112 | 112 | 0 / 0 / 112 | 0 / 0 | 112 / 112 | AGREE |
| iCE40-IO_ICE40-IO_Rev_A | 2 | 108 | 0 | 0 | 105 | 0 | 105 | 3 | 103 | 0 | 0 | 105 | 105 | 0 / 0 / 105 | 0 / 0 | 105 / 105 | AGREE |
| phone_rtty_interface_phone_rtty_rev_b | 0 | 67 | 0 | 0 | 67 | 0 | 67 | 0 | 67 | 0 | 0 | 67 | 67 | 0 / 0 / 67 | 0 / 0 | 67 / 67 | AGREE |
| wavegen_wavegen-alt | 23 | 146 | 0 | 0 | 145 | 0 | 145 | 36 | 134 | 0 | 0 | 145 | 145 | 0 / 16 / 139 | 0 / 0 | 145 / 145 | AGREE |

Table 2: what the widening costs (form i, letter 1B; T0 also in form t). Copper errors = clearance + shorting_items + tracks_crossing + hole_clearance + copper_edge_clearance of the first rule check.

| board | group | T0 form t (on, on2) | T0 form i (on, on2) | T1 (on, on2) | T3 (on, on2) | copper errors (on, on2) | d | error types on | error types on2 |
|---|---|---|---|---|---|---|---|---|---|
| FlashProgrammer_flash_programmer | control | True, True | False, False | 0, 0 | 0, 0 | 0, 0 | 0 | none | none |
| NavigationThing_NavigationThing | widened | True, True | False, False | 1, 1 | 18, 6 | 3, 3 | 0 | clearance 3, eval_track_width 12, solder_mask_bridge 3 | clearance 3, solder_mask_bridge 3 |
| TMC261-stepstick_TMC261-stepstick-v1.1 | control | True, True | False, False | 0, 0 | 0, 0 | 0, 0 | 0 | none | none |
| WeatherSpot_Weather_station_unit | widened | True, True | False, False | 0, 0 | 10, 3 | 3, 3 | 0 | copper_edge_clearance 3, eval_track_width 7 | copper_edge_clearance 3 |
| avr_frs_shield_avr_frs | control | True, True | False, False | 0, 0 | 0, 0 | 0, 0 | 0 | none | none |
| clock_cb2 | control | True, True | False, False | 0, 0 | 15, 15 | 9, 9 | 0 | hole_clearance 4, shorting_items 5, solder_mask_bridge 5, track_dangling 1 | hole_clearance 4, shorting_items 5, solder_mask_bridge 5, track_dangling 1 |
| iCE40-IO_ICE40-IO_Rev_A | widened | True, True | False, False | 0, 0 | 3, 0 | 0, 0 | 0 | eval_track_width 3 | none |
| phone_rtty_interface_phone_rtty_rev_b | control | True, True | False, False | 0, 0 | 0, 0 | 0, 0 | 0 | none | none |
| wavegen_wavegen-alt | widened | True, True | False, False | 0, 0 | 36, 0 | 0, 0 | 0 | eval_track_width 36 | none |

**Under 1A** (form i): on2 reads 0 pieces refused for width, 0 thin-then-wide refusals and 965 of 1063 closed,
the builder's C_1A (965) exactly. Side on under 1A, from step 4: 26 thin-then-wide refusals, 956 closed.

**For the pin rule's condition 4, the sums (form i, letter 1B; the reading is the lead's):** on2 = 0 pieces refused
for width, 965 closed; the pin's side (off, from step 4) = 419 refused, 928 closed; of 1063; one route a side.

**Closed connections per board under 1B, on -> on2:** FlashProgrammer 124 -> 128, NavigationThing 83 -> 84,
TMC261-stepstick 179 -> 178, WeatherSpot 89 -> 90, avr_frs_shield 56 -> 56, clock_cb2 112 -> 112, iCE40-IO
103 -> 105, phone_rtty_interface 67 -> 67, wavegen 134 -> 145. Copper deleted by the scorer in sum: 132 on side on,
15 on on2 (all 15 on clock_cb2).

**Beyond the order (mine to report, the lead's to strike).** The order named 18 scorer calls; 45 were made.
- 18 more in the first pass (forms in and t under 1B): T0 in form i is false on 9 of 9 boards on BOTH sides for the
  rule file's form alone (step 4's finding), so the word's T0 clause would have been blind there; and a DIFFER row
  of word 1 would have needed the chain for its cause class.
- 9 repeat calls of form i under 1B, ADDED AFTER THE TABLE WAS READ: my wrapper that was to keep the first
  rule-check report took the scorer's first call of the check (the one that counts the input's required
  connections, which carries no report) and kept nothing. The repeat keeps the reports and equals the stored
  record on 9 of 9 boards (T0, T1, T2, T3, error types, closed, deleted). The item-level sentence of word 2 rests
  on these reports; the table and both words were fixed before the repeat and did not change.

**Limits of this reading.**
- One route a side on 9 small boards of place-v2, 34 widened wires in all. It is not a forecast for the dev suites:
  the pin rule's condition 1 is read there, on fresh routes under the release.
- T0 in form i is false on every row (the rule file's form, as in step 4): these stored boards can be read for
  counts and can never stand as rows.
- Item level was read for on2 only; step 4 kept no report for side on, so "the same 15 errors" is said of counts
  and types, not of items.
- The width before and after the widening (0.2498 to 0.254 mm in the order) was not read by me.
- silk_over_copper is at kicad-cli's cap on 3 boards on both sides (avr_frs_shield, clock_cb2,
  phone_rtty_interface); it is outside the five types, as the order said. No copper type is capped on any row.

**Controls (all in summary.json, prepare.json, keep.json).** Generated files byte-equal to step 4's: 18 of 18.
Placed board and its rule file byte-equal between the sides: 18 of 18. Side on's records equal step 4's table on
9 of 9 boards and its sums (58 refused, 947 closed). The builder's rule on the scorer's piece list gives the
builder's thin counts on 9 of 9. Required connections equal the builder's total on 9 of 9. Scorer error rows: 0.
Own-check counts against the row's error types: 0 mismatches. Sentences of this report: step5/verify.py.

**Files.** runs/referee/pcb-n0h7/step5/: stored5.py (rules in its docstring before the first scorer call; the
keep command is marked as added later), cfg.json, table.tsv (9 rows), types.tsv (every error type, both sides,
both groups), items.tsv (the items of on2's copper errors), out/ (36 records + 9 kept reports), summary.json,
keep.json, prepare.json, rulefile.tsv, verify.py.
