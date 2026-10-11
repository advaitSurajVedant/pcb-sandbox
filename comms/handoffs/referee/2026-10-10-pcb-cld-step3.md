task: pcb-cld (place-v1 noise floor and bar under p1)   status: DONE, step 3 of 3, bead closed after the publish
cycle: 20261010-223413-c1. Nothing under eval/ or router/ changed (git status empty); 6 new files under scoreboard/.
did
- Item 0 at 22:48:06: load .40; `git diff --stat c7abc45 HEAD -- eval/` = RELEASES line only; `git status --short eval/ router/` empty; HEAD 6ccdbfd.
- placement-v4-place-v1-p1-aa2: COMPLETE (waves 8, 9, whole-suite call scored_now 0), 34 rows.
- placement-v4-place-v1-p1-aa3: COMPLETE, 34 rows, 9 foreground calls (minute 5.6 to 27.8), none cut, no re-run, whole-suite call scored_now 0.
- Before every wave: the archive tree's 6 placer files hash to the blobs of c28ee7c; registered command as written.
- The lead's check 3: sha256.placed equals run 1's on 34 of 34 boards in aa2 and in aa3.
- PUBLISHED at 23:19 (minute 31 after item 0), generator scoreboard/tools/noise_place_p1.py (--check first: problems []; a second
  run wrote the same bytes; scoreboard tests 116 passed, 1 skipped; new scoreboard/tests/test_noise_place_p1.py, 9 tests).
results (Referee rows under p1; the report is scoreboard/reports/2026-10-10-place-v1-p1-noise.md and .json)
- FLOOR, champion pipeline (grid packing + the pin): SE of a difference of two mean T2s .001002, floor = max(2.5 x SE, .005) = .005.
  placement-v4 (the line's best, not the champion): SE .000245, floor .005. Ratio 1, so no FOR THE LEAD line on the floors.
- Grid, 3 runs: mean T2 .722338 / .722505 / .722275 (bar mean .722373), P0 fails 8 (the same boards), T2 = 1 on 12, clean 8,
  T1 above 0 on 2; 6 noisy boards, clean flips 0; one-shift-register holds 53 percent of the variance.
- placement-v4, 3 runs: mean T2 .99452 / .99452 / .99482 (3-run mean .99462), P0 fails 0, T2 = 1 on 27 / 27 / 28, clean 19 each.
  ONE board differs: RX5808 .9898 / .9898 / 1 (lost 1 / 1 / 0), in a marked wave. Every other board is equal in P0, T1, T2, T3, clean.
- In the 6 runs: no censored row, no scorer error, longest router time on a board 263.6 s, capped DRC types silk only (7 boards
  per run, none of error severity). No line_gain verdict, no promotion. No reference run under p1 yet.
- T1 table (grid): RX5808, T1 6 in each run: 6 pad to pad short items in routed_drc.json, the same 6 already in p0_drc.json (the
  placed board before routing). Amiga-A1012, T1 1: no short item in either file; the T1 is the scorer's count in the row
  (tiers.detail.shorts.netless_bridges 1).
load
- Before each wave: aa2 .56 2.75; aa3 2.6 1.3 2.69 48.45 23.55 13.63 2.24 2.93 .2.
- A burst not from this run: 1-minute load 55.09 at the end of aa3 wave 3 (23:01; Biscay ended in it, T2 1 as in runs 1 and 2).
  Reading 23:02:03 with no wave of mine running: 16 of 32 cores over half busy, pinned cores 56 percent busy. Reading before wave 5
  (about 23:03): 2 cores busy, so the burst was over and only the average was still high. No new gpu-run job; cause not visible.
- MARKED by the rule (load above 6 before the wave): aa3 waves 4, 5, 6 (12 boards; a reading call before each). No run dropped.
FOR THE LEAD TO OVERRULE
- scoreboard/champions.json is NOT changed and set_champion.py is not touched: the bar is under scoreboard/baselines/ only
  (grid-p1-place-v1.json). Not because the file cannot hold the entry (I did not test that): my brief allows a champions.json
  change only on a promote decision, and the grid is a floor, not a promoted placer. If a place-v1 entry is wanted, order it.
files: scoreboard/noise/p1-place-v1.json; scoreboard/baselines/grid-p1-place-v1.json; scoreboard/reports/2026-10-10-place-v1-p1-noise.{md,json};
  scoreboard/tools/noise_place_p1.py; scoreboard/tests/test_noise_place_p1.py; runs/eval/placement-v4-place-v1-p1-aa{2,3}/;
  runs/referee/place-v1-p1-aa/{step.json,loads.jsonl,readings.jsonl,*.record.json}
next: nothing in this bead. Open for the lead: the reference run under p1; a scoring task for a placer against this bar
  (line_gain needs the champion's floor .005 and P0 first); pcb-npg step 3 (v21's dev-v2 bar) is still due.
