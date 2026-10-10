# e5 error row "legal-completion pruning did not converge": what it is (pcb-bmg)

NOT A RESULT. No release scores with the tool used here; every number below is a replay of stored routed boards
(KiCad DRC only, no routing, no suite run, no change in eval/). Cycle 20261010-015057-c1.
Data: scoreboard/reports/2026-10-10-e5-prune-error.json. Per-round files: runs/referee/prune-cap/<case>/<mode>.jsonl.
Tool: scoreboard/tools/prune_replay.py (tests: scoreboard/tests/test_prune_replay.py, 7 pass).

## Answer
All three error rows are an evaluator limit, not a property of the board. With the cap lifted, the evaluator's own
loop ends on each of them and gives a T2:

| case | run | board | rounds needed (cap 30) | T2 at the end | T1 | T3 |
|---|---|---|---|---|---|---|
| E1 | freerouting-2.4.1-e5-aa1 | Horticulture_Light_EQ | 32 | 0.9281 (24 of 334 unconnected) | 0 | 145 |
| E2 | fr-keepout@v20-e5 | NRC2016_usb_sio | 69 | 0.8554 (12 of 83) | 0 | 15 |
| E3 | fr-keepout@v20-e5-rr | 4_digit_hex_display | 46 | 0.9630 (4 of 108) | 0 | 7 |

Under e5 each of these rows counts as a T0 failure with T2 = 0. The stored rows themselves say status ok,
T0_integrity_ok true, 0 integrity diffs, flags [error].

The loop cannot run forever: a round happens only when an error names a track, a via or a filled zone, and the round
deletes every one it names and adds nothing. So the number of rounds is at most the number of copper items plus
filled zones (E2: 952). "Did not converge" means "needed more than 30 rounds".

## Checks before any number was used
- The 10 routed boards exist.
- The replay is the evaluator (item 2 of the task): mode item reproduces the stored row on 7 of 7 scored rows: prune
  rounds, deleted copper, T1, T2 and T3 are all equal (T2 compared as stored, not rounded). The task asked for two
  (4_digit in the first run, wavegen in the re-run, both at cap 30); the other five were replayed at cap 200 and are
  equal too.
- Error rows in the published e5 rows (all results.jsonl under runs/eval/, both suites): the bar's three A/A runs 0,
  plain 2.4.1 1, plain 2.5.0 0 in both runs, v20 first run 1, v20 re-run 1. As expected (0, 1, 0, 1, 1).
- eval/ is unchanged (git status clean there); eval/metrics.py, drc.py, geom.py, sexpr.py, integrity.py and
  compare.py in this tree are identical to release 55827e7, so the import is the released code.

## Table: one row per board and run
Seconds are the loop only (write the board, DRC, own checks, per round), measured with 18 replay processes at once
on pinned cores: mode item on 4 cores (E1 to E3, S1, S7) or 2 (S2 to S6), mode chain on 1 core. Compare seconds per
round, not totals, across the two modes. "Deleted" is copper items (tracks and vias).

| case | run | board | stored rounds | stored T2 | item rounds | item s | item deleted | item T2 | chain rounds | chain s | chain deleted | chain T2 | same final board |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1 | 2.4.1 aa1 | Horticulture | error | none | 32 | 24.6 | 160 of 1041 | 0.9281 | 13 | 7.3 | 160 | 0.9281 | yes |
| E2 | v20 run 1 | NRC2016_usb_sio | error | none | 69 | 45.0 | 259 of 952 | 0.8554 | 46 | 19.6 | 260 | 0.8554 | no: chain deleted 1 more |
| E3 | v20 re-run | 4_digit_hex_display | error | none | 46 | 31.2 | 105 of 1049 | 0.9630 | 6 | 3.3 | 106 | 0.9630 | no: 1 more |
| S1 | v20 run 1 | 4_digit_hex_display | 25 | 0.9630 | 25 | 16.5 | 50 of 1109 | 0.9630 | 6 | 3.2 | 50 | 0.9630 | yes |
| S2 | v20 run 1 | P8000_WDC_Emulator | 30 | 0.9391 | 30 | 35.1 | 153 of 1563 | 0.9391 | 5 | 5.3 | 154 | 0.9391 | no: 1 more |
| S3 | v20 run 1 | kitspace_120-channel | 21 | 0.5181 | 21 | 15.3 | 218 of 719 | 0.5181 | 7 | 3.5 | 220 | 0.5181 | no: 2 more |
| S4 | v20 run 1 | mearm-base-pcb | 29 | 0.6429 | 29 | 13.6 | 105 of 162 | 0.6429 | 24 | 7.0 | 105 | 0.6429 | yes |
| S5 | v20 re-run | NRC2016_usb_sio | 29 | 0.8795 | 29 | 19.4 | 111 of 844 | 0.8795 | 14 | 7.9 | 127 | 0.8795 | no: 16 more |
| S6 | v20 re-run | mearm-base-pcb | 29 | 0.6429 | 29 | 14.4 | 107 of 164 | 0.6429 | 24 | 7.2 | 107 | 0.6429 | yes |
| S7 | v20 re-run | wavegen | 26 | 0.8699 | 26 | 15.4 | 60 of 530 | 0.8699 | 20 | 8.4 | 60 | 0.8699 | yes |

Mode item costs 0.47 to 1.17 s per round on these boards (median DRC 0.50 to 0.68 s per round).

