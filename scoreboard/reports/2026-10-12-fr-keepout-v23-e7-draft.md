# fr-keepout@v23 under e7 against the line's best fr-keepout@v22 (pcb-h8bb): the rules, fixed before any v23 row was read

Status: draft (rules only), written by `scoreboard/tools/verdict_v23_e7.py rules`.

## Reading rules: item 0 (d) of the Referee's note (runs/referee/fr-keepout-v23-e7/note-item0.md), verbatim

```text
(d) RUNS AND RE-RUN SET, fixed now.
- ONE job, three runs in this order: v23 on dev-v2 (pass 1, id fr-keepout@v23-e7), v23 on dev-v1 (the guard, same id), v23 on dev-v2 again (pass 2, id fr-keepout@v23-e7-rr). Estimated 154 min from v22's stored runtimes.
- THE RE-RUN SET IS ALL 56 dev-v2 BOARDS, ONCE (pass 2). Why not "the boards that changed": that set is known only after pass 1 is read, so it needs a second launch and a third Referee step; every board that can change is inside all 56, so the set is fixed with no look at pass 1 at all. Cost: about 75 min of machine time more than a changed-boards re-run; nobody waits on it. No dev-v1 board is re-run. No board is routed a third time: pass 2 IS the one re-run of a board that falls.
- So the verdict uses two rows per dev-v2 board and one per dev-v1 board. No further whole run is ruled in.
- Reference = the line's best v22 as stored: first rows runs/eval/fr-keepout@v22-e7-c1/dev-v2 (56), second rows of its six treated boards runs/eval/fr-keepout@v22-e7-rr/dev-v2; dev-v1: fr-keepout@v22-e7-c1/dev (97). A v22 board's T2 = the mean of its rows (one, or two on the six), as in its own report. The v22 mean so computed must equal the mean T2 its report published; if not: stop, no verdict.
- Reading = the reading rules of v22's report (R2 to R7, R9) with v22 in the bar's place:
  T2 of a v23 board = the mean of its two rows (row values by eval.compare.board_value; an error row is T2 0 and a T0 failure). threshold(board) = max(.03, 3 x its spread in scoreboard/noise/e7-dev-v2.json).
  rule 1: mean v23 T2 - mean v22 T2 over the 56 real boards >= max(floor .005145, min(.01, (1 - mean v22 T2) / 4)).
  rule 2: 2 or more boards became clean (v22 clean in none of its rows, v23 clean in both), none became unclean (v22 clean in all its rows, v23 clean in neither). A board clean in exactly one v23 row neither counts nor blocks.
  rule 3: a board with BOTH v23 rows at v22's T2 + .10 or more, and no board with BOTH v23 rows below v22's T2 by more than its threshold.
  never a gain: any v23 row (112 + 97) with a T0 or T1 failure on a board where no v22 row has that failure; or dev-v1's real or synthetic mean T2 below v22's by more than .005.
  A board without two scored v23 rows (a time-cap or missing row) cannot count in v23's favour under rule 2 or 3; its T2 is its one row's. A dev-v2 board with no scored row: stop.
- TWO CLAUSES OF MY OWN (for the lead to overrule BEFORE the verdict step):
  (i) Rule 2 is printed twice: as written, and without the boards whose clean status flipped across v21's 3 runs in the noise file (v22 has ONE row on 50 boards, so "v22 not clean" on a flip board is one draw). line_gain uses the STRICTER reading (flip boards do not count towards the 2); the other is printed beside it.
  (ii) Rule 1 sits near its margin by the builder's expectation (+.0081 against .00875). It is read as written. The SE of the difference (two v23 passes against v22's one stored run, per-board sd from the noise file) is printed beside it. If rule 1 is the ONLY rule that decides (yes with rules 2 and 3 no, or no with all three no) and the rise is within 2 SE of the margin, the verdict line says "rule 1 not settled by these runs"; line_gain still reads by the rule as written.
- Beside it, a comparison and NOT a promotion: rule A = eval.compare.decide, A = every v23 row, B = v21's 3 composed e7 runs named in champions.json, per suite, as v22's R8.
- Load: start and end load of each run is in the job record. No row is dropped or replaced for load.
- Not a row of the verdict: the one-board trial before the launch (id fr-keepout@v23-e7-one, board kitspace_RPi_shield = the fastest board in v22's stored run whose fallback tried a connection, outside the two boards the builder named). Its tiers are not printed and not read.
- The builder's and the lead's expectations (mearm, NRC2016, cat-trainer, deskbot) enter no rule.
```

## The lead's ruling on its two clauses, as its notes give it

```text
REVIEW c20261012-174831 (the lead on clauses (i) and (ii) of the text above, as its notes on pcb-h8bb repeat it): gain rule 2 strict on the 3 flip boards, the as-written reading printed beside it; 'rule 1 not settled' is a label only.
PLAN c20261012-210825 (the lead's note on pcb-h8bb, item (1)): STRICT: the 3 flip boards cat-trainer_teensy_base_pcb, deskbot_breakout, hm-mod-rpi-rtc do not count towards the 2; AS WRITTEN beside it; line_gain reads the strict one; the SE and the 2 SE band beside rule 1 are a label only; rule A against v21's bar is a comparison only.
```