## The three error rows
E1, plain Freerouting 2.4.1 on Horticulture_Light_EQ. Evaluator limit. The loop ends after 32 rounds (2 past the
cap) in 24.6 s, 160 of 1041 copper items deleted: median 1 per round, largest 56, 19 of 32 rounds delete exactly one
item. What keeps it going is track_dangling: it names copper in 30 of the 31 rounds after the first (via_dangling in
3, solder_mask_bridge in 1), and 28 rounds name nothing else. After round 30 the board has 31 DRC errors, 1 of them a
track_dangling; the other 30 (24 solder_mask_bridge, 3 drill_out_of_range, 3 malformed_courtyard) are still there at
the end and name no track or via. The unconnected count stops moving after round 2 (24 of 334): T2 = 0.9281.

E2, fr-keepout v20 first run on NRC2016_usb_sio. Evaluator limit. The loop ends after 69 rounds in 45.0 s, 259 of
952 copper items deleted. This confirms the builder's 69 rounds and 259 of 952 (registry/runs/
2026-10-10-builder-pcb-3yu-01.json). It does not confirm "one dangling segment per round": the median is 3 items per
round, the largest 11 (the first rounds delete 7, 11, 11, 10, 9, 9), and 17 of 69 rounds delete exactly one. What
keeps it going is track_dangling: in all 68 rounds after the first, alone in 66 (via_dangling in 2). After round 30
the board has 10 DRC errors: 2 track_dangling and 1 via_dangling that name copper, and 7 courtyards_overlap that stay
to the end. The unconnected count stops moving after round 1 (12 of 83): T2 = 0.8554. The same board in the re-run
(S5) scored 0.8795 after 29 rounds.

E3, fr-keepout v20 re-run on 4_digit_hex_display. Evaluator limit. The loop ends after 46 rounds in 31.2 s, 105 of
1049 copper items deleted: median 1 per round, largest 8, 26 of 46 rounds delete exactly one. track_dangling names
copper in all 45 rounds after the first, alone in 42 (via_dangling in 3). After round 30 the board has 1 DRC error, a
track_dangling; at the end it has 0. The unconnected count stops moving after round 1 (4 of 108): T2 = 0.9630, the
same T2 as this board's first run (S1, 25 rounds).

In all 10 replays the unconnected count stops moving by round 4 at the latest (E1 2, E2 1, E3 1, S1 1, S2 1, S3 4,
S4 4, S5 4, S6 4, S7 1). The later rounds peel dangling copper that connects nothing, a few items per round, so the
number of rounds follows the longest dangling run and not the size of the board. That is why the error row moves
between two runs of one version (4_digit: 25 rounds, then 46; NRC2016: 69, then 29).

## Rules a human could choose, with the measured cost
None of these is chosen here for what it does to a candidate.

(a) As e5: the row is a T0 failure with T2 = 0. Cost: 3 published e5 rows on dev-v2 (plain 2.4.1: 1 of 56; v20: 2 of
its 68 rows) score 0 where the evaluator's own loop, left to finish, gives 0.9281, 0.8554 and 0.9630; and each is
reported as an integrity failure although its integrity check passed with 0 diffs. Seven more v20 rows end between
21 and 30 rounds, so which board gets the error row changes from run to run.

(b) A higher cap N. The smallest N that covers E1 to E3 is 69. At that N the loop took 45.0 s on E2 (0.65 s per
round); a board pays only for the rounds it needs, so only boards past 30 rounds cost more than today. Worst case for
a board that still hits the cap: N times 0.5 to 1.2 s (N = 200: about 1.6 to 4 minutes). Can a higher cap change a
row that converged within 30 rounds? No, from the code: MAX_PRUNE_ROUNDS is read in one place (eval/metrics.py:373,
after the round counter is raised), a loop that leaves at lines 370-371 never gets a different answer there, and
nothing else in eval/ uses the constant (rg over eval/). Measured as well: cap 200 gives the stored row on the 5
scored rows replayed with it.

(c) Chain deletion per round (a dangling track takes its dangling run with it). It ends with the same board on 5 of
10 and the same T2 on 10 of 10. On the other 5 it deletes more copper than the evaluator's rule (1, 1, 1, 2 and 16
items more; never less): copper that KiCad's DRC does not name once its dangling neighbour is gone, for example a
0.5 mm stub on a pad on E2; on S5 the extra deletion runs on through 4 vias. I did not chase every one of these 21
items. Rounds: 5 to 46 (E1 13, E3 6, S2 5); E2 still needs 46, so chain deletion alone does not bring E2 under a cap
of 30. Seconds: 3.2 to 19.6 on one core. Because the final board can differ, no stored row is provably unchanged.

(d) Score what is left after 30 rounds. That board is not legal: it still has copper that a DRC error names (E1 1
track_dangling; E2 2 track_dangling and 1 via_dangling; E3 1 track_dangling). Its T2 equals the final T2 on all
three (0.9281, 0.8554, 0.9630), because the unconnected count had stopped moving; nothing in the code guarantees
that for another board.

## RFC
At least one of E1 to E3 converges under the lifted cap (all three do), so the release request is written:
comms/rfc/2026-10-10-prune-cap.md. v20's e5 verdict (line_gain no, rule A reject) stands under e5 whatever is
decided there.

## Limits of this report
- Three error rows and seven scored rows, all dev-v2, one evaluator machine; rounds past 69 were not seen.
- KiCad's DRC runs several threads; the replay matched the stored rows on 7 of 7, but I did not repeat a replay to
  measure whether the round count can move between two DRC runs of one board.
- Mode chain's geometry is this tool's (track bodies with width, vias, pad boxes, zone fill outlines), not KiCad's
  connectivity; it stops when in doubt. The 5 boards where it differs were inspected only by what touches the ends of
  the extra items (runs/referee/prune-cap/<case>/diff.json).
- Seconds were taken under parallel load on different core counts per mode (see the table note).
