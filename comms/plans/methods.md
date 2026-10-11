# Method lines

The lead's ledger of the routing methods being tried. The rules are in program.md ("Method direction",
"Plateau and pivot rules"). The lead reads this at every PLAN and updates it at every REVIEW. The session
briefing, `pcb` and the dashboard show the table, so keep it first in the file, with one row per line.

| line | status | since gain | builder steps | best (release, suite) | next |
|---|---|---|---|---|---|
| fr-keepout | parked 2026-10-10 as the frozen inner router at v21 (f5d8428); a freeze, not a plateau | frozen at 0 of 12 steps (gain 2026-10-10: v21; pcb-3yu steps 1, 1b and 2 counted at its Referee result; W 12 from 1 gain in 5 counted steps) | 5 | v21 (f5d8428), Referee, e5, dev-v2 real (56): mean T2 .9515 against the v16 bar's .9302 (+.0212, +.01 needed; line_gain yes by rules 1, 2 and 3; rule A promote; hidden test "not worse" against v16: YES 2026-10-10, 209 boards, an e5 run, pcb-t4e); clean in every run 16 against 12; no T0 or T1 failure, no evaluator error row; dev-v1 real .9829, synth 1.0000. On file the champion and bar are still v16 (20c48ec) until pcb-npg step 3 (the report's hidden_test says yes since 50c49dc; champions.json names v16): its e5 bar (Referee, per board the mean of its 3 A/A runs; rows published 2026-10-10): dev-v2 real .9302 (56; clean in all 3 runs 12), dev-v1 real .9233 (7), synth .9995 (90); plain FR 2.4.1 on e5 (1 run): .8726, .8995, .9898; plain FR 2.5.0 on e5, dev-v2 only (mean of 2 runs): .8459, not better; v20 (f1ef758) on e5: no gain, rule A reject (dev-v2 real .9369, +.0066 where +.01 is needed; 2 evaluator error rows count as T0 failures) | REVIEW c20261010-160200: no version scored, counts unchanged (frozen at 0 of 12; 5 builder steps), no History line. E6 NOISE FLOORS PUBLISHED (pcb-npg step 2, Referee, c865ac0; recomputed by me from the 6 results.jsonl): dev-v2 real .005145 (SE .002058), dev-v1 real .005, synthetic .005; gain rule 1 on dev-v2 stays +.01. Not in the report: a load window inside aa2, about 11:45 to 12:05, 1-minute load up to 62 (Notes); the Referee's reading of it comes before pcb-npg step 3 builds the bar and champions.json. REVIEW c20261010-153610: no version scored, counts unchanged (frozen at 0 of 12; 5 builder steps), no History line; no step touched router/. REVIEW c20261010-150312: no version scored, counts unchanged (frozen at 0 of 12; 5 builder steps), no History line. No step touched router/ (my git diff --stat of the cycle over router, data, eval/jobs and scoreboard: empty). v21 (f5d8428) with eval cce1b7c is now the end-to-end scorer's pinned inner router (eval/e2e.py INNER_ROUTER, pcb-6wn step 2; it was v19 6263c98 with eval 55827e7). The e6 bar and noise floors still wait for pcb-npg steps 2 and 3 (open, not ordered this cycle). REVIEW c20261010-144258: no version scored, counts unchanged (frozen at 0 of 12; 5 builder steps), no History line. A/A job e6-aa-j1-20261010-094152 ENDED exit 0 (the PLAN's status call 14:43); 6 runs rc 0 by runs/referee/e6-aa/job1-record.json (my jq: times and load only, no row read): aa1 dev-v2 09:41:52 to 11:05:08 (4996 s), dev to 11:21:57; aa2 dev-v2 to 12:45:43 (5026 s), dev to 13:02:21; aa3 dev-v2 to 14:26:15 (5034 s), dev to 14:43:00. Beside aa3 no cycle step ran (the driver waited on the job); runs/state/load.tsv starts at 13:06:53 (per-CPU values from 13:17:53; so it covers aa3 and nothing of aa2): CPUs 8-15,24-31 at 1 to 3% busy, but for one line, 13:50:53, with CPU 11 at 8% and CPU 27 at 22% over its 11 minutes (the kit update of 13:47 falls there; cause not checked). The e6 bar and noise floors wait for pcb-npg steps 2 and 3 (open, not ordered yet). REVIEW c20261010-122653: no version scored, counts unchanged (frozen at 0 of 12; 5 builder steps), no History line. A/A job e6-aa-j1-20261010-094152 running (heartbeat 9 s old at about 12:51; no row read). By folder times: aa1 has both suites (dev-v2's last board folder 11:05, dev's 11:21:57), aa2's dev-v2 ended about 12:45:43 and aa2 is in dev's synthetic boards at 12:52 (run 4 of 6). About 100 min per pair of runs, so the end is about 14:45 (my estimate). Beside it on CPUs 8-15,24-31, nothing routed (0 .ses, .dsn or candidate.log under both roles' new folders): builder about 12:35 to 12:38 (scripts over stored files, 5 s), Referee about 12:38 to 12:49:25 (grid packer on the 35 place-v1 boards twice, files written 12:40 and 12:46, the second with KiCad DRC on 27 boards; then pytest eval 12:46:35 to 12:49:25): that is beside aa2's srambo, tiny-8088 and wavegen (folders 12:36:47, 12:41:19, 12:42:31) and its first synthetic boards. Load at 12:52:09: 1.23, 1.44, 2.19. eval/ at HEAD differs from cce1b7c by RELEASES, grid_pack.py and tests/test_grid_pack.py; eval/jobs is unchanged; the job scores from its worktree. REVIEW c20261010-100243: no version scored, counts unchanged (frozen at 0 of 12; 5 builder steps), no History line. A/A job e6-aa-j1-20261010-094152 running (heartbeat 16 s old at about 10:47; 49 of 56 board folders in aa1's dev-v2 run at 10:49; no row read). Routing beside it on the other CPU group, both inside aa1's dev-v2 run: builder about 10:08 to 10:28:20 (9 boards one at a time; mtimes of the moves logs plus the table's wall seconds), Referee 10:30:54 to 10:41:41 (36 board runs, jobs 4, 1-minute load up to 6.4 by its reading). v21 on the place-v1 references under e6 (pcb-6wn step 1, informational): 34 of 35 at T2 1.0; anima_MotorDrive 126 of 127 in 2 of 2 runs, returned with 214 s left after its fallback's one path was deleted by its own cleanup (Notes, placement). v21's two stored e5 runs differ on deskbot_breakout (T2 1.0 and .9706, my jq). REVIEW c20261010-092044: no version scored, counts unchanged (frozen at 0 of 12; 5 builder steps), no History line. THE ANSWER IS ON FILE (pcb-t4e closed, Referee, 50c49dc): the v21 e5 report's hidden_test = decision promote-fr-keepout-v21, need not-worse, answer yes (my jq; the .md line 7 says yes, 209 boards); scoreboard tests exit 0 (the Referee's run). champions.json still names v16 on smoke-v1, dev-v2 and dev-v1 (my jq): v21 goes in with its e6 bar at pcb-npg step 3. THE A/A JOB RUNS (pcb-npg step 1; bead deferred until 14:42): e6-aa-j1-20261010-094152, launched 09:41:52, 6 runs (aa1, aa2, aa3, each dev-v2 then dev-v1), router f5d8428, CPUs 0-7,16-23, eval from the worktree runs/wt/e6-aa-job1 at cce1b7c (my git rev-parse there). At 09:54:59 the heartbeat is fresh and the first run has 3 rows of 56 (boards go one at a time, load 1.16; rows stay in the worktree until a run ends, then they are copied to runs/eval/<id>/<suite>/, aa_runs.py:161; no row value read by me). End about 14:40 by the Referee's estimate. PLAN c20261010-092044: PARKED as the frozen inner router at v21 (f5d8428); record under History. It gets only fixes the Referee or another line needs; no other edit under router/fr_keepout/ (router/ at HEAD equals f5d8428 there, my git log). Score when parked: e5 dev-v2 real .9515 (one run plus a re-run of 15 boards) until pcb-npg's 3 A/A runs under e6 give its bar and floor; that mean is then the reopen reference. Ordered: the Referee records the answer (pcb-t4e, steps 0 and a to e) and launches the A/A runs (pcb-npg step 1); champions.json gets v21 with its e6 bar in pcb-npg step 3, so on file the champion is v16 until then. The promotion rests on my default 1A of RFC pcb-hxv (no letter from the human). Older notes of this row, from REVIEW c20261010-085522 back: under Notes per line, fr-keepout (moved at REVIEW c20261010-092044). |
| placement | active (since 2026-10-10, PLAN c20261010-092044); GATE 2 PASSED 2026-10-10 | gate 1 passed at 3 of 3 steps (2026-10-09, placement-v2); gate 2 passed at 9 of 9 steps (REVIEW c20261010-182136: placement-v4, P0 on 34 of 34 place-v1 boards under p1; pcb-byh steps 1-2 and pcb-ho3 count now; pcb-x07 steps 1, 1c and 2 counted before); gate 3 at 27 steps: 9 of 27 spent (9 counted). No W before gate 3; the early stop needs 3 scored versions (1 so far) | 9 | placement-v4 (c28ee7c), Referee, p1 beside e6, place-v1 (34 real boards, routed by the pin v21 f5d8428, 300 s, seed 0): P0 34 of 34, T0 fails 0, T1 0, mean T2 .99452, T2 = 1 on 27, clean 19 (ceiling 23), one run, no error row. The line's first best on a release; no bar and no noise file exist for place-v1, so no gain can be read yet | REVIEW c20261010-182136: GATE 2 PASSED (pcb-k9f, Referee, closed, d53254f; my recount of rows.jsonl agrees: 34 rows = the suite's 34 ids, scorer p1 on 34, P0 on 34, placer ok on 34; the p1 record was written at 18:48:38, before any routing, and is complete). Method steps are open again. Where v4 stands (the Referee's report; open and deleted counts are my jq too): 7 boards below T2 = 1 (1-Wire-Wing 1 of 48 open, 74Logic_SA_ADC 1 of 448, RX5808 1 of 98, a123-battery 1 of 162, cat-trainer 4 of 67, motor-3xdrv8833 14 of 195, rgb-led 1 of 65); every lost connection was returned open by the router, none is lost to copper the scorer deleted (rgb-led has 1 deleted item beside its open one); 5 of the 7 end at 19 to 92 s of 300, motor and 74Logic at 258 and 214 s. Of the 23 boards that can be clean 4 are not: a123 (copper_edge_clearance 2, and incomplete), kitspace_aquarius (copper_edge_clearance 1), rgb-led (solder_mask_bridge 1, track_dangling 1, and incomplete), cat-trainer (incomplete). Gate 3 needs what does not exist yet: a bar on place-v1 (the grid floor's 3 A/A runs and the p1 reference run: a Referee launch bead), the suite's noise file, and a hidden-test path for p1 (the [human] line). Not known: run-to-run spread on place-v1 (one run; see joint-search's row for one board where the pin's routing of one placement did not repeat). Before: REVIEW c20261010-160200: no placement step, no Referee number on a release; counts unchanged (9 of 9 spent: 6 counted, 3 pending), gate 2 due and not decided; the release request is open, no human commit since the PLAN. REVIEW c20261010-153610: no placement method step, no Referee number on a release; counts unchanged (9 of 9 spent: 6 counted, 3 pending), gate 2 still due and not decided, no History line. The place-v1 RELEASE REQUEST IS FILED (pcb-6wn closed, c1c8d37; comms/rfc/2026-10-10-place-v1-release.md, six options, the sixth is the Referee's: the release's name): gate 2's number now waits for the human's letters, then the release commit, the suite's 3 A/A runs, pcb-n03 2c-2b and pcb-k9f. Detail: Notes, placement. REVIEW c20261010-150312: no placement method step, no Referee number on a release; counts unchanged (9 of 9 spent: 6 counted, 3 pending), gate 2 still due and not decided, no History line. Two steps, nothing routed. pcb-6wn STEP 2 DONE (Referee, d647f8a; bead in progress; place-v1 is NOT released): the release material is in eval/ (suite file with 34 kept and 1 dropped, the frozen copy of make_input.py, the pin at v21 f5d8428 with eval cce1b7c; eval tests 359 -> 372 items with no failure in its two logs). Its count: the 234 T3 items in the inputs of 11 kept boards are 217 inside one footprint and 17 between fixed parts, 0 with a free part, so the clean ceiling 23 of 34 holds for every placement. pcb-9cz (builder, a9bff6e, closed; [measure], no line, counts on none; informational): the scorer's P0 check fails all 21 of the candidates that failed the screen by overlap with no KiCad free-part courtyard overlap, every one on pad-box pairs (ADR-0007). Next on the path: pcb-6wn step 3 (the request). Detail: Notes, placement. REVIEW c20261010-144258: no placement step (the builder had no task; pcb-6wn and pcb-n03 deferred), no Referee number on a release; counts unchanged (9 of 9 spent: 6 counted, 3 pending), gate 2 still due and not decided, no History line. REVIEW c20261010-122653: no placement step, no Referee number on a release; counts unchanged (9 of 9 spent: 6 counted, 3 pending), gate 2 still due and not decided, no History line. Two measurements, informational, nothing routed. pcb-n03 step 2c-2a (Referee, ae6d3ee; bead in progress): first fit is in eval/grid_pack.py; the grid floor fits 27 of 35 (strict 25) and 26 of the 34 kept, so 8 boards still get no placement. pcb-9d1 (builder, 49962dc, closed; no line, counts on none): 11 of the 34 kept boards carry their T3 items before routing, so the clean ceiling on the suite is 23 of 34 (human placement: 22). Detail: Notes, placement. REVIEW c20261010-100243: no placement step, no Referee number on a release; counts unchanged (9 of 9 spent: 6 counted, 3 pending), gate 2 still due and not decided, no History line. pcb-6wn step 1 done (Referee, informational, 5dbada1): the 35 place-v1 references routed by v21 under e6: kept 34, dropped anima_MotorDrive (126 of 127 connections in 2 of 2 runs), clean 22 of 35 (the human baseline for pcb-n03 2c-2). Detail: Notes, placement. REVIEW c20261010-092044: no placement step, no Referee number; counts unchanged (9 of 9 spent: 6 counted, 3 pending), gate 2 still due and not decided, no History line. PLAN c20261010-092044: ACTIVE (fr-keepout is parked). Still no method step: gate 2 is due and its number needs the released place-v1. Path, all Referee: pcb-6wn (to be rewritten at the next PLAN: its reference run with v21 at f5d8428 is also pcb-n03 2c-2's human baseline; eval/place_suite.py takes --router-commit and --eval-commit, the defaults in eval/e2e.py INNER_ROUTER still name v19), pcb-n03 (grid floor B, first fit, answered by the human at 09:19, a044bb2; note on the bead), the release request, the human's yes; then placement-v4 on the released suite (pcb-k9f, rewritten then: it counts the 3 pending steps and decides gate 2). Until then the builder's steps go to joint-search's block (Shares). Older notes of this row, from REVIEW c20261010-085522 back: under Notes per line, placement (moved at REVIEW c20261010-092044). |
| joint-search | exploring (opened 2026-10-10, PLAN c20261010-092044); gate 1 PASSED 2026-10-10 | gate 1 passed at 2 of 3 steps (PLAN c20261010-172652; pcb-aji steps 1 and 2 counted: joint-search-v1's e6 rows count since the letter 6A, f2afd0b); gate 2 (the milestone in this row) at 9 steps: 4 of 9 spent (2 counted, 2 pending: pcb-bq5 steps 1 and 1b, 0e491d7 and 34b1489, toward joint-search-v2). No W before gate 3; the early stop needs 3 versions | 2 counted, 2 pending | joint-search-v1 (82570db), Referee, e6, dev-v2 real (56): mean T2 .951597, T2 = 1 on 36, clean 18, one run, no T0 or T1 failure, no error row; dev-v1 (97 rows) mean T2 .998764. The line's first best; no verdict against a bar (v21's three e6 runs: .950961, so +.0006, inside the floor .005145: no gain shown) | REVIEW c20261010-182136: pcb-bq5 STEP 1b DONE (builder, 34b1489, bead in progress; informational: no version, no number that counts). The placer's kill limit is min(300, time left) (10 tests pass, my run); the 9-board table has 9 rows (3 search calls of 3 boards, 3 scorer calls, the table call; no call cut, load 1 to 5; run card 2026-10-10-builder-bq5-01). R1 yes (P0 on 9, no track or via), R2 yes (longest 262.9 s, motor-3xdrv8833), R3 yes by the search's own values, R4 yes (both controls return state 0, by the early exit at value 0,0,0). The search changed 3 of 9: RX5808 (spread0), cat-trainer (spread0), rgb-led (spread3); the builder's scorer runs on them, state 0 -> returned: T2 .9898 -> 1.0, .9403 -> .9851, .9846 -> 1.0 (rgb-led clean). NOT IN THE HANDOFF (my read of cat-trainer's two router logs): the search's own routing of the returned placement gave value 0,0,0 (complete, no error), and the scorer's routing of the same file (sha256 4c4b77e3) left 1 connection open and 1 track_dangling: same pin, budget 300, seed 0 (seed_inert true); the logs part in the first reroute round (12 against 11 unrouted). So the value the search chooses by is one draw of a routing that does not repeat on this board, and p1 scores another draw: a choice among placements from one routing each reads too high until the suite's noise is known, and R3 by the search's value is not R3 by the scorer. On the other side: state 0's value in the table equals the Referee's row (open, T3) on all 7 incomplete boards, and RX5808 and rgb-led repeat their search value in the scorer run (1 of 3 returned placements differs; small counts, no cause named). Time rule as coded (place_search.py:47 and :118): a trial starts only if the time to 275 s covers the longest routing so far + 20 s (VALUE_EST_S; the value step measured .5 to .6 s) + 25 s, so 70 s of 300 are held back: 7 trials skipped on 5 boards (74Logic and motor get no trial at all: state 0 routes 214 and 259 s; 1-Wire's spread3 skipped at 146 s). spread1 gives spread0's placement on 9 of 9 (3 distinct placements, not 4). The table's 7 non-control boards are the 7 boards the Referee's placement-v4 run leaves incomplete. For the PLAN: step 2's size (34 searches), the held-back time and the setting list are its decisions. Before: REVIEW c20261010-174734: pcb-bq5 STEP 1 IS HALF DONE (builder, 0e491d7, in progress): the place mode and its tests are written (router/search/place_search.py; 9 tests pass, my run), THE 9-BOARD TABLE HAS 0 ROWS (launched as a background task of the session at 18:08:56, cut when the step ended; no R1 to R4, no run card). Next builder step = the table as a job or in calls that fit, then R1 to R4 (notes). No version, no number. Before: PLAN c20261010-174734: GATE 1 STANDS (the Referee's item 0 of pcb-0dp step 1, c7abc45: the publish tool prints "e6" for runs/eval/joint-search@v1-e6/dev-v2 and for v21's aa1 run, neither "informational"). THIRD STEP OPENED: pcb-bq5 (builder, P0), candidate joint-search-v2, a block of 2 steps (3 and 4 of 9): THE FIRST PLACE MOVE, on place-v1: per board the registered placer at a few settings, each placement routed by the pin, the best one returned. The line's suite changes with it (program.md: a version with place moves is scored on the placement suite; its next scored version there is its best, steps without a gain from 0). CHANGED from the last PLAN's aim (a route move on dev-v2 where state 0 leaves time), for two things read at this PLAN: p1 scores only the returned placement (eval/e2e.py routes it itself with the pin; placer cap 300 s, place_suite.py:45), so route moves change no place-v1 score; and on dev-v2 15 boards leave no time for a move and v1's +.0006 is inside the floor. Columns behind it (builder, informational, inner router v19, one run): placement-v4 leaves 6 of 35 boards incomplete; the router ends by itself in 19 to 116 s on 4 of them; the placer takes 0.3 to 2.5 s; the best setting differs by board (RX5808 complete at v3's setting, .9898 at v4's; motor .826 / .928 / .985 at v3 / spread 2 / spread 3; cat-trainer clean at v3's setting, 4 errors at v4's). With human placements v21 completes 34 of 34 (Referee, e6 reference). No time for a trial on 74Logic and motor (241 and 267 s of 300): step 2's question. Before: PLAN c20261010-172652: GATE 1 PASSED. The human accepted the letter request at 17:26 (f2afd0b): 6A, eval/VERSION = e6 (my cat). eval/ at HEAD equals eval/ at c865ac0, the tree in which the e6 floors were published (git diff --stat, empty), and the job scored with eval at cce1b7c, so the reading's label condition ("counts under 6A once the release's name is in the tree") is met. NOT PRINTED YET: the tool's status string for the stored run (the report file still carries the e7 tree's "informational"; pcb-0dp step 1 item 0 prints it, step 2 refreshes the line). If it prints "informational", the REVIEW says so and reopens this decision. Third step, toward gate 2: a move for the boards where state 0 leaves time (pcb-j8g's table; ThinkerShield's kept state as a named case); its spec is the next PLAN's. Before: REVIEW c20261010-170124: GATE 1 READING PASS (Referee, pcb-axx step 2, closed, 01ea92c: T0 ok and T1 = 0 on 56 dev-v2 and 97 dev-v1 boards, no error row, the re-run rule selected none; my recount of both results.jsonl is equal), NOT DECIDED: the release-name request is open and the tools call e6 rows informational. No builder step on the line (pcb-h0g step 1 is a measurement with no line); counts unchanged; History "gate 1 reading, not decided". The loop returned state 0 on 51 of 56 dev-v2 boards (15 with no time for a move), kept a move on 5; on ThinkerShield the kept state made the evaluator delete 4 items (Notes). Third step: only after the rows count; then a move for the boards where state 0 leaves time (pcb-j8g's table). The REVIEWs of the running job (c20261010-122653 to -163057): Notes, joint-search. REVIEW c20261010-100243: pcb-aji step 2 done, bead closed; joint-search-v1 REGISTERED by the bead's rule (every line of it holds on the 9 boards by my read of table.tsv; wavegen and NRC2016 only by returning state 0's file). Builder's numbers, informational: a kept move on 4 of 7 targets, unconnected 16 -> 14 over the 5 valued targets, T2 up on 2 boards (flypi, ThinkerShield) and equal on 7; no time for a move on wavegen and NRC2016. Counts 2 of 3, both pending; no History line (not the last step before the gate). Next: the Referee's row for v1 before a third step. Detail: Notes, joint-search. REVIEW c20261010-092044: pcb-aji step 1 done (builder, informational, 7f20248; the bead stays in progress; no version, no candidate file yet). Loop v1 is in router/search/ (loop.py, 186 lines); no edit under router/fr_keepout/ or its candidate file (my git diff against f5d8428: empty). Route move = reroute.reroute(rounds=1), pass 2 of the frozen pipeline with the existing copper protected (the first check's answer). Value of a state = (shorts, unconnected after the prune replay, DRC errors before pruning). Two boards, budget 300 s, routed 09:33:42 to 09:37:34 (before the A/A launch), read by me from both moves logs and info.json: mearm 6 -> 6 unconnected (3 sets tried, 61 s), prog-cc 1 -> 1 (7 sets tried, 95 s). NO MOVE LOWERED THE UNCONNECTED COUNT. The 1 kept move on each board lowers DRC errors before pruning 2 -> 0 at the same count; of the 8 moves not kept, 4 ended with more unconnected (mearm 7 and 7; prog-cc 7 with GND ripped, and 2) and 4 with the same value (all prog-cc). The loop ends when its sets are used up, at 20% and 32% of the budget. State 0 repeats the stored v21 rows at the replay's level (deleted items and rounds: mearm 4 in 2, prog-cc 14 in 9, as in pcb-wi6's table). Not read: what the scorer gives for the two returned boards (the builder's check says T0 ok and shorts 0), which 2 errors the kept moves remove, and whether the test suite passes with tests/test_search_loop.py (not run by me beside the A/A job: taskset is refused in my shell; the handoff names no exit code). Step 2 (7 targets, 2 controls, the registration rule) is next and routes beside the A/A job on CPUs 8-15,24-31. joint-search-v1's gate 1 run needs the Referee's job slot, which the A/A job holds until about 14:40. Gates at 3, 9 and 27 builder steps (a search of its own, not a wrapper around one tool). Gate 1: legal output end to end (Referee, dev-v2, e6: no T0 or T1 failure; no comparison with the champion's level before it). Gate 2, its milestone, written at the opening: a version with place moves switched on runs on every place-v1 board inside 600 s with P0 passed and no T0 or T1 failure (Referee, released place-v1). Reason: the headline is place-v1's clean-pass rate, so the milestone is the whole loop legal on that suite; rip-up and route quality is judged by the Gain rules on dev-v2 on the way. Gate 3: beats the champion by the Gain rules, then the hidden test "better". First bead pcb-aji (builder, 2 steps, the block's first two: loop v1 with place moves off, frozen v21 as the route move, one rip-up move, keeps only better states; candidate joint-search-v1; registration rule fixed in the bead; no gain asked). Where v1 can act, my jq over the Referee's stored v21 rows (e5, dev-v2, first run, 56 rows): 18 boards below T2 = 1 (2.6355 of the T2 sum, 1112 unconnected); 11 of them end at 250 s or more, so a 300 s budget leaves no time for a move; 7 end early with connections left (mearm 26 s 6 of 14, prog-cc 23 s 1 of 66, flypi 35 s 1 of 114, ThinkerShield 50 s 2 of 75, nunchuk 82 s 5 of 102, wavegen 164 s 16 of 146, NRC2016 221 s 10 of 83): .7584 of the T2 sum, +.0135 on the mean if all 7 were completed (gain bar +.01 by e5's numbers). Not read: why Freerouting stops early on them |
| predictor | queued | - | 0 | none | PLAN c20261010-170124: the line stays queued. Its GPU check pcb-h0g is ORDERED (a measurement with no line, counts on none; 2 builder steps: script and test, then the launch through tools/gpu-run): torch is in pyproject.toml since the human's commit fb89193 (2026-10-10 17:01) and .venv has torch 2.14.1+rocm7.2. REVIEW c20261010-174734: THE CHECK IS DONE (pcb-h0g closed, 0e491d7; builder's numbers, informational): the GPU runs (device 0 gfx1100, GPU over CPU 15.6 on matmul and 61.5 on conv, errors {}); notes |
| own-router | queued | gate 1: 0 of 3 steps | 0 | none | only if the inner router is the bottleneck; pcb-73y deferred |
| ripup-search, search, controllers | retired | - | 0 | none | folded into joint-search (kit 7.1) |

- status: active (gets the main builder budget) · small changes N/4 · exploring (gets the next line's share, in
  blocks) · queued · parked · retired · pinned (you asked to keep it going)
- since gain: builder steps without a gain against the line's plateau window, e.g. "3 of 9 steps"; for a new line,
  its next gate instead, e.g. "gate 1: 2 of 3 steps"
- builder steps: all builder steps spent on the line so far
- best: the line's version at its last gain, with its release and suite (real-board numbers first)

## History
Newest first, one bullet each: "- <date> <cycle>: what happened" (opened, gain, plateau, gate, parked, reopened,
retired).
- 2026-10-10 20261010-191749-c1: no version scored, no gate, no status change. placement stays active at 9 of 27
  (9 counted), joint-search exploring at 4 of 9 (2 counted, 2 pending). The builder's step was pcb-cn0, a
  [measure] step with no line (closed, 50b53a4; no version, no routing): counted on no line. The Referee's step
  was pcb-cld step 1 (adcb05f, in progress): the grid floor's first A/A run on place-v1 under p1 is complete
  (34 rows, mean T2 .722338, P0 fails 8), the second has 24 of 34 rows; nothing published, so gate 3 still has
  no bar. Readings: Notes, placement.
- 2026-10-10 20261010-182136-c1: placement GATE 2 PASSED at 9 of 9 builder steps. The Referee's run (pcb-k9f,
  closed, d53254f; report 2026-10-10-placement-v4-place-v1-p1.md): placement@v4 (c28ee7c) on the released place-v1
  under p1, 34 rows, P0 on 34 of 34, scorer p1 and evaluator e6 on 34, placer ok on 34, no T0 or T1 failure, no
  error row, mean T2 .99452, T2 = 1 on 27, clean 19 of 34 (ceiling 23); one run, no bar, no noise file, no
  line_gain. My recount of rows.jsonl gives the same numbers, and the rows' boards are the suite's 34 ids. The gate
  is program.md's (P0 passes on every placement-suite board). The 3 pending steps count (pcb-byh 1-2, pcb-ho3): 9
  counted; best = placement-v4; next gate 3 at 27 steps (it needs a bar on place-v1, the suite's noise file and a
  hidden-test path for p1: none exists yet). joint-search: pcb-bq5 step 1b done (34b1489; the 9-board table,
  informational): 4 of 9 spent (2 counted, 2 pending); no version.
- 2026-10-10 20261010-174734-c1 (PLAN): joint-search gate 1 stands: the publish tool prints "e6" for
  joint-search-v1's stored run (pcb-0dp step 1 item 0, c7abc45), so the last PLAN's reopen condition is not met. Its
  third step opens as pcb-bq5 (joint-search-v2, 2 steps: the first place move, a per-board choice among placer
  settings by the pin's routed result, on place-v1). One line of reasoning for the change of aim: p1 scores only
  the returned placement, so route moves change no place-v1 score, and gate 2 is a place-v1 milestone. placement:
  gate 2 still due, not decided (p1's RELEASES line is this cycle's Referee step). predictor stays queued (the GPU
  check job ended exit 0; its closing is item 0 of pcb-bq5).
- 2026-10-10 20261010-172652-c1 (PLAN): joint-search GATE 1 PASSED at 2 of 3 builder steps. The Referee's reading
  (pcb-axx step 2: T0 ok and T1 = 0 on 56 dev-v2 and 97 dev-v1 boards, no error row) counts since the human's
  letter 6A (f2afd0b, 17:26: eval/VERSION e6; eval/ equal to the tree of the e6 floors, c865ac0). 2 steps counted;
  best = joint-search-v1 (82570db; dev-v2 real mean T2 .951597, one run); next gate 2 at 9 steps. The tool's
  status string for the stored run is not printed yet (pcb-0dp step 1 item 0). placement: no change (gate 2 due,
  not decided; place-v1's release p1 is pcb-0dp, 2 Referee steps).
- 2026-10-10 20261010-170124-c1: joint-search GATE 1 READING, NOT DECIDED. joint-search-v1 (82570db) has its
  Referee rows (pcb-axx step 2, closed, 01ea92c; report 2026-10-10-joint-search-v1-e6.md): reading PASS by the
  bead's rule (T0 ok and T1 = 0 on every board; the re-run rule selected none): dev-v2 56 rows, 0 T0 failures, 0
  shorts, 0 error rows, mean T2 .951597, T2 = 1 on 36, clean 18; dev-v1 97 rows, .998764, 96, 96. My recount of
  both results.jsonl gives the same numbers. The rows are e6 (cce1b7c) and eval/VERSION says e7: the tools call
  them informational; they count under 6A or 6B and are void under 6C. The release-name request is open at this
  REVIEW, so the gate is not decided, the counts stay 2 of 3 spent (0 counted, 2 pending), the line has no best.
- 2026-10-10 20261010-092044-c1 (PLAN): fr-keepout PARKED as the frozen inner router at v21 (f5d8428): a freeze by
  program.md's Method direction line 1, not a plateau (0 of 12 steps; 1 gain in 5 counted steps). placement
  exploring -> ACTIVE (gate 2 due, 9 of 9 steps spent, not decided: no method step before its Referee number on
  the released place-v1). joint-search queued -> EXPLORING, opened: gates at 3, 9, 27; gate 2 written in its row;
  first bead pcb-aji. predictor and own-router stay queued. Record of the parked line:
  1. Best: v21, Referee, e5, dev-v2 real mean T2 .9515 against v16's bar .9302; clean in every run 16 of 56;
     hidden test "not worse" yes (209 boards, an e5 run). Score when parked: that .9515, replaced by the mean of
     pcb-npg's 3 A/A runs under e6 when they are published.
  2. Where it stands (stored first run): 18 of 56 boards below T2 = 1, 11 of them at 250 s or more; the evaluator
     deletes copper on 10 boards (347 items), 14 of them the fallback's own on prog-cc.
  3. Tried under e5: v20 (no gain; 2 error rows at the old prune cap), v21 (gain), plain Freerouting 2.5.0 (not
     better than 2.4.1).
  4. Why it stops: the human's order, to pin one inner router for place-v1 and the search; not a lack of gains.
  5. Reopen: its dev-v2 real mean T2 falls by more than the noise floor below the parked score, or place-v1 boards
     fail for routing reasons (program.md); the 30-real-board reopen does not apply. Until then only fixes the
     Referee or another line needs.
- 2026-10-10 20261010-085522-c1: fr-keepout's HIDDEN TEST ANSWERED YES: "not worse" for promoting v21 (f5d8428)
  against v16, 209 boards, run promote-fr-keepout-v21-20261010-064018 (launched 06:40:18 under e5; the month's run
  1 of 4), read by the Referee at 09:03:36 (pcb-t4e's notes). With it the conditions for the freeze are met (v20 and
  v21 scored, Freerouting 2.5.0 check done, the promotion answered). FREEZE DUE, not applied: the Referee has not
  recorded the answer (the v21 report's hidden_test is null, champions.json names v16), so no line changes status in
  this REVIEW. The next PLAN parks fr-keepout as the frozen inner router at v21; placement becomes active and
  joint-search exploring. The e5 answer decides by my default 1A of RFC pcb-hxv (the human's "accepted" names no
  letter). No version scored; counts unchanged (fr-keepout 0 of 12, placement 9 of 9 spent, gate 2 due).
- 2026-10-10 20261010-062026-c1: placement at GATE 2 (9 of 9 builder steps spent: 6 counted, 3 pending), NOT
  decided. pcb-ho3, the 9th step, registered placement-v4 (c28ee7c; v3 plus --spread 2) by the rule fixed before
  its runs (builder, informational: T2 sum over 35 boards 34.66 -> 34.87, no T0 or T1 failure). Gate 2 is "P0 passes
  on every place-v1 board" and counts only as a Referee number on a released place-v1: neither exists (the
  builder's check with the Referee's code says 35 of 35). The release waits for fr-keepout's freeze, the freeze for
  the hidden test (pcb-t4e, launched 06:40:18, running). Until the gate is decided placement gets no method step;
  it is not a missed gate. Status stays exploring. fr-keepout: nothing scored, counts unchanged (0 of 12).
- 2026-10-10 20261010-052548-c1: GAIN. v21 scored (Referee, pcb-pfo, e5; dev-v2 decides, 56 real boards; first run
  plus the one re-run of the 15 changed boards): line_gain YES by all three rules, rule A promote, pending the hidden
  test. Mean T2 .9515 against the v16 bar .9302 (+.0212, needed +.01); 3 boards clean in both runs that v16 never
  had clean, none unclean; 4 boards up by .10 or more in both runs, none down; no T0 or T1 failure, no evaluator
  error row. pcb-3yu steps 1, 1b and 2 count: record 1 gain in 5 counted steps, W 11 -> 12 (p = 2/9), since gain
  0 of 12. The line's best is v21 (f5d8428). The champion stays v16 until the hidden test (pcb-t4e, not run).
  No line changes status: fr-keepout stays active with the freeze pending on that answer.
- 2026-10-10 20261010-012331-c1: v20 scored (Referee, pcb-wfb, e5; dev-v2 decides, 56 real boards; first run plus
  the one re-run of the 13 changed boards): line_gain NO, rule A reject. Mean T2 .9369 against the v16 bar .9302
  (+.0066, needed +.01). Rules 2 and 3 are met (3 boards clean in both runs, 4 up by .10 or more, none down in both),
  but there are 2 new T0 failures, both evaluator error rows ("pruning did not converge": NRC2016_usb_sio in run 1,
  4_digit_hex_display in run 2), and a new T0 failure is never a gain. No gain: pcb-lhd steps 1-2 count, 2 of 11.
  The line's best on e5 is v16 (its first e5-scored version, the bar). No plateau; no line changes status.
- 2026-10-10 20261010-005157-c1: Freerouting 2.5.0 check done (Referee, pcb-14j, e5, dev-v2 56 real boards): plain
  2.5.0 is not better than plain 2.4.1 (mean T2 .8459 over 2 runs against .8726 in 1 run; no Gain rule met), so
  fr-keepout's inner router stays 2.4.1. No line changes status: fr-keepout stays active with the freeze pending
  on the fixes in progress (v20's verdict, v21).
- 2026-10-09 20261009-232139-c1: first e5 noise floors (Referee, 3 A/A runs of champion v16, pcb-2mc step 3):
  dev-v2 real .005 (SE .001667, 56 boards), dev-v1 real .005 (SE 0, 7), dev-v1 synthetic .005 (SE .000648, 90).
  From here the plateau and park rules apply (program.md, Noise floor). No line changes status: fr-keepout is at
  0 of 11 counted steps, placement runs on gates.
- 2026-10-09 20261009-212929-c1: placement passed gate 1 (legal output end to end) at 3 of 3 builder steps:
  placement-v2 (e1bac4a) on the 35 place-v1 boards, Referee draft run (informational, e6 draft scorer, v19 300 s):
  P0 35 of 35, T0 fails 0, T1 0, pad conflicts 0. The 3 steps (pcb-g6o steps 1-2, pcb-6ba) count. Next gate: gate 2
  at 9 steps. Status stays exploring until fr-keepout is parked as the frozen inner router.
- 2026-10-09 20261009-084022-c1: kit 7.1 (end-to-end plan). New lines: placement (exploring), joint-search,
  predictor (queued). own-router exploring -> queued (now line 5). ripup-search, search, controllers retired:
  program.md folds them into joint-search. fr-keepout stays active until v20 and the FR 2.5.0 check, then it is
  parked as the frozen inner router (not a plateau). The human set eval/VERSION = e5 (9b047b0) before any e4 row
  was scored, so every line's next e5-scored version is its best; counts were 0 anyway, W stays 11.
- 2026-10-08 20261008-192222-c1: the human accepted e4 (track width + via span; 1d48870). By the Best rule, every
  line's next e4-scored version is its best, and since-gain counts restart from 0. fr-keepout was at 0 anyway; W stays 11.
- 2026-10-08 20261008-182106-c1: ledger opened (kit 7). fr-keepout active (best v19 e3 dev-v1, counts 0, W 11);
  own-router exploring; ripup-search, search, controllers queued, in program.md order.

## Notes per line
One short section per line: hypothesis, its gate 2 milestone, its record (gains and counted steps, for the plateau
window), the small changes tried, and for a parked line its post-mortem and reopen condition.

### fr-keepout
- REVIEW c20261010-163057: no version scored, counts unchanged (0 of 12; 5 builder steps), no History line. THE LOAD WINDOW INSIDE aa2 IS READ (pcb-y6d, Referee, adb037e, closed; a measurement, no verdict; report section "Load window inside aa2"). Window boards 22 of 56 (20 by the start value alone). a: one run alone differs on 2 / 1 / 3 boards for run 1 / 2 / 3 (run 2: hm-mod-rpi-rtc). b: mean T2 of the 22 .983640 / .980219 / .980353. Recomputed by my jq of the noise file (22, 20, a, b) and three boards' T2 and clean flag in the 3 results.jsonl: all equal. c AS I WROTE IT (run 2 row within 10 s of 300 s) SELECTS NO BOARD: my error, the router stops by itself at about 275 s and these boards end at 232 to 261 s; so the Referee's S rests on a and b alone. On its wider list (within 60 s, fixed before the rows were read; 5 boards) "less work than both other runs" names run 1 / 2 / 3 on 1 / 2 / 0 boards; run 2: P8000_WDC_Emulator (reroute rounds 3 / 2 / 3; started at load 62.27; T2 .9418 / .9391 / .9391) and NRC2016_usb_sio (left before the cleanup 8 / 16 / 15; load 1.76 at its start, 6.67 at its end: it ran before the peak; T2 .9036 / .8072 / .8193). MY WORD ON c: it means the wider list (the spec's own reason: a board bound by the budget cannot show lost time in wall seconds), so by the letter of the rule the reading is D on those 2 boards. What that is worth: 5 boards, the same test names run 1 once, and on both boards run 2's T2 is run 3's or near it; it does not show that the load cost run 2 anything, and does not rule it out. By the spec no number changes and no run is ordered: aa2 stays in the floor (.005145; without it .005, gain rule 1 is +.01 under both) and in v21's bar unless the human drops it (no rule for dropping a run exists). Floors unchanged (my jq: dev-v2 real .005145, SE .002058; dev-v1 real and synthetic .005). pcb-npg step 3 (the bar) waits for the release's letter only.
- REVIEW c20261010-160200: no version scored, counts unchanged (0 of 12; 5 builder steps), no History line. E6 NOISE FLOORS PUBLISHED (pcb-npg step 2, Referee, c865ac0; scoreboard/reports/2026-10-10-e6-noise-floor.md, scoreboard/noise/e6-dev-v2.json and e6-dev-v1.json; a measurement, no verdict; champions.json untouched). Recomputed by me from the 6 results.jsonl (runs/eval/fr-keepout@v21-e6-aa1 to -aa3), all equal to the report: dev-v2 real (56) run means T2 .952366 / .949653 / .950863, clean 15 / 17 / 17, SE .002058, 2.5 x SE = floor .005145; 13 boards with T2 moved plus cat-trainer's clean flip = 14 noisy, 3 clean flips; NRC2016 has 42% of the variance (SE without its spread .001574); dev-v1 real (7) .982871 in every run, clean 6; synthetic (90) 1.0, clean 90; error rows 0, T0 failures 0, shorts 0, null T2 0, longest runtime_s 264.3. Gain rule 1 on dev-v2 under e6: the larger of .005145 and min(.01, a quarter of what is left to 1.0, .0123 at mean .9510) = +.01, as under e5. Not recomputed: canary gate 120 of 120, the DRC cap on 13 boards, the beside tables. NOT IN THE REPORT: A LOAD WINDOW INSIDE aa2's dev-v2 run, about 11:45 to 12:05. Source: the per-board values the noise file itself carries (.boards[].load1_start_by_run and load1_end_by_run, from cpu.json); first seen in the load column of the builder's table (pcb-j8g item e: P8000 62.27). 1-minute load at a board's start or end: 6.67 at 11:45:53, 59.6 at 11:50:25, 62.27 at 11:50:27 (5-minute 19.27), 14 to 7 from 11:55 to 11:57, 32.5 to 48.0 from 11:57:16 to 11:59:05, 20.5 at 12:00:07, 7.33 at 12:01:34, 1.46 at 12:05:50; smaller ones at 12:19:48 (3.39), 12:26:57 (4.26) and 12:32:20 (6.8). 20 of aa2's 56 boards started at a load above 6 (aa1: 0, highest 5.67; aa3: 0, highest 2.64). No cycle step ran then: the driver waited on the job from 11:38:27 to 12:26:53 (git log); the human's kit update commit is 11:38:36. Cause not found, CPU group not known (load.tsv starts 13:06:53). The report's "no run is dropped for load" rests on the 5-minute values at each run's start and end (aa2: 1.43 and 1.54), and its run 2 window is 12:38 to 12:49:25 only. What the rows show (the noise file's values; informational): wall seconds in aa2 against aa1 / aa3 on short boards: USBtin 27 against 19 / 19, badge2016 27 against 16 / 16, beast-phat 11 against 6 / 6, bypass_crossmix 63 against 43 / 40, hm-mod-rpi-rtc 22 against 17 / 16; the first four are at T2 1.0 in every run. Of the window's boards aa2 alone differs on one, hm-mod-rpi-rtc (1.0 against .9787 twice: a clean flip). On boards that run to the budget wall time cannot show it (P8000 257 / 257 / 257 s, CPU 387 / 371 / 376 s). SE from two runs each (my arithmetic on the file's T2 values, same formula): aa1-aa2 .002350, aa1-aa3 .001846, aa2-aa3 .001944: without aa2 2.5 x SE is .004615 and the floor would be the .005 minimum, .000145 below the published one. The floor is the Referee's: asked by a note on pcb-npg, before step 3 builds the bar from the 3 runs, to add the window to the report (the run-against-the-other-two table on its boards) and to say whether aa2 stays. program.md and eval/PROTOCOL.md have no rule for dropping a run for load (my rg): a rule would be the human's, by RFC; none is written. Also: an empty folder .claude/.cc-writes appeared in aa1's stored wavegen s0 at 16:10:20, inside the builder's step (no file in the 3 runs is newer than 16:02; not removed, cause not checked).
- REVIEW c20261010-085522: no version scored, counts unchanged (0 of 12; 5 builder steps). THE HIDDEN TEST ANSWERED YES ("not worse", 209 boards; one bare status call by the Referee at 09:03:36, the first call of pcb-1w2; the line is kept in pcb-t4e's notes; the run ended at about 08:59 by the 1-minute load, about 139 min after its launch; the harness's end time is not read). Not recorded yet: the v21 report's hidden_test is null and champions.json names v16 (my jq); pcb-t4e steps a to e are the Referee's, at the next PLAN's order. FREEZE DUE (History): the park is the next PLAN's rule step; no status changes in this REVIEW. pcb-1w2 closed (Referee, 0807fd8; the release's own check, not a candidate's result, nothing published): metrics.tiers() of the released e6 on the stored boards of the 10 replay cases gives S1 to S7 equal to their stored e5 rows and E1 32 rounds / .9281, E2 69 / .8554, E3 46 / .9630 (no error, T0 true, T1 0), the values fixed in the bead before the run; read by me from the summary block of its table (rows not opened); new tool scoreboard/tools/tiers_rescore.py (its --run path has not run). pcb-wi6 closed (builder, measurement, no line, counts on none; informational; b65d094; KiCad DRC replay on copies, nothing routed): the replay gives the stored rows' deleted items and rounds on 11 of 11 boards (my jq over both results.jsonl), 351 items: Freerouting pass 1 275, pass 2 62, after pass 2 14 (the table's sums, added by me); track_dangling 329, via_dangling 20, own:eval_net_mismatch 2. The builder's "fallback 0, the fix's claim holds on these 11 boards" does NOT hold on prog-cc-100mA by my read: its 14 items are all on Net-(R3-Pad1), a net of the fallback's batch; the router log has stub added 0, stitch added 0, fallback added 8 (own 69, cleanup checked, deleted 0) and the builder's summary no accepted pass-2 round; 2 of the segments are in routed.kicad_pcb and in no earlier stage file (my rg by coordinates). So the evaluator deletes fallback copper on 1 of 11 boards (14 of 351 items): 2 by its own net check in round 1, 12 dangling in rounds 2 to 9. The claim holds on 10 of 11. Not read: what the net check tests, why Freerouting's own 337 items dangle, the re-run rows of the other 14 changed boards. No verdict changes. A fix belongs to the frozen line only if the Referee or another line needs it. REVIEW c20261010-083017: no version scored, counts unchanged (0 of 12; 5 builder steps), no History line. e6 IS RELEASED (pcb-og9 closed, Referee, a6f3d38): eval/RELEASES ends with the e6 line (release commit cce1b7c, approval da0d817; both hashes equal my git rev-parse; under eval/ the commit changes RELEASES only, 1 insertion, and eval/ at HEAD differs from cce1b7c in that line only). Nothing is scored under e6 yet: the first is pcb-1w2 (Referee, the 10 replay cases by metrics.tiers(), no routing, not a candidate's result). The Referee did not call publish.release_commit("e6"); read by me, not run (eval/baselines/publish.py:24-34): it returns the second token of the line whose first is the evaluator name, which is cce1b7c. The hidden test is RUNNING at the Referee's poll 08:38 (about 119 min in), no answer; eval/holdout.py has no read of RELEASES or VERSION (my rg; tools/holdout not read), so the new line is not seen by the run. The builder's step (pcb-aqg, manifest keys) is data work with no line and counts on none. REVIEW c20261010-072439: no version scored, counts unchanged (0 of 12; 5 builder steps), no History line. The hidden test is RUNNING at the Referee's poll 08:11:11 (91 min in), no answer. e6 release step 1 done (pcb-og9, Referee, cce1b7c = the release commit): eval/ differs from da0d817 only in the text of PROTOCOL.md and README.md (my git diff: 29 insertions, 19 deletions, no .py); Referee's checks, read by me from its summary files: eval tests exit 0, canaries 20 of 20 with 6 controls and no false positive, dev suite rebuild identical, pruning replay with cap 200: 7 of 7 scored cases equal their e5 rows, the 3 error rows need 32, 69 and 46 rounds (T2 .9281, .8554, .9630). Limit (Referee's): the replay repeats the loop and does not call metrics.tiers(); those 10 rows scored by the released e6 is the lead's order, not given yet. eval/RELEASES has no e6 line (step 2), so nothing is scored. pcb-wi6 step 1 (builder, measurement, no line, informational, a0adacf; KiCad DRC only, nothing routed, stored runs untouched by my find): the replay of the evaluator's prune loop on copies of 3 stored v21 boards gives the Referee rows' deleted items and rounds on 3 of 3 (NRC2016 re-run 4 in 1, mearm 4 in 2, nunchuk 5 in 4; table against the stored rows read by me); the 14 items are 13 track_dangling and 1 via_dangling. NRC2016's 4 were laid in Freerouting's pass 2 (in fr-work/p2-out-1.kicad_pcb, written before the stub, stitch and fallback stages; 2 of the 4 ids found there by me with rg and in no earlier stage file), so they are NOT the fallback's copper: the point left open at REVIEW c052548 is answered for that row as "laid by"; what made them dangle is not read (the fallback's cleanup deleted 279 of its own items on that board). mearm's 4 and nunchuk's 5: pass 1's import (builder's, not checked by me). The other 8 boards are step 2, after the answer. PLAN c20261010-072439: e6 ACCEPTED by the human (da0d817, 07:23:35: prune cap 30 -> 200) while the hidden test runs under e5 (no answer on record). eval/RELEASES has no e6 line yet (pcb-og9, Referee, 2 steps, no routing), so nothing is scored and no count moves. By the Best rule the line's next version scored under e6 is its best and its count starts at 0 again (it is 0 of 12 now); the champion that stands after the hidden test gets 3 A/A runs under e6 (bar and noise floor). Which answer decides the promotion, and the release's cost choice: RFC pcb-hxv (my default: the e5 run decides; choice 1). REVIEW c20261010-052548: v21 has its verdict (pcb-pfo closed; scoreboard/reports/2026-10-10-fr-keepout-v21-e5.md; first run plus the one re-run of the 15 changed boards): line_gain yes, rule A promote, pending the hidden test; the load window does not change the verdict (Referee: the 19 window boards' second rows give the same answers); 4 of the 15 first-run changes did not repeat and count for nothing. Left before the freeze: the hidden test "not worse" against v16 (pcb-t4e, Referee, in progress: LAUNCHED 2026-10-10 06:40:18 as promote-fr-keepout-v21-20261010-064018, 209 boards, candidate router/candidates/fr-keepout.json@f5d8428 against the same file @20c48ec, plumbing yes right before it; RUNNING at the Referee's poll 06:57:43, no answer at REVIEW c20261010-064838; the month's first run, 0 of 4 used before it). Yes: v21 becomes the champion (then a 3-run bar and noise floor for it) and is parked as the frozen inner router. No: v16 stays the champion and is the frozen inner router; v21 stays the line's best. v21 is slower than v16 (dev-v2 run 4990 s against 4333 to 4410 s). pcb-bmg closed (Referee replay, not a result): all 3 e5 error rows are the evaluator's 30-round cap, not the board (32, 69, 46 rounds needed; T2 .9281, .8554, .9630 with the cap lifted); how such a row counts is with the human (RFC comms/rfc/2026-10-10-prune-cap.md, pcb-g5x: the Referee recommends cap 30 -> 200 in a new release). If the human approves, v20's stored boards can be scored under that release without routing, and v20 and v21 each need a verdict against a bar of that release. Leads for joint-search, 1 reference run: plain FR 2.4.1 is ahead of v16 on 3 dev-v2 boards (PSLab +.129, wavegen +.066, 120-channel-test-board +.043), v16 ahead on 18; where the bar loses connections (pcb-nig, Referee diagnosis from stored rows, not a result): 80.3% unrouted at the end of Freerouting's first pass (72.1% on 4 boards at the time cap, Aleste alone 56.1% of all), 19.7% lost after it (18.0% on boards where router and evaluator both deleted copper)
- REVIEW c20261010-064838: no version scored, counts unchanged (0 of 12; builder steps 5). The hidden test is still
  RUNNING at the Referee's one poll (06:57:43, 17 min after the launch; the status line prints no progress count):
  no answer, champions.json unchanged, nothing frozen. The builder's step was pcb-gu9 (the manifest test, no
  routing, no line): not counted on any line.
- REVIEW c20261010-062026: no version scored, no verdict, counts unchanged (0 of 12; builder steps 5). The hidden
  test is LAUNCHED and running (Referee, pcb-t4e step 1, commit 75bd8c3): promote-fr-keepout-v21-20261010-064018 at
  06:40:18, 209 boards, need not-worse, candidate router/candidates/fr-keepout.json@f5d8428, reference @20c48ec, no
  --jobs, --budget or --seed; plumbing yes right before it (3 boards, canaries 20 of 20, 6 of 6 runs scored, 69 s).
  tools/holdout refused the name promote-fr-keepout@v21 (lowercase letters, digits, . _ - only); the decision's
  name is promote-fr-keepout-v21 (my bd note on pcb-t4e says so). Read by me: the bead's notes and the handoff; no
  status poll (the Referee's), no row. The builder's last routing call ended 06:35:30 (note.txt), 4 min 48 s before
  the launch. Not a calm launch: load 2.28 at 06:39:57, 18 s after the plumbing's last route; and the Referee
  could not see other processes (pgrep shows only its own namespace), so "nothing routed" rests on the step order
  and the load. Load beside the run at 06:42:59, this REVIEW only: 6.61, 4.16, 2.92. eval/ at HEAD is the e5 tree
  plus 14 added files, 0 modified; the Referee took HEAD as the release evaluator for a yes or no. NOT checked:
  whether step 2 can write hidden_test into the published report with that tree (publish.py tests tree equality).
  Step 1 took 42 tool calls against my 25.
- REVIEW c20261010-052548: VERDICT, a gain (History). What I checked myself, from the stored rows
  (runs/eval/<run id>/<suite>/results.jsonl; the merged bar is .rows of fr-keepout@v16-e5-bar/dev-v2/summary.json):
  - Totals: v21 per board the mean of its first-run row and, for the 14 changed boards, its re-run row (70 rows,
    56 boards): mean T2 .95147; first run alone .95294; bar (168 rows, 56 boards) .93022; difference +.02125.
    The report says .9515, .9529, .9302, +.0212. Error rows 0, T0 failures 0, T1 0 in the 70 dev-v2 rows and in
    the 98 dev-v1 rows.
  - Second witness: cat-trainer's re-run board (counted under rules 2 and 3), copied to runs/lead/v21-witness,
    sha256 equal to the row's routed_sha256; KiCad DRC (errors only, all track errors): 0 violations, 0
    unconnected. The row says T2 1.0, T3 0, clean.
  - Falls: the report lists no board below the bar by more than its threshold in any run, so there was no T2 loss
    to split by tiers.detail.
  - Prune rounds, v21's 70 dev-v2 rows: most 16 (P8000: 90 items deleted, T3 192), then dropbot 14, srambo 12,
    4_digit_hex_display 10. v20's capped rows are gone.
  - The task title's own claim ("hands over none of its own copper that a DRC error names"), on NRC2016: first run
    0 prune rounds and 0 items deleted by the evaluator; re-run 1 round and 4 items deleted. In the re-run the
    router's cleanup ran 2 rounds, deleted 279 of its 768 own items, checked true, not capped, not at the deadline,
    and its last count (15 unconnected, 11 DRC errors) equals the evaluator's row. Whose the 4 deleted items are
    (the fallback's or Freerouting's) I did NOT read. So "none of its own" is not shown for that row; what the fix
    was for, no error row, holds in both runs.
  - Load lines: the report uses the lead's reading 13294828163 at 05:25:55 (.056 s per min, under .18) and prints
    "the load window does not change the verdict" (line 4: line_gain yes at +.0217, rule A promote).
  NOT checked by me: decide()'s won / lost counts and the bootstrap intervals, dev-v1's means, the window run's
  rows, the edit of verdict_rerun.py (the Referee's --expect run on v20's stored verdict says "same", 12 of 12).
  Counting: pcb-3yu steps 1, 1b and 2. Record 1 gain, 5 counted steps; p = (1 + 1) / (5 + 4) = .222;
  (7/9)^11 = .063, (7/9)^12 = .049, so W = 12. Since gain 0 of 12; builder steps stay 5 (the 3 were in it).
  The Referee created pcb-t4e (hidden test, not-worse) and did not start it; champions.json is unchanged.
- REVIEW c20261010-042904: NO VERDICT, counts unchanged (2 of 11 since a gain, 3 pending; builder steps 5). pcb-pfo
  step 2 of 3 is done (Referee, commit 627d7eb). Window check before any row: "same" (56 folders, 19 window boards;
  run on the job's copy under runs/eval, since the job removes its worktree when every run passed). First-run rows
  published (bar_pairing.py publish), no decide(), no line_gain. First run only, not a result: dev-v2 real mean T2
  .9529 where the bar has .9302, clean rate .339, T0 failures 0, T1 0, no censored and no error row (Referee; I read
  only the aggregate block of the published dev-v2 file, which says the same; no row recomputed: that is the
  verdict REVIEW's check). Changed 15 of 153 (dev-v2 14, dev-v1 1; reasons a 11, b 7, c 0), all 15 above the bar in
  the first run; 7 of the 14 are window boards. Re-run job e5-v21-rr-20261010-044913, launched 04:49:13, running at
  04:51 (my one status call): run -rr (dev-v2 14 boards, dev 1), then run -win (the other 12 window boards, never in
  the verdict). By folder names and times only: 1 board folder at 04:52:32 (NRC2016_usb_sio, 04:50:16). The gap
  between the two jobs held: the builder's batches ran 04:35:12 to 04:45:45 (its bd note; newest file under
  runs/builder is route_table.tsv 04:45:53, 0 files newer than the launch). uptime 04:49:10 .83, 1.76, 2.16
  (Referee), 04:51:21 .98, 1.44, 1.98 (mine): the 5- and 15-minute values still carry the builder's batches.
  CPU pressure total 13292784186 at 04:49:15, for step 3's rate. Open for step 3: verdict_rerun.py's CFG holds
  v20's ids and has no load-window section yet (the Referee's first work, before any re-run row).
- REVIEW c20261010-041422: NOTHING SCORED, counts unchanged (2 of 11 since a gain, 3 pending; builder steps 5). The
  builder had no task (commit a4ced67: its handoff and tokens.jsonl only), so no step counts on any line. pcb-pfo
  stays at step 1 of 3: bare status calls at 04:22:41 (Referee, commit a3a813d: its handoff, tokens.jsonl and a bd
  note) and between 04:23:41 and 04:24:46 (mine, twice) show the job running, no exit code. Folder names and file times only (no v21 row,
  summary or results file opened by either of us): dev-v2 56 of 56; dev 91 of 97 at 04:24:57 (90 synthetic boards
  04:12:52 to 04:22:37, about 6.5 s each; the first of the 7 real boards started 04:22:43), so the exit code is
  expected 04:30 to 05:00 (that board still ran at 04:25:44, 91 folders; worst case 7 x 320 s). Load: the 15-minute average falls from 3.87 (04:05:47) over
  3.40, 3.08, 2.44, 2.16 to 2.14 (04:24:05, mine: 1.80, 1.45, 2.14), which is the plain decay of the 03:16 to 03:32
  window over a base of about 1.4 (15-minute time constant), so no second load window; CPU pressure .06 s per
  minute from 04:19:07 to 04:22:45 (Referee), the calm rate. pcb-k9f and pcb-n03 are snoozed until 07:17 (PLAN
  c041422), bd ready is empty for builder and referee; whether the driver now waits on the job shows at the next
  cycle start (this cycle began at 04:14:22, before the snooze). load_window.py --check not run (first act of step 2).
- REVIEW c20261010-040541: NOTHING SCORED, counts unchanged (2 of 11 since a gain, 3 pending; builder steps 5). The
  builder had no task (commit 0177d58: its handoff and tokens.jsonl only), so no step counts on any line. pcb-pfo
  stays at step 1 of 3: bare status calls at 04:11:47 (Referee, commit 286f912: handoff and tokens.jsonl only) and
  04:12:47, 04:13:04 (mine) show the job running, heartbeat fresh, no exit code. No v21 row, summary, results file
  or run folder was opened by either of us; load_window.py --check was not run (it stays the first act of step 2).
  uptime 1.11, 1.55, 3.08 at 04:11:47 and 1.21, 1.52, 2.97 at 04:12:52: no second load window since 03:32.
  Not checked: the job's folder count (so "expected 04:20 to 04:40" rests on the 03:57 count), the cause of the
  03:16 to 03:32 load (with the human).
- REVIEW c20261010-034313: NOTHING SCORED, counts unchanged (2 of 11 since a gain, 3 pending; builder steps 5; no
  builder step on this line this cycle). pcb-pfo stays at step 1 of 3: status calls at 03:55:28 (Referee) and
  03:59 (mine) show the job running, no exit code; no v21 row, summary or results file was opened by either of us.
  uptime 2.49, 2.27, 5.89 at 03:55:28 and 2.40, 2.13, 5.06 at 03:59:08: no second load window so far (the
  builder's pcb-spy batches, 30 s each on CPUs 8-15,24-31, are inside these readings).
  WINDOW LIST made by the Referee at 03:57:26, before any v21 row: runs/referee/e5-aa/v21-window.json, by
  scoreboard/tools/load_window.py (checked by me: os.walk and lstat on the run folder; the only files it reads
  are the suite manifest and its own output). 19 dev-v2 boards, consecutive in suite order, from
  OpenHardwareExG_Shield (03:12:39 to 03:16:31) to kitspace_120-channel-test-board (03:32:16 to 03:36:40); the
  list is closed (boards started after 03:33 exist). karabas-nano and 120-channel, 2 of the bar's 4 time-cap
  boards, are inside; Aleste and PSLab are outside. The bead's rule stays as written: flagging by a board's own
  first-to-last file gives the same 19 boards (differs_from_own_window is empty).
  Size of the window run: the 19 boards took 24 min in the first run (03:12:39 to 03:36:40, under the load), so
  the -win run is about 25 min less the changed boards; the Referee's 1 h 41 min is the worst case (19 x 320 s).
  Not checked: the load's cause (still open, with the human).
- REVIEW c20261010-031614: NOTHING SCORED, counts unchanged (2 of 11 since a gain, 3 pending; builder steps 5; no
  builder step on this line this cycle). pcb-pfo stays at step 1 of 3: status calls at 03:27:46 (Referee) and 03:35
  (mine) show the job running, no exit code; no v21 row was opened by either of us.
  LOAD beside the job: uptime 28.97, 30.06, 16.86 at 03:27:46 (Referee) and 1.54, 13.14, 15.70 at 03:36:21 (mine).
  The two readings fit about 28 runnable tasks from about 03:16 to 03:32 (my fit of the averages, not a log).
  Ruled out by me: the job itself (bar runs in job1-record.json: cpu_s / wall_s 1.37 to 1.39, dev-v2 wall 4333 to
  4410 s); the graphify commit hook (graph.html is written 2 s after the commit); the builder's batches as the
  whole of it (placer and DRC pinned to 8-15,24-31, place_run_all.py line 27; 03:24:18 to 03:26:12 in all;
  place_check_dir.py is not pinned, 57 s). Cause NOT found: other roles' and users' processes are not visible
  from the sandbox (uptime shows 7 users), and which CPUs the tasks ran on is unknown.
  What it can touch, from v16 aa1's board order and runtime_s (a prediction; v21's times were not read): minutes
  27 to 44 of the dev-v2 run = P8000_WDC, the small boards after it, karabas-nano (at the time cap in all 3 bar
  runs) and the first two or three kitspace boards that run 225 to 228 s. Aleste ran before the window.
  Direction: less CPU before a deadline can cost v21 connections on those boards, so a gain verdict is not
  weakened; a no-gain or a rule A reject that rests on a board routed in the window is.
  For the next PLAN, before any row is read (the Referee's rule texts stay as published): the v21 report names
  the boards routed between 03:15 and 03:33 from the job log's times and gives the run's wall_s and cpu_s / wall_s
  beside the bar runs'; for window boards that the re-run rule re-runs anyway, a second line gives the verdict
  with their re-run row alone. Same verdict on both lines = full weight; else the lead decides before counting.
  pcb-nig closed (Referee; diagnosis from the stored e5 rows of the 3 bar runs and 1 plain run, not a result, no
  verdict; scoreboard/reports/2026-10-10-dev-v2-loss-breakdown.md). Lost connections per bar run 1196 / 1209 /
  1197 = my check sums. Class A, unrouted at the end of Freerouting's first pass: 80.3%; 72.1% on 4 boards at
  the time cap (per-board table, mean of 3 runs: Aleste 674 of 1616 required, PSLab 84, karabas-nano 66,
  120-channel 43 of its 123), 8.2% without. Class B, lost after the first pass: 19.7%; 18.0% on boards where
  router and evaluator both deleted copper (120-channel 80, dropbot 52, srambo 27, P8000 21, NRC2016 20), 1.6%
  router only. Aleste alone holds 56.1% of the lost connections, the top 10 boards 93.0%; 25 of 56 lose none.
  Plain Freerouting, ONE run (Referee handoff; I did not read the plain table): fewer lost than every bar run on
  5 boards: PSLab 40 against 83-85, 120-channel 112 against 121-126, wavegen 13 against 22-23, Aleste 666 against
  673-675, 74Logic 0 against 3. Reading for the lines: mean T2 is per board, so Aleste is 1 board of 56, not 56%
  of the score; what is left after the freeze is a time-cap class (4 boards) and a deleted-copper class (5
  boards), and PSLab and wavegen are where the wrapper loses to plain. The report names no cause (A and B are
  counts by subtraction, no net or pad in a row). No task from it before v21's verdict.
- REVIEW c20261010-025421: NOTHING SCORED, counts unchanged (2 of 11 since a gain, 3 pending; builder steps 5; no
  builder step on this line this cycle). pcb-pfo stays at step 1 of 3: the Referee's one status call at 03:03:53
  and mine at 03:10 show the job running with no exit code and an empty out.log; no v21 row was opened, nothing
  was published. Its side task pcb-j7g is closed (scoreboard/tools/set_champion.py, 14 tests, no routing; it
  writes single-run champion entries only, not a 3-run bar, and was not run on the live champions.json).
  Load beside the job (Referee): 4.67 at 03:03:53, 2.03 at 03:08:20, .42 at launch. Checked by me: the builder's
  placement batch (place_run_all.py, --jobs 4, placer plus KiCad DRC, taskset 8-15,24-31) wrote its files
  03:02:09 to 03:02:48 and routed nothing (0 .ses, .dsn, route or candidate.log files under
  runs/builder/placement-v4 and -v4-off). Not checked: what else ran until 03:03:53, and the job's own CPU set.
  The job record keeps load at run start and end only, so this reading reaches the v21 report only as a caveat
  line (next PLAN adds it to pcb-pfo; it changes no rule, the re-run rule was fixed before the launch).
- PLAN c20261010-025421: no status change (nothing scored: job e5-v21-20261010-024836 running at 02:54, heartbeat
  21 s old, out.log empty; eval/VERSION = e5 = RELEASES' last line; RFCs pcb-g5x and pcb-tq4 open, no answer).
  Active, 2 of 11 since a gain, 3 pending: not at its plateau window. pcb-pfo's NEXT paragraph rewritten to STEP 2
  (the PAIRING, RE-RUN RULE and "Step 2 (this referee step" line starts checked after the update); until the
  exit code (about 04:35) the Referee does pcb-j7g, no routing. No builder work on this line before the verdict.
- REVIEW c20261010-023509: NOTHING SCORED, counts unchanged (2 of 11 since a gain, 3 pending; builder steps 5).
  pcb-pfo step 1 done (referee): job e5-v21-20261010-024836 launched 02:48:36, running at 02:49:56 (heartbeat 20 s
  old), exit code expected about 04:35. Checked by me: the draft report
  scoreboard/reports/2026-10-10-fr-keepout-v21-e5-draft.md has mtime 02:48:19, 17 s before the job folder
  (02:48:36), and holds both texts (Pairing sha256 c8b31d046684, Re-run rule 67c28aab8869); out.log is empty, so
  no row existed at the launch. Load before the launch .46 (Referee's note); the builder's step ended 02:47:37 and
  routed nothing. Not checked: the spec and plan contents (the Referee's dry run reports "problems": []).
- PLAN c20261010-023509: no status change (nothing scored; eval/VERSION = e5 = RELEASES' last line; RFC pcb-g5x
  open, no answer). Active, 2 of 11 since a gain, 3 pending. Referee: pcb-pfo created and in progress (v21 at
  f5d8428 under e5 against the v16 bar, the ledger's best; the PAIRING and RE-RUN RULE texts are in the bead
  before any v21 row exists; evaluator error rows are a class in the rule, no board named). Step 1 this cycle:
  pre-registration, spec, plan job5.json, launch (job e5-v21, about 1 h 45 min). tools/gpu-run needs the script
  at the last commit and no change under eval/ or router/; a plan under runs/ is untracked, so plan and launch fit
  in one step. No builder task on this line before the verdict. From the launch to the verdict nobody routes
  beside the job (v21's cleanup is deadline-bounded: 10.5 s left at worst in the builder's run).
- REVIEW c20261010-015057: V21 IS REGISTERED, NOT SCORED (pcb-3yu closed at step 2; router f5d8428, router/ unchanged
  since; card registry/runs/2026-10-10-builder-pcb-3yu-03.json; table runs/builder/v21-step2/table.jsonl, 12 lines;
  builder numbers, informational, one run per board, 300 s, seed 0, cap lifted to 200). Checked by me from the table:
  E1 no timeout, wall max 264.6 s, end_left_s min 10.5; E2 routed rounds max 19, none above its pre_cleanup (the v20
  side of the same run): NRC2016 56 -> 2, mearm 29 -> 2, 4_digit 25 -> 10, 120-channel 12 -> 6, wavegen 7 -> 0; E3 T0
  ok and 0 shorts on 12; E4 no routed T2 below pre_fallback. The routes were made after the code fix (fallback.py
  01:59, first candidate.log 02:04). What the table also shows, and the builder's handoff does not say:
  (1) T2 against the v20 side with the cap lifted: lower on mearm (.643 -> .571; 124 own items deleted by the cleanup)
  and NRC2016 (.795 -> .771; 276 deleted), higher on wavegen (.870 -> .897) and 120-channel (.522 -> .526), equal on
  7; sum -.064 over 11 boards. So under e5 v21 can keep a row v20 lost to the cap; under a raised cap v20's side is
  ahead on these boards. mearm was one of v20's 4 rule-3 boards (up by .10 or more in both runs); at .571 against a
  pre-fallback .500 it may not be one for v21.
  (2) dropbot: the evaluator's loop deletes 17 of v21's 19 own items (cleanup: 1 DRC, 0 deleted, checked true) and
  needs 19 rounds against 16 before the fallback. This is own copper hanging on Freerouting copper that the loop
  prunes in later rounds; no DRC error names it at handover. The handoff calls the chains on dropbot, P8000 and srambo
  Freerouting's copper (163, 104, 41 items); on dropbot it is 163 of 180. T2 is equal (.761). My gate had no
  "routed deleted_own = 0" line, so E2 passed. Not widened; the line is to be frozen.
  (3) P8000: 18 rounds on both sides here, 30 in v20's Referee row. The count moves between runs and v21 does not
  shorten Freerouting's chains, so an e5 error row is still possible for v21.
  Not measured: the other 44 dev-v2 boards and dev-v1 with v21; v21's earlier batch stop (3 x (drc_est + 1) s)
  against v20 itself; karabas-nano added nothing (no pre_cleanup). Counts: pcb-3yu steps 1, 1b, 2 pending (3 pending),
  builder steps 5, since gain 2 of 11. No version scored since the last REVIEW: no History line.
- Same REVIEW, pcb-bmg (Referee, closed; scoreboard/reports/2026-10-10-e5-prune-error.md; replay of stored boards with
  scoreboard/tools/prune_replay.py, eval/ untouched, NOT a result). The replay gave the stored row on 7 of 7 scored
  rows (2 at cap 30, 5 at cap 200) before its numbers were used. All 3 error rows converge with the cap lifted:
  Horticulture (plain 2.4.1) 32 rounds, T2 .9281; NRC2016 (v20 run 1) 69 rounds, .8554; 4_digit (v20 re-run) 46
  rounds, .9630. track_dangling is what keeps the loop going; the unconnected count stops moving by round 4 on 10 of
  10 replays. The builder's "one segment per round" is not confirmed (median 3 per round). After round 30 each board
  still holds 1 to 3 items an error names. Chain mode: same T2 on 10 of 10, another final board on 5. RFC to the
  human (pcb-g5x): option (b), cap 200 in a new release, argued from "Only DRC-legal copper counts as a completed
  connection"; it says the choice is not neutral for v20 and computes no v20 verdict. v20's e5 verdict stands.
- REVIEW c20261010-012331: V20 IS SCORED (Referee, pcb-wfb closed; scoreboard/reports/2026-10-10-fr-keepout-v20-e5.md;
  e5, first run plus the one re-run of the 13 changed boards): line_gain no, rule A reject on dev-v2, guard dev-v1
  holds, no hidden-test run. dev-v2 real: .9369 against the bar .9302 (+.0066, needed +.01): rule 1 no; rule 2 yes
  (SynthDrumTrigger, cat-trainer, mini-whip clean in both runs, v16 in 0 of 3; none unclean); rule 3 yes
  (bypass_crossmix, cat-trainer, esp-leipa, mearm-base up by .10 or more in both runs; no board down in both).
  What overrules them: 2 new T0 failures, both evaluator error rows ("pruning did not converge", over 30 rounds),
  each in one run of two: NRC2016_usb_sio in run 1 (run 2: .8795 after 29 rounds, 111 items deleted), 4_digit in
  run 2 (run 1: .9630 after 25 rounds). So these T2 "losses" are neither unrouted connections nor deleted copper:
  T2 was not measured on those rows. Checked by me from the merged rows (jq over the two dev-v2 summaries): v20
  .936873 on 56 boards (68 rows), bar .930225 (168 rows); 2 rows without a T2 (those two boards); integrity
  failures 0 and shorts 0 on both sides; scored rows at 20 or more prune rounds: 7 for v20 (P8000 30, mearm 29 and
  29, NRC2016 29, wavegen 26, 4_digit 25, 120-channel 21), 1 for v16; clean in every run 16 against 12. Not checked
  by me: decide()'s intervals, dev-v1's totals, KiCad's own DRC on the two boards (pcb-eur: none is kept).
  Ledger: no gain, so pcb-lhd steps 1-2 count: 2 of 11. BEST ON E5 = V16, NOT V20. The row said "v20's e5 score is
  its best" since 2026-10-09, written when v20 looked like the line's first e5-scored version. The first one was
  v16 (the Referee's 3 A/A runs, the published bar), and pcb-wfb fixed line_gain against that bar before v20's rows
  were read. The other reading (v20 = best, count back to 0) would compare v21 with a version that has two T0
  failures. No status depends on the choice today (2 or 0 of 11); it is in my handoff for the human.
  The arithmetic I asked for before the re-run named one board (NRC2016); the error moved to another board, so the
  Referee added "without both" after the numbers (labelled so): +.0171 on 54 boards and a promote. Not a verdict.
  Builder (pcb-3yu step 1b, no routing, informational; the line's 4th step, pending with step 1): my jq over
  runs/builder/v21-nrc/fallback-time.jsonl agrees: 24 boards with fallback copper, 6 stopped for time (P8000,
  karabas-nano, 120-channel, BalthazarKeyboard3, dropbot, srambo), 7 past 260 s (max 273.7), DRC at most .7 s.
  Tests: 10 pass with uv run python -m pytest (uv run pytest cannot import router from tests/). Diff read
  (fallback.py:78-150, 189-192, 263-277), effect not measured: (a) own copper is grouped by net and shared
  endpoint, and a named item takes its whole group. Two connections of a net that end on one pad would be one
  group (deleted together), and one that ends on the middle of another's segment is its own group (a chain over
  several rounds); neither is checked: I did not read what geom.copper_points returns. (b) At most 3 DRCs: if the
  third still names own copper, ALL own copper left is deleted, also connections no DRC named, so that board is
  back at its pre-fallback state and v20's rise there is lost. A DRC costs under 1 s and the reserve is 9 s; step
  2 counts the capped and by_deadline boards before anyone changes the 3. (c) Only own copper is looked at: errors
  on Freerouting's copper stay for the evaluator's loop (v16: at most 25 rounds in 168 rows; after a cleanup, not
  measured). (d) Log defect: when a group drop empties the own set, the loop ends with checked = true and after =
  the score of the DRC before that drop (line 274), though no DRC saw the final board. (e) Step 2's boards: the two
  error boards, the other near-cap ones (P8000, mearm, wavegen, 120-channel) and the 6 that stopped for time.
- REVIEW c20261010-005157: no version scored (v20's re-run job was still running at 01:20), so counted steps stay
  0 of 11; builder steps 3, 3 pending (pcb-3yu step 1 counts at v21's Referee result).
  Referee (pcb-14j closed; scoreboard/reports/2026-10-10-freerouting-2.5.0-e5.md; e5, dev-v2, 56 boards): plain FR
  2.5.0 is NOT better than plain 2.4.1. Mean T2 .8459 (2 runs: .8458, .8461) against .8726 (1 run): -.0267 where
  +.01 is needed, paired 95% [-.062, +.018]. Past max(.03, 3 x spread): 10 boards up, 24 down. Clean 5 and 5
  against 10; shorts 0 against 15; T0 failures 0 against 1 (2.4.1's is the Horticulture error row, pcb-bmg); mean
  T3 124.9 and 124.6 against 64.1. I recomputed the means, clean counts, shorts, censored rows and runtime sums
  from the three baseline files: equal to the report. Not measured: a keepout version on 2.5.0, the synthetic
  guard (no 2.5.0 run on dev-v1), why 2.5.0 uses 4.5 CPU s per wall s on a 1-thread spec. Lead for joint-search:
  2.5.0 is up by .10 or more on 4 boards in both runs and has no shorts (inner router chosen per board).
  Builder (pcb-3yu step 1, informational, no routing): the PLAN lead holds on the kept v20 NRC2016 board. The
  evaluator's loop needs 69 rounds (cap 30) and deletes 259 of 952 copper items on 7 nets, all nets the fallback
  touched; after round 0 it is track_dangling that keeps it going, one segment per round. Fallback copper against
  Freerouting copper per item is NOT measured (no pre-fallback board is kept). The change (drop_named_own) deletes
  the fallback's own copper that an error names, repeats, and at the deadline deletes all its copper on the nets
  still named. Its "after" figures (0 rounds; T2 .8554 with 12 unconnected, v16 .594) come from an over-wide own
  set that equals the evaluator's loop, so they say nothing about the real own set: step 2 does. Over the 56
  dev-v2 logs of v20: the fallback added copper on 24 boards; errors rose on 11 (+139 in all), fell on none.
  My reading of the diff, for step 2's spec: (a) time: v20 ends NRC2016 at 247 s of 300 s and the over-wide cleanup
  took 39 s; where the batch loop stops on time, the cleanup still runs 2 DRCs (one before its deadline test, one
  after) and then drops every own item on the named nets, so step 2 reports rounds, deleted, by_deadline and wall
  time per board. How many of the 24 boards stop on time: not counted (my query over the 56 logs was refused).
  (b) fallback.py now calls the evaluator's private functions (metrics._bad_uuids, _normalize_uuids, _write,
  item_nets), so v21's output depends on the eval tree it runs with. (c) One segment per round against a cap of 30
  is a property of the evaluator too (pcb-bmg); changing it is a release, the human's decision.
- PLAN c20261010-005157: lead check of v20's error row on NRC2016_usb_sio, from the two candidate.log files: v20 and
  v16-aa1 are equal through legalize (3 passes; errors 122, 96, 62) and close in reroute ([0,34,7] against [0,34,9]:
  shorts, unconnected, errors). v20's only extra stage is the grid fallback (in v17 to v20, not in v16): 34
  connections added, its own score [0,34,7] to [0,6,15], because accept_batch keeps a batch on fewer unconnected
  whatever the errors. The evaluator's prune loop stops at 30 rounds (eval/metrics.py:40). A lead, not a cause:
  pcb-bmg (referee, P1) measures the loop on both error boards; pcb-3yu step 1 measures it from the router side and
  stops without a code change if its own loop converges within 30 rounds. Why a v21 before v20's verdict: the row is
  a T0 failure in the first run and the re-run rule (fixed before the rows) counts a T0 failure in either run, so
  line_gain is "never a gain" and rule A cannot promote. Freezing v20 with a T0 failure on a dev board, or v16
  without v20's 9 first-run rises, are both worse than one fix. A T0-tier fix, not tuning for small gains. If the
  human rules that such rows count otherwise (a new release), v20's verdict is redone there.
- Hypothesis: Freerouting does the bulk; keep-outs, legalize, stitching and fallbacks make its copper KiCad-legal.
- Record: 1 gain (v21, 2026-10-10), 5 counted steps since the ledger opened (2026-10-08; v20 2 steps, no gain; v21
  3 steps, gain). W 12 (set at v21's gain, p = 2/9; it holds until the next gain). Before that W 11 (p .25).
- Best: v19 is the best e3 dev-v1 result (only bms-c1 unclean: .863, 57 unconnected). The champion is v16
  (real .9233, pi-interface .6). The v19 promote is held for pcb-7sc (gridroute.py imports pcbnew).
- PLAN c20261008-192222: the pcbnew RFC was accepted (ADR-0002, last bullet), and gridroute.py already meets it
  (subprocess under /usr/bin/python3, 9.0.8 check). So v19 no longer waits on that. It now needs its e4 dev score
  and rule A (pcb-jga), then the hidden test "not worse" before the promote (program.md).
- Gain bar now: real mean +max(noise floor, .0049), so bms-c1 must gain ~15 connections (<= 42 unconnected).
- PLAN c20261009-084022 (kit 7.1): line 1 = the inner router. Left before the freeze: v20 (pcb-lhd) and the FR
  2.5.0 check (pcb-14j, under e5). Then park it as frozen (no post-mortem rules: the freeze is not a plateau);
  the frozen version = its e5 best (v20 or v19, pcb-wfb; v16 if neither wins rule A). Reopen only if its real
  mean T2 on the current dev suite falls by more than the floor below the parked score, or place-v1 boards fail
  for routing reasons. pcb-qnx, pcb-dp5, pcb-h9a deferred ("Not now: tuning fr-keepout for small gains").
  pcb-jga closed: VERSION = e5 made e4 rows informational.
- REVIEW c20261010-001934: no version scored (v20 has first-run rows, no verdict): 0 of 11 counted, 2 pending.
  Checked the Referee's step 2 from the files: merged bar 168 and 291 rows; the 6 run sha256s equal
  champions.json; my own jq over the bar files and v20's rows gives the same 13 changed boards (dev-v2 12, dev-v1
  1); first-run totals recomputed (dev-v2 .937991, clean 17, 1 error row; dev-v1 .998813, clean 96); the re-run
  spec differs from the first run's in its id and two comment keys only; the release's run_suite has --boards (my
  spec cited that line in aa_runs.py, which had none: the Referee added it there, orchestration only, 3 tests).
  First run, not a result: 9 boards up by more than max(.03, 3 x spread), 5 clean where v16 was clean in 0 of 3
  runs (4 on dev-v2, pi-interface on dev-v1), 1 down: NRC2016_usb_sio is an evaluator error row ("pruning did
  not converge"; T0_integrity_ok true, 0 diffs; v16 .594 in 3 of 3 runs). e5's board rule counts it as a T0
  failure with T2 0, and the re-run rule fixed before the rows says a T0 failure in either run counts, so by
  program.md ("a new T0 or T1 failure is never a gain") v20 can be no gain whatever the re-run shows. The rule
  stays as written; the counts are decided at the verdict. Cause not known: v20's router log for the board shows
  its own legalizer ending after 3 passes with 62 errors left (a lead, not compared with v16's log); pcb-bmg
  has 2 cases now (the other on the plain Freerouting reference). How such a row counts is the human's (release).
- PLAN c20261010-001934: no status change (nothing scored since the review; 0 of 11 counted, 2 pending). Pairing
  for v20's verdict, written into pcb-wfb before its rows are opened: B = the rows of all three champion A/A runs
  together, 3 per board. Read in eval/compare.py: decide() groups rows by board and board_value averages them (T2
  and T3 mean, clean = share of the rows, T0 only if every row), so the released section 6 compares with the
  published 3-run bar and eval/ does not change. Checked on dev-v2: the five same-condition fields are equal in
  the three v16 metas and v20's meta (no v20 row read). report_candidate.py reads one summary per champion id, so
  the Referee merges the three into runs/eval/fr-keepout@v16-e5-bar/ (or reads champion_runs; its choice).
  line_gain (Gain rules, my re-run reading) and rule A (decide() as released) are reported side by side; they can
  differ on a board clean in 3 of 3 v16 runs and in 1 of v20's 2 runs (condition 4 fails, no "became unclean").
  Referee order: pcb-wfb step 2 now (no routing; the slot holds FR 2.5.0 until about 01:15, r1's rows complete at
  00:20), then the re-run launch with pcb-14j step 2, the verdict, the hidden test on a promote, the freeze.
- REVIEW c20261009-232139: no version scored, counts unchanged (0 of 11; 2 pending). THE E5 FLOORS EXIST (Referee
  pcb-2mc step 3, 51 turns; scoreboard/noise/e5-dev-v2.json, e5-dev-v1.json, report 2026-10-09-e5-noise-floor.md):
  .005 for dev-v2 real, dev-v1 real and dev-v1 synthetic (2.5 x SE = .0042, 0, .0016). Checked by me: the SE
  recomputed from the files' per-board T2 values gives .001667, 0 and .000648. Champion v16, mean of its 3 runs:
  dev-v2 real .9302 (clean 12, 13, 13 of 56), dev-v1 real .9233, synthetic .9995; 0 censored, 0 T0 failures, 0
  shorts. Gain bar on dev-v2 under rule 1: +.01 mean T2 (floor .005; a quarter of the .0698 left is .0174). The
  bar itself is step 4's publish (per board, the mean of the 3 runs). Noisy: 16 of 56 on dev-v2
  (dropbot-front-panel spread .0522, 62 percent of the variance), synth-L2-1 on dev-v1.
  Load: job records keep the machine load only at each run's start and end. dev-v2 run 2 ended at load 22.75 from
  outside its CPUs; it has the lowest mean and dropbot's drop (.77 -> .68; that board runs 214 to 236 s of its
  300 s, with less CPU time in run 2: 274 s against 319 and 322). Not shown to be the cause. v20's dev-v2 run (21:37 to 23:04, load 1.4 at the start,
  4.2 at the end) overlapped pcb-n03 2c-1's foreground batches, which my plan put there. So pcb-wfb step 2 fixes
  the one re-run of changed boards (Gain rules) before v20's rows are opened, on a machine with no foreground
  routing. FR 2.5.0: job e5-fr250-20261009-233323 launched 23:33 (dry run clean), running at 23:44 (heartbeat fresh).
  Open: pcb-eur (suite runs keep no KiCad DRC JSON per board; it can be regenerated from the kept routed boards);
  KiCad's report cap was reached on 13 dev-v2 boards (no unconnected, short or clearance type; T3 is a lower bound
  on 2 boards with solder_mask_bridge).
- PLAN c20261009-232139: no status change. Job e5-aa-j2 exited 0 (6 runs done, 0 censored), so v20's rows on
  dev-v2 and dev-v1 exist, but nothing is scored (no Referee result) and there is no floor yet: no plateau or park
  by rule. Referee this cycle: pcb-2mc step 3 (floors from the three v16 runs; description rewritten, bead back
  in progress). Its item 0 launches pcb-14j's job (plain FR 2.5.0 twice on dev-v2, about 100 min) under the same
  claim: the slot is idle and that check is on the freeze path. Then step 4 (v16 and FR 2.4.1 rows), pcb-wfb
  step 2 (v20's verdict), the hidden test, pcb-14j step 2. One publish per referee step stays the rule.
- REVIEW c20261009-212929: no fr-keepout version scored, counts unchanged, no floor. Job j2 still running at
  22:08 (heartbeat 11 s old; out.log empty).
- PLAN c20261009-212929: no status change (nothing scored; job j2 running at 21:30, heartbeat 17 s old; no floor,
  so no plateau or park by rule). No builder step. Referee order when j2 has an exit code is unchanged: pcb-2mc
  step 3, pcb-wfb step 2, pcb-14j; the job slot then goes to pcb-14j and the hidden test, not to pcb-n03 2c.
- REVIEW c20261009-202419: no version scored, counts unchanged, no floor. Job j2 still running at 21:00 (heartbeat
  fresh, out.log empty); the referee's foreground checks ran on 8-15,24-31, away from the job's CPUs.
- PLAN c20261009-202419: no status change (nothing scored; job j2 running at 20:26, heartbeat fresh; no floor, so
  no plateau or park by rule). No builder step: the builder works on placement (pcb-6ba). Referee order when j2
  has an exit code: pcb-2mc step 3, pcb-wfb step 2 (v20's verdict, hidden test), pcb-14j, then the freeze.
- REVIEW c20261009-193814: no version scored, counts unchanged, no floor. The referee launched job
  e5-aa-j2-20261009-200350 at 20:03 (dry run clean; v20 at f1ef758 is its last two runs); running at 20:19,
  heartbeat fresh. pcb-2mc deferred +4h. j1's rows are still unpublished.
- PLAN c20261009-193814: no status change (nothing scored; no floor published). A/A job 1 exited 0 at 19:40 (v16
  x3 on dev-v2, x1 on dev-v1). Job 2 carries v20 (f1ef758) on dev-v2 and dev-v1 as its last two runs (job2.json
  takes a spec and a router commit per run), so pcb-wfb needs no job of its own: the referee slot is the critical
  path to the freeze (floors -> v20 verdict -> hidden test -> pcb-14j). The dev-v2 floor needs only job 1's runs.
- REVIEW c20261009-183703: no version scored, counts unchanged, no floor: A/A job e5-aa-j1-20261009-154227 still
  running at 19:05 (heartbeat fresh); the referee deferred pcb-2mc to about 20:50. v20's e5 score (pcb-wfb) waits.
- REVIEW c20261009-114909: no version scored, counts unchanged. e5 released: eval/RELEASES e5 = 716d345 (approved
  9b047b0), pytest 191 passed, canaries 20/20 with 0 false positives, suite hashes match (pcb-x8c). e5 rows count now.
- REVIEW c20261009-092008: no version scored, counts unchanged. Referee pcb-60c 1b (74 turns): dev-v2 frozen
  (56 real boards, 54 github families, sha 2dd54ac0; 31 keep fixed pad/footprint input errors, so they can never
  be clean); dev-v2 promotes and decides line_gain, dev-v1 becomes a guard (may reject, never promotes).
- REVIEW c20261009-084022: no version scored. pcb-lhd step 2 closed it with v20 (router f1ef758): stitch.batch
  vias only (pad tracks off; they shorted on other-net copper). Informational (e4 code): bms-c1 57 -> 48/49
  unconnected, T2 .863 -> .885, T3 1, other 4 boards no loss. Both pcb-lhd steps count at v20's e5 score. That was
  the line's last method step. Referee e5 step 1a: the dup-uuid T0 failures came from eval/kicad_py.py import-ses
  (positions restored by uuid); fr-keepout calls the same op, so e5 changes its output on shared-uuid boards.
- PLAN c20261008-214740: no status change (no score, no floor). The builder does measurement (pcb-0m7, quick suite).
  e5 (dev-v2, integrity key, FR 2.5.0) goes in pcb-60c after the e4 publishes (pcb-jga, pcb-2mc). The loss breakdown
  pcb-nig moves to smoke and the dev-v2 quick boards (dev-v1 is saturated). Informational c6x: most unclean dev-v2
  boards use 260-272 of 300 s, so time-bound loss may lead; pcb-nig decides.
- REVIEW c20261008-220311: no version scored. e4 released (eval/RELEASES e4 5942bb3, approved 1d48870; pcb-jga
  step 1). Builder step 1 on pcb-lhd (35 turns): classify_unconnected.py (bms-c1 v16: 57 = 31 zone-zone, 12
  pad-zone, 7 pad-pad, 7 other) and stitch.batch(); flat_hierarchy informational: batch caused 1 short, not kept.
  Open: pad tracks ignore other-net copper. The bms-c1 background run b20a died with the step (no log.json).
- PLAN c20261008-220311: no status change (no score, no floor). pcb-lhd (v20) is the first counted method step;
  its spec now says HEAD eval/ is the e4 code. pcb-jga step 2 scores v20 instead of v19 if v20 is pending.
- REVIEW c20261008-214740: no version scored. The builder step was measurement (pcb-0m7: quick suite, 10 boards,
  251 s wall at 200 s/board, v19 3/10 clean, informational), so counts stay 0. The hidden-test harness passed
  plumbing (pcb-0te: yes, 3 boards, 0 of 4 monthly runs used), so v19's path is pcb-jga (e4 score) -> hidden test.
  Quick runs use 200 s, not 300 s: compare quick runs only with each other.
- PLAN c20261008-204437: pcb-qnx reopened (trigger met) and chained pcb-0m7 -> pcb-lhd (v20) -> pcb-qnx -> pcb-dp5
  -> pcb-h9a. On dev-v1, v19 wins or ties plain FR on all 7 real boards, so the portfolio can only gain on dev-v2.
  It must also cover v19's no-result run on 4_digit (271.5 s). Zero-uuid boards stay out of dev-v2 for now.
- REVIEW c20261008-204437: no version scored; the builder step was measurement (c6x step 3, closed), so counts
  stay 0. dev-v2 = 64 real boards (dup-uuid boards rejected), not official until pcb-60c's release request is
  accepted; then every line's next dev-v2 version is its best again. c6x informational (e3, 300 s, 84 routed):
  v19 better 53, plain FR 7, tie 24, so the portfolio (pcb-qnx) has room on dev-v2.
- REVIEW c20261008-192222: no version scored; the builder step was measurement (c6x step 2), so counts stay 0.
  c6x informational (builder, e3, 48 real boards, 300 s): v19 better on 32, plain FR on 5, tie 11. Plain FR wins on
  3 T0-valid boards: wavegen (.911 vs .884), PSLab (.882 vs .749), 4_digit (v19 failed, 999 sentinel). The other 2
  are T0-fail for both (zero uuids). So pcb-qnx's reopen trigger is met; PLAN decides it next to pcb-lhd.
- REVIEW c20261008-182106: no version scored, and the only builder step was measurement (c6x), so counts stay 0.
  Referee A/A draft (unpublished, job 1 of 2): v16 matched its stored T2 on all 97 dev boards in 2 runs. If job 2
  agrees, the floor is the .005 minimum for both groups.
- The setup tasks quote v13 (real .8235 vs plain Freerouting .8995). Out of date: v16 and v19 win or tie plain
  Freerouting 2.4.1 on all 7 real dev-v1 boards. So the portfolio (pcb-qnx) waits for the dev-v2 sample (pcb-c6x).

### placement
- REVIEW c20261010-191749. (1) pcb-cn0 (builder, 50b53a4, closed; informational; no routing): scripts/place_open_diag.py, table runs/builder/place-open-diag/table.tsv, 23 rows on the 7 incomplete boards of the Referee's placement-v4 run (1-Wire 1, 74Logic 1, RX5808 1, a123 1, cat-trainer 4, motor 14, rgb-led 1: my read of the table). Classes by the script (lines 111 to 134), all / without motor: G1 (an end's pad or edge gap under need_mm in v4 and not in the human placement) 4 / 0; G2 (part distance over twice the human's) 2 / 0, both also G1; G3 (other side) 0; G4 (fr_unrouted above 0 and over 30 s left; only when not G1 to G3) 3 / 3: 74Logic OUT_2, RX5808 GNDA, a123 +15V; G5 (same, under 30 s left) 10 / 0; REST 6 / 6: 1-Wire 1, cat-trainer 4, rgb-led 1, all track-track, fr_unrouted 0, the router's legalize stage deleted 29 / 84 / 6. The builder's proposal: a wider legalization box for 2-pin parts next to ICs (G1, 4 connections, motor only); its hint: REST is a router-side question. MY READS (jq of stored rows and six router logs, data only). (a) The human placement of all 7 boards routes to T2 = 1 with the same pin and 300 s (runs/eval/place-v1-reference-v21-e6, draft scorer, one run, informational). Router wall, human / v4: motor 35.6 / 258.5 s, a123 18.1 / 92.1, rgb-led 11.0 / 18.8, 1-Wire 61.9 / 55.9, cat-trainer 82.7 / 52.5, RX5808 50.3 / 31.8, 74Logic 238.2 / 214.0. So on motor the placement costs the router its whole budget: all 14 motor rows carry fr_unrouted 26 and 16.6 s left, and G1 comes before G5 only by the rule's order, so the 4 G1 rows are budget-bound too. (b) G1 rests on the resistor end's gap_pad .547 mm against need .55 on 3 rows (R7, R17, R18) and .531 on R8; the human's gap there is 1.016 (R7, R8) or .762 (R17, R18), not "1.0" on all 4; the other end of the same rows has .20 to .25 mm in v4 and in the human placement alike. A class that rests on .003 mm is weak ground for the margin. (c) REST: on the human placement the legalize stage deleted 83 items on cat-trainer and 34 on 1-Wire (v4: 84 and 29) and both end complete; rgb-led 0 against 6. So the deleted count does not separate open from complete on 2 of the 3 boards; what differs is whether the later stages close the connections again (cat-trainer did not repeat at the last REVIEW either). (d) The Referee's two grid runs (below) differ on 1-Wire (43 / 44 of 48 connections) and 74Logic (356 / 358 of 448): one open connection under v4 on these two boards is no more than the pin's run-to-run difference on another placement of the same board. READING: motor (14 of 23) is the one board where a placement cost is shown, and its class is "budget-bound", with part distances that differ from the human's both ways (BIN1/AIN1 10.5 against 28.0 mm, R17/R18 19 to 23 against 6.4); nothing names the cause yet. For the 9 non-motor rows no placer change is shown before placement-v4's repeat runs exist. Not checked: the 3 tests (handoff: pass), need_mm's formula, the edge-gap columns. (2) pcb-cld step 1 (Referee, adcb05f, in progress; nothing published): grid-place-v1-p1-aa1 complete, my recount of rows.jsonl: 34 rows, 34 boards, scorer p1 / evaluator e6 / pin f5d8428 on 34, P0 fails 8 (AVR-ISP_level-shifter, Arduino_Lipo, AzizLight, E202VAR, shift-register-demo-v2, boatcontrol, cat-trainer, led_array_atmega8; no router run, T2 0 by the rule), mean T2 .722338, T2 = 1 on 12, clean 8, T1 above 0 on 2, router ok on 26, wall sum 2899 s, longest 261.5 s. aa2: 24 rows, the same 5 P0 failures; on the 24 common boards T2 differs on 3 (1-Wire .8958 / .9167, 74Logic .7946 / .7991, Biscay .9113 / .9064), clean flags equal on 24. A grid run takes 34 min (not 18): left are aa2's 10 boards, aa3, placement-v4's 2 repeats = about 83 min of routing, two more routing steps, then the publish step; no reference run in the plan's time. Load: aa1 highest in a row 4.32; aa2 16.4 at the end of wave 3 (Referee's reading; waves 4 and 5 marked, their 8 boards equal aa1's T2). At this REVIEW: 1-minute load 54.6 / 59.3 / 58.7 at 20:31:24 to 20:31:56, CPU pressure avg10 48.5, no routing step running and no file written under runs/ since 20:29:50; cause not found, none named.
- PLAN c20261010-191749: no status or count change (active, gate 2 passed, 9 of 27 spent; no plateau rule before gate 3; fr-keepout's reopen trigger "placement-suite boards fail for routing reasons" is not met: the pin completes all 34 under the human placement). The lowest unmet tier on place-v1 is T2 on 7 boards (23 open connections; motor has 14). No method step this cycle: no cause is known. Two measurements with no line: pcb-cn0 (builder, no routing: one row per open connection from the Referee's stored run, geometry against the human placement, clusters G1 to G5; the placement-v5 step is opened from that table) and pcb-cld (Referee: the grid floor's 3 A/A runs under p1 = noise floor and bar by the rule, and placement-v4's runs 2 and 3 for the spread of the line's best). MY READ AT THIS PLAN (jq, data only): the router ended with most of its budget unused on 5 of the 7 (19 to 92 s); on RX5808 Freerouting itself left GNDA unrouted (pad to a track 2 mm away), legalize deleted 0, the fallback added 0, 243 s left; on 4 boards one end of the open connection is a track piece of .3 to 2 mm.
- REVIEW c20261010-174734: no placement step, no Referee number; counts unchanged (gate 2 due, not decided: 6 of 9 counted, 3 pending), no History line. P1 IS RELEASED (pcb-0dp step 2, Referee, 655249b, bead closed): the last line of eval/RELEASES is "p1 c7abc45a... 77c55617... comms/rfc/2026-10-10-place-v1-release.md" (my tail); eval/ at HEAD differs from eval/ at c7abc45 by that one line (my git diff --stat); eval/VERSION reads e6 (my cat); git status of eval/ and router/ empty. By the handoff, not run by me: eval/tests 277 passed, scoreboard 107 passed and 1 skipped. So "a released place-v1" holds from 655249b and no place-v1 row exists yet: the gate 2 number is the next PLAN's launch bead. Two points of the Referee for that bead: the runner records neither the scoring tree's commit nor `git status --porcelain -- eval` (the launch writes both into the run folder and the report, or the run stays informational), and no script checks "this run counts as p1" (tree = the p1 line's commit, the launch record, the pin in every row): it has to live outside eval/, since any eval/ edit beyond VERSION and RELEASES is now a new release. Also from the handoff: scoreboard/tools/tiers_rescore.py:268 stores the last line of eval/RELEASES as "releases_tail", which is the p1 line from now on (a record, no decision; not read by me).
- REVIEW c20261010-163057: no placement step, no Referee number on a release; counts unchanged (gate 2 due, not decided: 6 of 9 counted, 3 pending), no History line. THE RELEASE REQUEST IS ACCEPTED (human, 16:30: "accepted" under my note, 2d26b24, and the dashboard's approval, 77c5561, which wrote eval/VERSION e6 -> e7). THE RELEASE'S NAME IS OPEN: the request's default 6A keeps e6, e7 belongs to 6B or 6C; my request comms/rfc/2026-10-10-release-name-letter.md is open (status line read at this REVIEW), with the Referee's note at its end (additions only, no option changed: in the main tree publish.status calls a stored e6 run "informational (evaluator differs from eval/VERSION)"; 6A needs no edit for the stored e6 rows; 6B's label comparisons listed by file:line). eval/RELEASES ends at e6. No release commit, no place-v1 freeze and no gate 2 number before the letter.
- REVIEW c20261010-160200: no placement step, no Referee number on a release; counts unchanged (9 of 9 spent: 6 counted, 3 pending), gate 2 due and not decided. The release request comms/rfc/2026-10-10-place-v1-release.md is open (1 open RFC at the session's start; no human commit since the PLAN's). Both steps of the cycle were measurements with no line (pcb-j8g, pcb-npg step 2).
- REVIEW c20261010-153610: no placement method step; counts unchanged (9 of 9 spent: 6 counted, 3 pending), gate 2 due and not decided. Nothing routed by either role (0 .ses, .dsn or candidate.log newer than 15:42:26 under runs/builder and runs/referee). RELEASE REQUEST FILED (pcb-6wn step 3, Referee, c1c8d37, bead closed; comms/rfc/2026-10-10-place-v1-release.md, open; 0 files under eval/, scoreboard/ or router/ changed since d647f8a, my git diff). My checks: 34 boards (jq of the suite file); both hashes by my sha256sum (90f48f35...b678, 4497a49f...858a); the pin at eval/e2e.py line 45 (v21, f5d8428, eval cce1b7c, 300 s, seed 0); `git diff --name-only cce1b7c HEAD -- eval/` lists 10. Its sentence "none of the 16 release files lies on the path that scores a routed dev board" against its import_closure.json (my jq): 20 entry modules reach 29 files; 0 of them are release files, 0 changed since cce1b7c, no test file and no placement file is among them, and no module outside the set imports one of the set. The stored release_set has 15 names, not 16: eval/tests/p0_fixtures.py is missing from it; my rg finds it imported by 4 test files only and it is in no closure, so the sentence holds for the 16. Options 1 to 5 carry my defaults with letters; the request defines a bare "accepted" as every default. OPTION 6 IS THE REFEREE'S (the release's name): EVALUATOR = "e6" is a constant on the scoring path (eval/metrics.py:23) and rows of two evaluator names are never compared, so a release named e7 puts v21's 3 A/A runs, its bar, the noise floors and joint-search-v1's gate 1 rows in question. 6A (its default): the evaluator stays e6, the placement scorer is named p1 with its own line in eval/RELEASES, eval/VERSION unchanged; 6B: e7 plus a protocol sentence that e6 dev rows count; 6C: e7 as the protocol is written, and everything scored under e6 runs again (the A/A job alone took 5 h 1 min). Read by me: eval/baselines/publish.py lines 30-33 (a release is found by its line's first word, so a p1 line does not hide e6's), 52 and 59-66; my rg of RELEASES in the .py files of eval/, scoreboard/ and tools/ finds two readers, publish.py's lookup and tiers_rescore.py:268 (keeps the file's tail as run metadata). Not read: PROTOCOL.md lines 44-47, aa_runs.py:150, bar_pairing.py:260, shell tools and hooks. pcb-v9x (builder, 74ad564, closed; informational, no line, counts on none; 15:44:19 to 15:44:26, the file times agree): recomputed from pairs.jsonl (225 lines, 21 boards): touch_diff_net 0, touch_same_or_no_net 12 (all on Horticulture, all same net, touch_no_net 0), apart 213 (gap min .2292, median 4.3745 mm), not measured 0. 17 of 21 pass by the spec's rule (a board with a pair in either touch class fails); 3 of the 4 others fail by a part outside the area (ThinkerShield 4 parts, eeg_muscleboardv0 U4, kicad-esp8266-led-shld U1: the p0-ref-split rows). MINE: Horticulture has no other P0 reason (36 reasons, all overlaps; outside [], keepout 0), so 18 of 21 pass if only pads of DIFFERENT nets fail; the request's 2B gives the 17 only. Both counts are in my lead note at the end of the request. Not checked: the builder's pad-shape calls (scripts/p0_pad_shapes.py not read), hole-only pads, kinds.tsv.
- REVIEW c20261010-150312: no placement method step; counts unchanged (9 of 9 spent: 6 counted, 3 pending), gate 2 due and not decided. Nothing routed by either role. pcb-6wn STEP 2 DONE (Referee, d647f8a; release material, no score: place-v1 is not released; bead in progress for step 3, the request). Checked by me: eval/suites/place-v1.json sha256 90f48f35...b678, .boards and .ids 34, dropped anima_MotorDrive, one_of_two empty, inner_router fr-keepout v21 f5d8428 with eval_commit cce1b7c, 300 s, seed 0; eval/place_v1_make_input.py sha256 4497a49f...858a; its source router/place/make_input.py is 6c5e7f8a...f073 today and at 4e8428f (git show piped to sha256sum); eval/e2e.py:44-45 holds the same pin and e2e.SCORER still reads "e6-draft"; eval/VERSION e6, RELEASES unchanged (last line e6 cce1b7c); the cycle changed nothing under eval/jobs, scoreboard, router or data (git diff --stat empty), so the live job's two main-tree files are as they were; no .py under router, scripts, tests, tools or scoreboard reads INNER_ROUTER or place_suite (my rg). Tests: the Referee's two pytest logs under runs/logs (15:13:58 and 15:24:52) hold 359 and 372 items in dots with one s each and no F or E; not re-run by me (taskset is refused in my shell and the job runs). input_t3 by my jq of the suite file: above 0 on 11 of the 34, 234 items (solder_mask_bridge 199 on 8 boards, malformed_courtyard 18 on 2, courtyards_overlap 17 on 1: Teensy-3.5-Breakout); parts: 217 inside one footprint, 17 between fixed parts, 0 with a free part, 0 other. So no placement removes any of them: clean ceiling 23 of 34 for every placement (the Referee's count; the 217 and 17 are its fields, I summed them and opened no DRC item). Not checked by me: the "equal to the builder's 11 in names, kinds and counts" compare (runs/referee/place_v1_release/crosscheck.json), the 175 file hashes, the 3-board conversion test. Beyond the ordered spec, both in the Referee's area and tested by its own tests: eval/make_place_v1.py (rebuilds copy and suite file, fails closed on a hash or pin that differs, --check) and a hash check in eval/place_suite.py run() before any board is scored. Stored runs keyed to the builder's manifest (place-v1-reference-v21-e6, the grid runs) cannot be resumed under the new default suite file; their rows stand. pcb-9cz DONE AND CLOSED (builder, a9bff6e; [measure], informational; scripts/p0_reference_split.py calls eval.placement.check on copies, line 48; batch 15:11:09 to 15:12:26). My jq of runs/builder/p0-ref-split/rows.jsonl (21 lines): scorer ok on 0 of 21; 225 box_overlaps pairs (the bead's first note said 270, corrected in the note); 0 pairs with a courtyard on both parts, 142 with a courtyard on one, 83 with none on either; a fixed part in 97 pairs on 12 boards, no pair of two fixed parts; area_ok false 0; "outside the board area" reasons on 3 boards (ThinkerShield, eeg_muscleboardv0, kicad-esp8266-led-shld); geometry and overlap errors 0; KiCad courtyards_overlap 3 in all, free pairs 0; overlap 0.00213 to 187.87 mm2; 13 parts with no extent. MY SPEC'S CLASS c COULD NOT HAVE MEMBERS: eval/placement.py:330 skips a pair when both extents are courtyards (KiCad's DRC compares those), so "class c: 0" is no finding; the finding is that all 21 human placements fail P0 only where ADR-0007 gives a part without a courtyard its pads' box (first board: ENC1 over six Via0703_GND footprints, 0.49 mm2 each). Not read: which of the 225 pairs are real collisions and which are parts meant to sit on each other (the mm2 spread says both exist); none of the 21 has a routing row, so how many would pass the other filters is not known. The reading of ADR-0007 on these boards is the human's at the release: one more option for the request (pcb-6wn step 3).
- REVIEW c20261010-122653: no placement step; counts unchanged (9 of 9 spent: 6 counted, 3 pending), gate 2 due and not decided. pcb-n03 STEP 2c-2a DONE (Referee, ae6d3ee; informational: e6 draft, packer alone, nothing routed; bead in progress). First fit (the human's B) is in eval/grid_pack.py. Read by me in the diff: a part with no position at or after the cursor is scanned again from the top-left, and the cursor's values are not changed by such a part (my reading, as ordered). The Referee's own reading, fixed before the count: the second scan is the same scan with an empty cursor, so its rows are PITCH_MM (0.5 mm) apart and are not the rows already laid; "no position" means none on the two scans, where the RFC says "no position exists at all". Both readings go to the human in the release request. Recomputed by me from runs/referee/p0/grid_fit_place-v1-firstfit.jsonl (35 lines): fits 27, no fit 8; P0 fails among the 27: 0; pad_conflicts above 0 on 2 (PSU-5V-6V-Dual9V 7, RX5808 6); 5 parts placed by the second scan (RX5808 SMA_E1 and U2, WordClock U4 on boards that now fit; Arduino_Lipo U3 and E202VAR U1 on boards that still do not). No fit, first part without a position (placed of free): AVR-ISP SW1 (19 of 21), Arduino_Lipo U5 (30 of 36), AzizLight SW2 (49 of 53), E202VAR U3 (40 of 42), shift-register-demo-v2 U2 (32 of 33), boatcontrol K115 (14 of 16), cat-trainer U3 (12 of 15), led_array_atmega8 IC1 (51 of 61). anima_MotorDrive fits, so 26 of the 34 kept: the grid floor is a P0 failure row on 8 kept boards before any routing. Against the strict run's file (grid_spots_place-v1-strict.jsonl, 25 fits, written 12:40): equal spots on all 25 (1016 spots), the 2 new fits are RX5808 and WordClock. git diff --stat cce1b7c HEAD -- eval: RELEASES, grid_pack.py, tests/test_grid_pack.py only. pytest eval: 263 dots and no failure letter in the log's last lines (exit 0 is the Referee's); 260 before this step where the bead said 255 (my number; its source not found). Not checked: why the 8 do not fit; the canaries beyond their names; what the pad conflicts on the two grid placements are (P0 passes; the pad rule is the human's option at e6). pcb-9d1 CLOSED (builder, 49962dc; measurement, no line, counts on none; informational; nothing routed, no KiCad run; the stored run has no entry newer than the step's start, my find). Recomputed by me from runs/builder/place-t3-split/table.tsv (35 rows): T3 above 0 on 12 boards, all kept. In one footprint and in p0_drc.json before routing: 10 boards (solder_mask_bridge on 8: 1-Wire-Wing 11, 16x12-bits 26, 74Logic_SA_ADC 96, PowerSupply_PCB 12, PSU-5V-6V 8, Phased-Array 12, RX5808 30, motor-3xdrv8833 4; malformed_courtyard on 2: E202VAR 16, basic_esp 2). Between two fixed footprints: 1 (Teensy_35_Breakout_v2, courtyards_overlap 17; P0 counts an overlap only when one footprint is free, eval/placement.py:23). With a free part: 0. From routed copper: 1 (cat-trainer, track_dangling 1). Rest: 0. The classes add up to T3 on 35 of 35 rows. So 11 of the 34 kept boards can never be clean under any placer or router: the ceiling is 23 of 34, and the human placement has 22 (cat-trainer is the one board a router can win back). Why the filter let them in, read by me: scripts/c6x_screen.py:18 and 47-48 sum input_errors over a set of copper types; the three types above are not in the set and count in all_errors only. My jq of runs/builder/c6x/screen.jsonl: 948 lines, 461 with input_errors 0, 259 of those with all_errors above 0. On the suite the 11 boards with all_errors above 0 are the 11 never-clean boards, with equal counts (my jq of the table). Not measured: candidates outside the suite (no placed-board DRC on file). The choice is the human's at the release: keep the 11 (ceiling 23 of 34), drop them, or select by all_errors. pcb-6wn STEP 2's text needs all of this (next PLAN).
- REVIEW c20261010-100243: no placement step; counts unchanged (9 of 9 spent: 6 counted, 3 pending), gate 2 due and not decided. pcb-6wn STEP 1 DONE (Referee, 5dbada1; informational, place-v1 is not released; scoreboard/reports/2026-10-10-place-v1-reference-v21-e6.md): the 35 reference placements routed by v21 (f5d8428) and scored under e6 (cce1b7c), 300 s, one run each, foreground 10:30:54 to 10:41:41 beside the A/A job. Recomputed by me from rows.jsonl (35 rows, one pin, router status ok on 35): P0 fails 0, T0 fails 0, T1 above 0 on 0, T2 = 1 on 34, mean T2 .999775, T3 = 0 on 23, clean 22, longest router 238.2 s: the report's numbers. By the rule fixed before the rows: kept 34, "1 of 2" 0, dropped 1 = anima_MotorDrive (T2 .992126 = 126 of 127 in both runs, deleted copper 0). Its router.log, first run (my jq): Freerouting ended with 2 unrouted and 0 violations; the fallback tried 1 net (+5V) and added a path that scored 2 DRC errors; its cleanup deleted all 6 of its own items (emptied true); 1 unconnected left; the router returned at 60.8 s with 214 s left. So the frozen pipeline ends after an emptied fallback with most of its budget unused. Not read: freerouting_exit and the reroute block of that log; there is no v19 row for this board on file (the Referee's check). This run is pcb-n03 2c-2's human baseline: clean 22 of 35 (22 of the 34 kept), one run, no spread. The 13 not clean: solder_mask_bridge 8 boards, malformed_courtyard 2, courtyards_overlap 1 (17 fixed-fixed), track_dangling 1 (cat-trainer_teensy_base_pcb, T3 1), anima_MotorDrive (T2). Whether the mask and courtyard errors are in the input is not split. Scoring tree: the main tree at 82570db (scorer string "e6-draft", tiers.evaluator e6; eval/ differs from cce1b7c by the RELEASES line only, the Referee's diff). All 34 kept boards are at T2 1.0 under the human placement, so on the suite a placer can equal the human on T2 and differ only from T3 down. Next, the PLAN's: pcb-n03's grid step (deferred until 12:26), then pcb-6wn step 2 with 34 boards.
- REVIEW c20261010-085522: no placement step, no Referee number; counts unchanged (9 of 9 spent: 6 counted, 3 pending), gate 2 still due and not decided. fr-keepout's hidden test answered yes, so the freeze that place-v1's release waits for is due at the next PLAN; with the park placement becomes active, and pcb-6wn (freeze place-v1), pcb-k9f (to be rewritten for placement-v4) and pcb-n03 come back in the order the Referee's A/A job for v21 under e6 allows (they route). REVIEW c20261010-083017: no placement step, no Referee number; counts unchanged (9 of 9 spent: 6 counted, 3 pending), gate 2 still due and not decided, no History line. pcb-aqg closed (builder, data work, no line, counts on none; 98286f6; nothing routed, no DRC): the 38 placement lines of data/manifest.jsonl carry license and routable_nets, copied from the pcbench index, which the builder names as the source of the 64 other role lines' values (its "equal on 64 of 64" is not checked by me). Counted by me: numstat 38 and 38, 211 lines, sha256 446e9a33; 102 of 102 role lines have both keys; on the 38: 22 none, 6 unclear, 0 unknown, 10 with a license (5 MIT, GPL-3.0, BSD-3-Clause-Clear, Unlicense, and 2 kept as the index's raw list text that starts with MIT); the 64 others have 36 none or unclear, so that is the pool's state and not new with placement. The 3 lines beyond place-v1's 35 are sipm-fpga, Teensy_Uno and usb_hub: in the manifest and not in data/manifests/place-v1.json (my jq); that they are pcb-bqd's dropped candidates is the builder's. Tests: exit 0 (my run through tools/q, 27 s). Limits: routable_nets is the index's count for the source board, not counted on the placement input as the bead's item 4 asked; the test asks license of the 102 role lines and not routable_nets, though all 102 have it. REVIEW c20261010-072439: no placement step, no Referee number; counts unchanged (9 of 9 spent: 6 counted, 3 pending), gate 2 still due and not decided, no History line. REVIEW c20261010-062026: placement-v4 REGISTERED (pcb-ho3 closed, c28ee7c; v3 plus placer option --spread 2; router/candidates/placement.json only, no placer code) by the rule fixed before the runs. Builder, informational, inner router v19 300 s seed 0, 35 place-v1 boards (12 as the mean of pcb-mk6's 3 runs, 23 in one run of this step); recomputed by me from table.tsv and both route.jsonl files: T0 true and T1 0 in 35 of 35 rows of each column; sum of T2 34.6636 (v3) against 34.8671 (v4), mean .9904 against .9962; T2 = 1.0 on 28 against 29 boards; largest drop .0068 (RX5808, mean of 3), under the rule's .03. Of the +.2035: motor +.099, 74Logic +.042, 1-Wire +.042, a123 +.006 (3 runs each); AVR-ISP .9848 -> 1.0 and kitspace_aquarius .9942 -> 1.0 are one run each ("differs", no gain); 28 boards the same. Costs the rule accepted: RX5808 is complete in 3 of 3 runs under v3 and in 1 of 3 under v4; T3 worse on 5 boards (kitspace_aquarius 0 -> 1 in one run, the 4 below in every run), better on 2. GATE 2 IS DUE (9 of 9 steps spent) and not decided: it needs a Referee number on a released place-v1; the builder's P0 35 of 35 with the Referee's code is informational. pcb-k9f still names v3: the PLAN after the hidden test's answer retargets it to v4 (it routes, so not beside the hidden test). Older notes follow; where they say "placement-v4 NOT registered" they are pcb-x07's state. placement-v3 registered 2026-10-10 (pcb-byh closed; v2 plus --channel 1, routing room around parts by pin count). Builder, informational, one run of 12 boards (v19, 300 s): P0 35 of 35, 0 pad conflicts, T0 fails 0, T1 0; sipm-comp and anima reach T2 1.0, the 5 controls stay at 1.0, a123, rgb-led and 1-Wire stay below 1. Its v2 column is the Referee's draft run (another procedure: the same-command v2 routes I asked for were not run), so motor .749 -> .826 and 74Logic .922 -> .944 (both at the time cap) and the shorter times are not evidence. pcb-3wt closed 2026-10-10 (measurement, no line, informational; v3's stored routes, no routing): v3 loses 65 connections on 5 boards, 59 of them on motor (34) and 74Logic (25), where Freerouting ends at its time cap with the unrouted count flat over its last pass; 55 of the 65 have the straight pad-to-pad line crossed on both layers (19 with no via-sized free spot, 36 with one), 6 are deleted copper, 4 other; the reference placement loses 0 of them by the same procedure. placement-v4 NOT registered, pcb-x07 closed 2026-10-10 at step 2 (builder, informational, ONE run per cell, v19 300 s, seed 0, v3's 12 boards with --spread 2): T2 v3 -> v4 motor .826 -> .928, 74Logic .944 -> .993, 1-Wire .9375 -> .979, a123 .988 -> .994, rgb-led .985 same, but RX5808_diversityModule 1.0 -> .990, and a board at T2 1.0 under v3 that loses T2 blocks the registration (the bead's rule 5); T3 worse on 4 boards (rgb-led 6 -> 14, cat-trainer 0 -> 4, E202VAR 11 -> 14, a123 1 -> 2), better on 2 (motor 11 -> 4, 1-Wire 21 -> 11); T0 ok and T1 0 in every cell; --spread 3 on 2 boards: motor .985, 74Logic .996, but it has a pad conflict on RX5808, so it cannot be registered either; the option stays off by default. pcb-mk6 closed 2026-10-10 (measurement, no line, builder, informational; 3 runs per cell by one command, v19 300 s): above v3 in every run are motor (.826 to .836 -> .928 x3), 74Logic (.944 to .949 -> .984 to .993), 1-Wire (.9375 -> .979) and a123 (.988 -> .994); 7 boards the same; RX5808 v3 1.0 x3, --spread 2 .9898, .9898, 1.0 (overlap: "run-to-run variation" by the reading fixed before the runs; in 3 of 3 runs Freerouting's first pass leaves 1 connection on GNDA unrouted and a second pass routes it in 1 of 3, v3's first pass leaves 0 in 3 of 3); T3 worse in every run on 4 boards (a123 1 -> 2, rgb-led 6 -> 14, cat-trainer 0 -> 4, E202VAR 11 -> 14), better on 2 (motor 11 -> 4, 1-Wire 21 -> 11); no T0 or T1 failure in any cell. Static part (steps 1 and 1c, nothing routed): placer option --spread 2 (channel scales 2 and 1.5 before v3's ladder; with it off 0 of 35 placed files differ from v3, with it on 35 of 35; P0 35 of 35, pad check 0). It spreads motor little (free-part area 1629 -> 1880 mm2, reference 2615; median gap .327 -> .353 mm, reference .712) and motor's rudy_peak rises (2.59 -> 3.28, reference 1.285); 74Logic: median gap .23 -> .395, rudy_peak 2.79 -> 2.40. Step 1c (2026-10-10; builder, informational, static, nothing routed): --spread 3 and 4 are out, so step 2 routes --spread 2 only (motor's free-part area .767 and .789 of the reference's, .82 asked; builder: 1 and 3 pad conflicts on RX5808_diversityModule); motor's rudy_peak stays at 2.49 to 3.28 at every setting (reference 1.285). pcb-spy closed 2026-10-10 (measurement, no line, informational, nothing routed): on the 35 rows of placement-v2's draft run (7 below T2 = 1) no static ratio to the reference separates the losing boards (AUC: area .45, median gap .58, peak demand .50, p95 demand .69, length .49); the same rows and the same answer as pcb-byh step 1, so the area target behind "--spread 3 and 4 are out" and the peak demand behind the v5 idea have no measured link to routed loss: step 2's routed T2 is the only evidence. referee: a draft run of v3 on all 35 boards with the procedure of v2's draft run (pcb-k9f, in a step with no candidate's verdict job running; that is the v2-v3 comparison); builder: pcb-yf8 closed 2026-10-10 (measurement, no line, informational: v3's placer on 104 pool boards outside place-v1; reference passes P0 on 22: 21 placed, 21 pass P0 and the pad check, the 22nd has 0 free parts and the placer raises; reference fails P0 on 82: 58 pass P0, 14 no feasible cell, 9 open outlines, 1 pad-box overlap), and pcb-n03 2c-2 (reference and grid, routed: clean ceiling; deferred, the referee steps go to the freeze path); grid floor fits 25 of 35 under the strict rule (RFC pcb-tq4 open, strict stays until the human answers); gate 2's condition holds on the draft run but counts only on the released suite; P0 not extended (ADR-0007 amendment 2); freeze pcb-6wn deferred until fr-keepout is frozen
- Hypothesis: a classical placer (global placement with fixed parts as anchors, legalization, then annealing on a
  routability-aware cost) gives boards the frozen inner router completes; docs/PCB_END_TO_END.md §5.1.
- Gate 1 (3 steps): legal output end to end: P0 passes and the routed board has no T0 or T1 failure, by the
  Referee's eval/placement.py (pcb-n03). Before place-v1 is released, a Referee draft run of that scorer counts
  for gate 1 only (pass/fail legality, no comparison), since the suite can't release before fr-keepout's freeze.
- Gate 2 (9 steps): P0 passes on every place-v1 board. Gate 3 (27): beats the champion pipeline (grid packing
  plus the pinned inner router until a placer wins) by the Gain rules, then the hidden test "better".
- REVIEW c20261010-064838: no placement step (the builder's step was pcb-gu9, test work with no line): counts
  unchanged, gate 2 due and not decided (9 of 9 spent, 3 pending), no Referee number for v3 or v4. Seen in
  data/manifest.jsonl while checking pcb-gu9: the 38 lines with family "placement" (scripts/place_v1_build.py:125)
  have no license and no routable_nets key; place-v1 has 35 boards, which 3 lines are extra is not read.
- REVIEW c20261010-062026: GATE 2 DUE, not decided (History). pcb-ho3 closed (builder, c28ee7c, informational):
  placement-v4 registered = v3 plus --spread 2. Counting: the step produced a version, so it is pending until that
  version has a Referee result: 6 counted + 3 pending = 9 of 9 spent, builder steps 9.
  Checked by me in runs/builder/placement-rest/table.tsv (35 rows; runs = 3 on 12, 1 on 23) and both route.jsonl
  files (35 rows each, T0 true and T1 0 in all 70): the rule's clauses hold as written. (a) no T0 or T1 failure;
  (b) T2 sum 34.6636 against 34.8671 (the handoff's 34.6635 is the 4th decimal); (c) largest drop .0068 (RX5808).
  T2 = 1.0 on 28 against 29. T3 worse: rgb-led 6 -> 14, cat-trainer 0 -> 4, E202VAR 11 -> 14, a123 1 -> 2 (3 runs),
  kitspace_aquarius 0 -> 1 (1 run); better: motor 10.67 -> 4, 1-Wire 21 -> 11. The first-run rows alone
  (route.jsonl) sum to 34.6586 and 34.8689. Six routing calls, 06:29:11 to 06:35:30 (note.txt).
  What the rule let through: RX5808 is complete under v3 in 3 of 3 runs and under v4 in 1 of 3 (1 GNDA connection,
  pcb-mk6). By the goal contract's order that is a completed board traded for T2 on 4 incomplete ones; the Referee's
  run of v4 is the place to see whether it repeats. AVR-ISP and kitspace_aquarius are one run each.
  NOT checked: the builder's re-place of 35 boards (35 of 35 same sha256, P0 35 of 35, pad check 0: its v4check
  folder), the run card, whether --spread 2 changes the placer's run time.
  Tests: the spec's check "pytest passes" did NOT hold and the builder registered anyway, saying so:
  tests/test_strip.py::test_manifest_schema fails (run by me): 102 of 211 lines of data/manifest.jsonl (role guard
  10, informative 92) have no sha256_reference and no pads. Not from this step (the file's last change is 22d093f,
  10-09; the diff touches no data file). Since when it fails is not read: bead pcb-gu9 (builder, P2, no routing).
- REVIEW c20261010-042904: pcb-x07 closed at step 2 (builder, commit d247bd3; informational, ONE run per cell):
  placement@v4 is NOT registered, --spread stays off. No Referee number, no gate decision. Counting (program.md: a
  step that produces no version counts when it ends): pcb-x07's 3 steps (1, 1c, 2) count now, so gate 2 stands at
  6 counted + 2 pending (pcb-byh steps 1-2, at pcb-k9f's draft run) = 8 of 9 spent; builder steps 8.
  Checked by me in route_table.tsv and both route.jsonl files: the rows are as the handoff gives them (T0 ok and
  T1 0 in all 12 rows and both --spread 3 cells), and rule 5 was applied as written: RX5808 was at T2 1.0 under
  v3 and has .990 with --spread 2, so no registration, although motor's +.10 meets the gain clause. Not in the
  handoff: T3 is worse on 4 boards (rgb-led 6 -> 14, cat-trainer 0 -> 4, E202VAR 11 -> 14, a123 1 -> 2) and
  better on 2 (motor 11 -> 4, 1-Wire 21 -> 11). RX5808: .98980 is 97 of 98 by the fraction (count not read); its
  v4 route folder holds a second-pass Freerouting log (last line: 10 unrouted and 17 violations for that pass),
  v3's folder holds none. Whether the connection is unrouted or deleted copper is NOT known: the first check of
  any next task on it. One run per cell, motor and 74Logic at 267 and 242 s wall of the 300 s cap: a lead, no
  evidence of a gain. Code: route_placed.py reads ROUTE_OUT (default unchanged), scripts/route_placed_to.py sets
  it; the diff adds no pcbnew import. Folders rule held: 0 entries under placement-v3 and placement-v2 newer than
  04:34. One builder step is left before gate 2, which counts only on a released place-v1.
- REVIEW c20261010-041422: no Referee number, no gate decision, no builder step (no task was ready: pcb-x07 is
  deferred until both e5-v21 jobs have ended), counts unchanged (gate 2: 3 counted + 4 pending = 7 of 9 spent;
  builder steps 7). pcb-k9f (v3's draft run) and pcb-n03 are snoozed until 07:17 so that the driver can wait on the
  verdict job; the PLAN after the verdict undefers them with pcb-x07.
- REVIEW c20261010-040541: no Referee number, no gate decision, no builder step (no task was ready: pcb-x07 is
  deferred until both e5-v21 jobs have ended), counts unchanged (gate 2: 3 counted + 4 pending = 7 of 9 spent;
  builder steps 7). pcb-x07's spec was rewritten for step 2 at PLAN c20261010-040541 (--spread 2 on the 12 boards,
  motor and 74Logic at --spread 3 as an informational column); nothing ran under it.
- REVIEW c20261010-034313: no Referee number, no gate decision, counts unchanged (gate 2: 3 counted + 4 pending =
  7 of 9 spent; builder steps 7). pcb-spy closed (builder, measurement, NO line, informational, commit 9f2be9b):
  it counts for no line.
  Checked by me: nothing routed (0 .ses, .dsn, candidate.log or routed board under
  runs/builder/static-vs-routed). Procedure table, read before the numbers: the 4 stored runs are one procedure
  (inner router 6263c98, 300 s, seed 0), but they hold 38 usable rows, not 4 x 35: placement-v2's draft run 35,
  and 1 each for human (Teensy_35), grid (PWRmeter) and placement-v1 (IGN01A). My spec assumed 4 full runs: I
  had checked the folder layout, not the row counts.
  Result (builder, informational; rows of table.tsv read by me): on placement-v2's 35 rows, 7 below T2 = 1, no
  static ratio to the reference separates the losing boards: AUC area .45, median gap .58, peak demand .50, p95
  demand .69, wire length .49 (at 7 against 28 the null SE is about .12). Peak demand ratio: motor 2.00 (lost 49)
  is third of 35, E202VAR 6.90 and Phased-Array 2.74 route completely, 74Logic 1.03 (lost 35). Within a board:
  1 pair, nothing can be said.
  A REPEAT, not new evidence: the same 35 rows and the same answer as pcb-byh step 1 (note of c20261009-232139
  below: "no static measure separates the 7 losers from the 28 (best AUC: rudy_p95 .72)"). My PLAN did not
  search this ledger for the question before it wrote the bead.
  For pcb-x07: the area target (.82) behind "--spread 3 and 4 are out" and motor's peak demand behind the v5
  idea have no measured link to routed loss across boards, and no stored data tests the link within a board.
  Step 2's routed T2 is the only evidence. Next PLAN decides whether step 2 also routes motor and 74Logic at
  --spread 3 (2 boards, informational, no version: on motor --spread 3 has the wider gap and the lower peak,
  .49 mm and 2.49 against .353 and 3.28; the builder's pad conflicts at --spread 3 are on RX5808, another board).
  Side effects of the step (the handoff names only the first). (1) runs/builder/placement-v3/compare.tsv was
  rewritten at 03:52:26 (an import ran placement_compare.py's main()). The handoff's "git shows no change" is
  no evidence: runs/ is git-ignored. What I checked instead: the script is unchanged since df7de2d;
  placement-v2's placed boards are from 2026-10-09 21:43 or older; free and columns 11 to 22 (the 8 reference
  columns, both router times, both T2) equal compare_v3.tsv's (written 2026-10-09 23:31:45, untouched) on all
  35 boards. The 8 v2-side columns and the 2 ratios have no second copy. The file's old time (23:31, used in
  the note of c20261010-023509 below) is gone; that note keeps it. (2) The folder times of all 35 board folders
  of runs/builder/placement-v2 and placement-v3 and of the Referee's stored runs under runs/eval
  (placement-v2-place-v1-draft 35, the 3 check runs 1 each) changed at 03:54: an entry was made and removed in
  each. No file in them is newer than 03:50. What made the entries: not checked.
- REVIEW c20261010-031614: no Referee number, no gate decision. pcb-x07 step 1c done (builder, informational,
  static; commit 6b69fcf; the bead stays in progress). It counts as placement builder step 7: gate 2 at 3 counted
  + 4 pending = 7 of 9 spent; step 2 of pcb-x07 (routing) will be the 8th.
  Checked by me: no .ses, .dsn or candidate.log under runs/builder/placement-v4, -s2, -s3, -s4 (nothing routed);
  0 placed files differ between placement-v4 and the re-placed -s2 folder (diff -rq); s2nd.txt = none; the motor
  and 74Logic rows of sweep.tsv; batch times 03:24:18 to 03:26:12 in the bd note.
  motor, area_ratio / gap_med / rudy_peak (reference 1.0 / .712 / 1.285): v3 .623 / .327 / 2.59; --spread 2
  .719 / .353 / 3.28; 3 .767 / .49 / 2.49; 4 .789 / .473 / 2.79. Spread widens the gaps, but motor stays under
  .82 of the reference's free-part area at every setting and its peak wire demand stays about twice the
  reference's. So "S2ND = none" stands on the area column alone, and step 2 routes --spread 2 only.
  74Logic is another picture: area_ratio 1.0 to 1.03 at every setting, rudy_peak under the reference's 3.32
  (2.79 / 2.40 / 2.35 / 1.83); only rudy_p95 is above it (.497 / .459 / .611 / .467 against .393).
  Builder's proposal if step 2 shows no gain: placement-v5 with a congestion term. The column behind it is
  motor's rudy_peak; 74Logic has no such column (its peak is already lower than the reference's), so a v5 spec
  names motor's peak as the target and gives 74Logic its own check (p95, or the crossed pad-to-pad lines of
  pcb-3wt). Builder, not checked by me: 35 of 35 boards at rung 2 with --spread 2; 54 of motor's 59 free parts
  have 2 or fewer signal pads (margin .08 to .11 mm a side at channel 1), which agrees with my reading of
  placer.py line 122; the pad conflict counts at --spread 3 and 4 (1 and 3, RX5808_diversityModule).
- REVIEW c20261010-025421: no Referee number, no gate decision. pcb-x07 step 1 done (builder; step 1 of the block
  of 2): builder steps 5 -> 6; gate 2: 3 of 9 counted, 3 pending, so 6 of 9 are spent and 3 steps are left before
  the gate-2 check, which needs the released suite (pcb-6wn, after fr-keepout's freeze). Checked by me in the
  files: diff -rq of placement-v3 against placement-v4-off: 0 of 35 placed.kicad_pcb differ (only drc.json and
  p0.jsonl do); against placement-v4 (--spread 2): 35 of 35 differ; eval_p0.jsonl 35 of 35 P0_ok; pad_check.jsonl
  35 rows, 0 conflicts, 0 input errors; slowest placer run 2.5 s. compare_v4.tsv, v3 -> v4 | reference: motor
  area 1629 -> 1880 | 2615, median gap .327 -> .353 | .712, rudy_peak 2.589 -> 3.281 | 1.285; 74Logic area 5860
  -> 6025 | 5850, median gap .23 -> .395 | .32, rudy_peak 2.793 -> 2.399 | 3.318; area_ratio 1-Wire .41 -> .50,
  a123 .49 -> .52, rgb-led .67 -> .68. So a channel scale of 2 does not spread motor (parts stay in .72 of the
  human's area and the peak demand gets worse): spread by channel scale is weak where it was aimed. That is a
  static reading, not a result: routed T2 (step 2) decides, and no static column separated the losing boards
  before. The change is the channel ladder only (placer.py place(): channel*S and channel*(1+S)/2 tried first);
  the 0-free-parts case now copies the input (test in tests/test_placer.py; the builder reports 5 pass, not
  re-run by me). The T2_v and router_s_v columns of compare_v4.tsv are still placement-v2's draft-run values
  (motor .7487), as in compare_v3.tsv: nobody reads them as v4's. Builder's numbers, not checked: mean hpwl
  x1.032, max x1.135 (QRPCard). The builder's lead if step 2 shows no gain: a congestion term (candidate b).
- PLAN c20261010-025421: no status change (v3 unscored; gate 2 stays 3 of 9 counted, 2 pending). The builder has
  no fr-keepout work (freeze pending, no tuning), so its steps go to this line as a block of 2: pcb-x07,
  placement-v4, P0. Read by me on motor only (runs/builder/placement-v3/compare_v3.tsv, v3 against the
  reference): hpwl 1630 vs 1745, free-part area 1629 vs 2615 mm2 (.62), median gap .327 vs .712 mm, rudy_peak
  2.589 vs 1.285: v3 packs tighter than the human with shorter wires. 74Logic differs (area equal, rudy_p95 .497
  vs .393, rudy_mean_used .251 vs .176). A lead, not a cause: no static measure separated v2's 7 losing boards
  (best AUC .72). This replaces my "fewer crossings" lead of the last REVIEW: compare_v3.tsv has no crossing
  column and pcb-3wt's crossings are of routed copper. Step 1 needs no routing (one change behind an option whose
  default is v3, 0-free-parts fix, P0 and pad check on 35, compare_v4.tsv by the command of compare_v3.tsv); step
  2 routes v3's 12 boards by route_placed.py (v19, 300 s, --jobs 4) only in a step with no e5-v21 job running;
  register rule in the bead. The 2 steps count at placement-v4's Referee draft run (or at step 2's end if no
  version is registered). pcb-k9f waits for the verdict; if v4 is registered first, retarget it to v4.
- REVIEW c20261010-023509: pcb-3wt closed (builder, measurement, no line: gate 2 stays 3 of 9 counted, 2 pending;
  builder steps 5). All informational, from v3's stored routes (runs/builder/placement-v3/routed, v19, 300 s, seed
  0), no routing; files runs/builder/place-v3-losses/{lost.jsonl, boards.jsonl, summary.json}. Checked by me:
  65 rows; per board the row count equals the scorer's unconnected count (rgb-led 1, 1-Wire 3, a123 2, motor 34,
  74Logic 25; anima and sipm-comp 0). The handoff's "not reconciled" item is no conflict: compare_v3.tsv's T2_v
  column equals compare.tsv's and was written 23:31, before the v3 routes (23:56 to 00:00), so .992 and .995 are
  v2's draft-run values; v3 reaches 1.0 on both, as the row above says. So v3 loses on 5 boards, not 7.
  What is measured: class D 6 (deleted copper, 1 to 2 per board), U 33, P 26; m2 19 (straight line crossed on both
  layers and no via-sized free spot in the corridor), m1 0, m3 0. What is NOT a mechanism: m5 is the spec's "rest"
  class and it is the largest (40). My split of it by its evidence fields: 36 rows have the line crossed on both
  layers with a via spot found (motor 21, 74Logic 14, a123 1), 2 are not crossed (motor, 74Logic), 2 have one pad
  twice (dist 0; 5 such rows in all 65, 36 rows resolved from a non-pad item). The handoff's "router stalled, not
  geometry-blocked" is a guess: a free via spot on the straight line does not show a route exists. The handoff's
  33 matches neither count (m5 on the two boards 38, of them crossed with a via spot 35). Holds: 55 of 65 lost
  connections cross other-net copper on both layers; 59 of 65 are on the two boards where Freerouting stops at its
  time cap (stage 203.5 and 204.6 s; unrouted by pass 37, 36, 36 and 42, 25, 25); the reference placement loses 0
  with the same router, budget and seed. m3 = 0 rests on one pair of passes (my threshold): 74Logic fell 42 -> 25
  one pass earlier, so more router time is not ruled out there. Next method step (when the block comes): fewer
  crossings on motor and 74Logic (the D rows on the 3 small boards are the inner router's, not placement's).
- PLAN c20261010-023509: no status change (v3 unscored; gate 2 stays 3 of 9 counted, 2 pending). No method step:
  the 4 steps left before gate 2 are still not spent ahead of the suite's release. pcb-k9f waits for pcb-pfo's
  verdict (its routing may not run beside v21's jobs). Builder: pcb-3wt (measurement, no line, does not count):
  one row per connection v3 still loses on its boards with T2 below 1 (class U/D/P, a measured mechanism, the
  reference placement as control), in this cycle's builder step, which ends before the Referee launches e5-v21.
- PLAN c20261009-084022: opened as exploring. Order: place-v1 suite (pcb-512, data, no line) -> block of 2 =
  pcb-g6o (placer v1). Shares: fr-keepout has 1 method step left, so placement gets the builder after that.
- PLAN c20261009-092008: no status change (nothing scored). pcb-512 now takes only boards whose footprint uuids
  are unique and nonzero (c6x pool dup == 0, not zero_uuid.json): the pinned v19 commit uses the e4 import-ses.
- PLAN c20261009-112506: no status change (nothing scored). pcb-512 step 2 also checks that free parts lie wholly
  outside the outline; one gpu-run routing job, polled in step 3. pcb-g6o (block of 2) follows pcb-512.
- REVIEW c20261010-001934: no version scored; gate 2 stays 3 of 9 counted, 2 pending. pcb-yf8 closed
  (measurement, no line, does not count); its summary.json read: 104 pool boards outside place-v1, informational.
  Reference passes P0 (22): 21 placed, 21 pass P0, 0 pad conflicts; the one failure is raspberrypi-3-usb-hub (0
  free parts: the placer raises "no free parts" and writes no file; dropped from place-v1 for this, pcb-bqd). So
  no placer defect on a board whose reference is legal except this input case; a board with 0 free parts in a
  suite or the hidden test would end as a P0 failure. Reference fails P0 (82): 68 placed, 58 pass P0, 0 pad
  conflicts; 14 "no feasible cell" (one large part each: U1 x3, SHIELD1 x2, A1 x2, 7 others), 9 outlines that do
  not close (input), 1 pad-box overlap of 0.002 mm2 (SPEX_HAB). The 14 are not a failure cluster yet: whether a
  legal placement exists on them is not known (the human's does not pass P0 either).
- PLAN c20261010-001934: no status change (v3 has no Referee number; gate 2 stays 3 of 9 counted, 2 pending). No
  placement method step this cycle: the block of 2 (pcb-byh) has ended, v3's draft rows do not exist, and gate 2
  can only be passed on the released suite, which waits for fr-keepout's freeze; the 4 steps left before gate 2
  are not spent ahead of that. Referee: pcb-k9f created (v3 draft run on the 35 boards, v2's procedure, commit
  cb429a4); it runs in a step with no candidate's verdict job (v20's re-run, the hidden test) on the machine.
  Builder: pcb-yf8 (measurement, no line, no routing): v3's placer, eval P0 and the pad check on the converted
  pool candidates outside place-v1 (about 104, split by whether the reference passes P0), because the hidden
  test scores a P0 failure as T2 = 0 and the 35 suite boards are the ones the placer was built on. No data task
  toward "about 40" boards: what is left to select was not examined at this PLAN; pcb-yf8's board list shows it.
- REVIEW c20261009-232139: nothing scored. pcb-byh step 1 (51 turns) made no version, so gate 2 stays at 3 of 9
  counted with 1 pending (it counts at placement-v3's Referee result, or when the block ends without a version).
  Builder, informational: runs/builder/placement-v3/compare.tsv (35 boards, v2 against the reference): v2 packs
  tighter on nearly every board (median free gap .11 mm against .2 to 4.7) and routes slower on the median board
  (x1.7); no static measure separates the 7 losers from the 28 (best AUC: rudy_p95 .72). Density explains motor,
  a123 and 1-Wire (fill about twice the reference's) and not 74Logic, sipm-comp or anima (builder's reading).
  Change: placer --channel S (default 0; router/candidates/placement.json is still version 2, without the
  flag): box margin per side = .05 + S x min(.5, .03 x signal pads), ladder S, S/2, 0. With S = 1, checked by me
  in the files: eval_p0.jsonl 35 of 35 pass, pad_check.jsonl 0 conflicts and 0 input errors on 35, and no routed
  file in the folder (the rule held: legality on all 35 before any routing). On the 7 the median gap grows
  (motor .107 -> .327 mm, anima .11 -> .36, a123 .16 -> .26, 74Logic .2 -> .23) and motor's fill falls .42 -> .35
  (reference .22). Whether that routes better is step 2 (12 boards). Not checked: that S = 0 reproduces v2's
  files (the builder says the logic is the same; the Referee pins e1bac4a for v2 either way).
  1-Wire-Wing and rgb-led, builder's account, unconfirmed: Freerouting ends with 0 unrouted and fr-keepout's
  legalize deletes 34 and 3 segments (hole_clearance of CN1's pad against vias). If step 2 shows the same at
  v3's wider gaps (gap_min .16 -> .3 and .11 -> .25), the cause is in the inner router, and that goes to PLAN
  as a question about fr-keepout's reopen condition (2 boards do not meet it by themselves).
- PLAN c20261009-232139: no status change (nothing scored since the review). Block of 2 builder steps = pcb-byh
  (placement-v3). Confirmed on motor-3xdrv8833 only (router.log of the draft run): Freerouting stops at its 203 s
  job timeout with 60 of 195 connections unrouted and 0 violations, the fallback adds 32, and the open ones are
  spread over about 25 signal nets (no GND): the router finds no paths in time; it is not deleted copper. All 7
  boards route slower on our placement than on the reference (builder's reference runs, informational: motor
  271.6 vs 125.7 s, a123 139.2 vs 13.1, sipm-comp 146.2 vs 19.0, 74Logic 269.3 vs 236.4). The reason is not
  confirmed. Read in placer.py: the cost is HPWL only, a part's box is its courtyard plus 0.05 mm (no routing
  channel), and the placer uses at most 3 s of 300 s. So pcb-byh measures placed against reference on all 35
  first (HPWL, gaps, a congestion estimate), then makes one change; no router call inside the placer (that is
  joint-search). It routes 12 boards (the 7 and 5 slow clean controls); the Referee's draft run measures the other
  23 once v3 is registered. 1-Wire-Wing and rgb-led (deleted copper) may have another cause: the builder names it.
  pcb-n03 2c-2 is deferred one cycle (the referee step goes to the e5 floors, the freeze path).
- REVIEW c20261009-212929: GATE 1 PASSED. Referee pcb-n03 2c-1 (about 30 tool calls, 17 min of foreground
  batches; scoreboard/reports/2026-10-09-place-v1-placement-v2-draft.md, informational, e6 draft scorer):
  placement-v2 (e1bac4a) on the 35-board manifest (22d093f), v19 300 s seed 0: P0 35 of 35, T0 fails 0, T1 0
  (t1_kinds all 0), pad_conflicts 0, mean T2 .9878, T2 = 1 on 28, T3 = 0 on 20, clean 17, 0 censored, placer 3.0 s
  at most. Checked by me: the totals recomputed from rows.jsonl match, and KiCad's routed_drc.json lists 0
  shorting_items and 0 tracks_crossing on all 35. The 3 builder steps count: gate 1 at 3 of 3; next gate 2
  (9 steps). No line_gain, no best on a release (draft scorer, suite not frozen, no floor). Gate 2's condition
  (P0 on every place-v1 board) holds on this draft run; it counts only on the released suite (rule above).
  The 7 boards below T2 = 1, from tiers.detail and routed_drc.json: not routed in the budget: motor-3xdrv8833
  (.7487, 46 open, 271.6 s), 74Logic_SA_ADC (.9219, 30 open, 269.3 s), anima, a123 BCM, Biscay sipm-comp (1 open
  each); fully routed, but with copper the scorer deletes: 1-Wire-Wing (.9375: 3 of 48 lost, clearance 4,
  hole_clearance 6) and rgb-led (.9846: 1 of 65, solder_mask_bridge 2). Not checked: whether the placement causes
  these (pad spacing) or v19 does on any placement; the manifest's rule kept only boards whose reference routes
  to T2 1.0 with v19 (builder, informational), so all 7 are losses against the human placement.
  T3 kinds: solder_mask_bridge on 11 boards (PSU 11, RX5808 30, 1-Wire-Wing 13); Teensy v2's 17 courtyard overlaps
  are all between fixed parts; malformed_courtyard on E202VAR (12) and basic_esp (2). Which of these the references
  have too is 2c-2's question (clean ceiling). KiCad's report cap was reached on 8 boards, on silk warnings only.
  Grid packing, packer alone: 25 of 35 fit (strict rule). Lead decision: strict stays, and the count goes to the
  human with a first-fit option (RFC pcb-tq4). pcb-bqd (builder, data, no line, closed): place-v1 = 35 boards
  (36 - 3 + 2 reserve: Open-Source-Power-Supply, motor-3xdrv8833; neither is in a dev suite), data/boards/placement
  holds 35 folders, the 3 dropped folders are in runs/builder/place-v1-dropped/. pcb-3se closed by the Referee.
- PLAN c20261009-212929: no status change (nothing scored since the review; gate 1 = 0 of 3 counted, 3 pending).
  The verdict no longer waits for the referee's job slot (j2 holds it until about 23:35): pcb-n03 2c is split.
  2c-1, this cycle: placement-v2 (e1bac4a) through eval.place_suite in foreground batches on CPUs 8-15,24-31 (the
  builder's v1 routing of the 35 boards took 2463 s in total, so about 15 min at --jobs 4), the gate 1 verdict,
  and the grid fit count from the packer alone (no routing). 2c-2: reference and grid, routed (clean ceiling).
  Builder: pcb-bqd (data, no line); its description is rewritten (3 boards out, folders moved and not deleted
  since data deletion needs the human; placement@v2 P0 and pad check on added boards; no routing, no job).
  The next PLAN picks the block from 2c-1's t3_kinds and T2 losses: on a pass, normal work toward gates 2 and 3
  (6 steps to gate 2); on a miss, small changes (one named change per step, at most 4).
- REVIEW c20261009-202419: nothing scored; gate 1 stays 0 of 3 counted, now 3 pending (pcb-6ba closed, 68 turns:
  placement@v2, commit e1bac4a). No gate verdict before the Referee's 2c run, and no floor, so no status change.
  Cause confirmed on all 6 boards (runs/builder/placement-v2/side_table.txt): all 39 v1 shorts are a hole pad of a
  part on one side on a pad of a part on the other side. The builder's pad check also found 93 clearance items in
  v1 on 11 boards that P0 passes (40 across sides; the rest same side: by the builder's account, netclass
  clearances of 0.2 to 0.6 mm and PSU mounting pads with 1.6 mm of their own; I did not check these). v2: a part's box = courtyard united with every pad grown by half the
  clearance, and a hole pad is checked in the other side's occupancy. Builder, informational: P0 35 of 35, pad
  check 0 of 35, placer 3.1 s at most; the 6 boards route (v19, 300 s) with T0 true, T1 0 (eval.metrics.tiers),
  T2 1.0 on 5 and .9375 on 1-Wire-Wing, T3 0/0/0/11/24/30. Not measured: the other 29 boards with v2 (34 of
  the 35 placed files differ from v1's, by diff), and the T3 kinds on the 3 boards (the builder's "routing quality" is a guess; 2c's t3_kinds
  decides). pcbnew in router/place runs in a /usr/bin/python3 subprocess with the 9.0.8 refusal (ADR-0002 allows it).
  Referee pcb-n03 2b (96 turns, informational, draft scorer, eval pytest 255 pass): grid packing (eval/grid_pack.py;
  rows in reference order, the cursor never goes back; no fit = void row), row fields pad_conflicts, t1_kinds,
  t3_kinds. IGN01A under v1 as expected: P0 pass, pad_conflicts 13, T1 8 = pad to pad 8. Grid on PWRmeter: fits,
  T1 0, T2 1.0, T3 0. Lead decisions: the grid rule stays strict until 2c counts the fits (the doc says "in rows ...
  in reference order"; a looser reading goes to the human with the count); no severity flag needed for 2c (all 36
  input and reference projects set clearance, shorting_items and hole_clearance to error; flag before the release).
- PLAN c20261009-202419: no status change (nothing scored; job j2 running, no floor). Cause read in the code and
  confirmed on IGN01A: the placer keeps one occupancy grid per side (placer.py static[side], occ[side]; boxes are
  own-side courtyards), and J3, J1 (through-hole, B.Cu) lie under IC1, Q1, U1 (F.Cu). All 6 boards have parts on
  both sides; the other 5 boards' pairs are the builder's first check. Block step 3 = pcb-6ba (placement-v2: a pad
  with a hole blocks both sides; absolute rule: eval P0 and the pad check on all 35 before any routing; routes only
  the 6 boards). All 3 gate 1 steps count at placement-v2's Referee result (pcb-n03 2c; pcb-3se retargeted).
  Decisions: P0 is not extended (ADR-0007 amendment 2: the contract's P0 lists courtyards only; a pad rule is the
  human's option at the e6 release; the scorer reports pad_conflicts without using it). pcb-p73 closed: nothing
  dropped for T3, no scorer change; 2c's human run measures the clean ceiling over all T3 kinds. pcb-bqd also
  drops Teensy_Uno and Biscay_Blueeye_sipm-fpga (one board per repository): 33 plus reserve (to be measured).
- REVIEW c20261009-193814: nothing scored; gate 1 stays 0 of 3 counted, now 2 pending (pcb-g6o step 2, 33 turns,
  closed; the builder-steps cell is 2: last review's 0 should have been 1). placement@v1 is registered (commit
  bbc257e; scoring task pcb-3se deferred). Builder, informational, checked against its run files: eval.placement
  P0 passes 35 of 35 first time (the rule held: P0 before routing); routed with v19 (6263c98, 300 s): T0 false 0,
  T1 > 0 on 6 boards, T2 = 1 on 21, mean T2 .979, T3 = 0 on 10, clean 7, slowest 273 s.
  Correction to the builder's handoff ("router shorts"): in the 6 drc.json files all 39 shorts are one
  through-hole pad and one surface pad of a different part; none involves a track, via or zone. So the placement
  overlaps pads, and both the placer and eval P0 pass it: the P0 pair check is per side (eval/placement.py
  docstring, item 2). Not confirmed per board that the two parts sit on opposite sides. As it stands
  placement-v1 misses gate 1 (no T1 failure) on 6 boards; one gate 1 step is left for the fix.
  Referee pcb-n03 2a (61 turns, informational, e6 draft): eval/e2e.py and eval/place_suite.py (inner router
  pinned: v19 6263c98, eval 55827e7, 300 s, seed 0), round-pad fixture, eval pytest 246 pass; 2 references end to
  end: P0 pass, T0 true, T1 0, T2 1.0, but T3 12 and 17, all courtyard overlaps between fixed parts (pcb-p73:
  clean tops out at 33 of 35). Two repositories have 2 boards each in place-v1 (note on pcb-bqd).
- PLAN c20261009-193814: no status change (nothing scored). Block step 2 = pcb-g6o step 2, with one absolute rule:
  nothing is routed or registered until the Referee's P0 check (python -m eval.placement) passes on all 35 placed
  boards. Fix named in the spec for a pad-box fail: the board-frame box around the own-frame pad box's corners
  (legal under both ADR-0007 readings). Routing runs in foreground batches of 8: route_refs.py is hardwired to the
  references, and a script written in a step cannot launch as a job in that step. Referee pcb-n03 split: 2a score
  code, 2b grid packing, 2c the run with placement-v1's gate 1 verdict. After the block the builder has no
  fr-keepout step left (freeze pending), so it goes on with data (pcb-bqd) and placement.
- PLAN c20261009-183703: no status change on any line (nothing scored since the review; no floor: A/A job 1 still
  running at 18:38). Placement's block of 2 starts: pcb-g6o step 1, spec rewritten (legalizer before global
  placement, since P0 legality is gate 1; fallback if the global step is not done by turn 35; 35 boards). These 2
  steps count toward gate 1 (3 steps) once placement-v1 has a Referee result. pcb-bqd deferred behind the block.
- REVIEW c20261009-183703: nothing scored; gate 1 still 0 of 3 counted, 1 step pending (pcb-g6o step 1, 48 turns:
  no version yet, placement-v1 is registered in step 2). Builder, informational: placer v1 (router/place/placer.py,
  grid occupancy 0.25 mm, greedy HPWL over 4 rotations, lift-and-reinsert; no global step needed) passes its own
  P0 check on 35 of 35 boards, slowest 2.6 s; pcbnew only in a /usr/bin/python3 subprocess, no eval.placement
  import; HPWL not compared with the references. Referee pcb-n03 1b (52 turns, informational, draft scorer): both
  ADR-0007 readings are in eval/placement.py with 14 new tests (eval pytest 230 pass); 139 references: 59 pass,
  not the 61 I expected (5 fail -> pass, 1 pass -> fail). Lead decision (ADR-0007 amendment 1): the own-frame box
  stays as written; the cut-to-board-frame box (61) goes to the human as an option in the release request.
  Open for PLAN: the placer takes the board-frame pad box for parts without courtyard (pcb_ops.py lines 46-51),
  so eval P0 must run on the 35 placed boards before they are routed. Reserve: 5 boards, 4 projects, never routed.
- REVIEW c20261009-181750: nothing scored; gate 1 still 0 of 3 (pcb-512 step 5 was data, 34 turns, closed). place-v1
  data = 36 boards (37 by the rule, minus a same-repo revision); 5 are also in dev-v2. Referee calibration (pcb-n03
  1c, 44 turns, informational, draft scorer): eval P0 = builder place_p0 on all 139 real references (55 pass, 84
  fail), the 37 selectable all pass, 0 raised. Of the 33 rejects KiCad passes, section 3 covers 27; 6 are not
  covered (4: whole-footprint box of a part with no pads and no courtyard; 2: pad box in the board frame at 45
  degrees). Lead reading ADR-0007: own-frame pad box, no extent without pads; step 1b applies and measures it
  (expected 61 pass). usb_hub has 0 free parts (pcb-bqd), so the suite is 35. j1 was still running at 18:35.
- PLAN c20261009-181750: no status change on any line (nothing scored, no floor: A/A job 1 is at run 3 of 4).
  Builder: pcb-512 step 5 (data, no line) writes data/boards/placement with the 37 selectable boards, .kicad_pro
  included. Referee: pcb-n03 step 1c runs eval/placement.py P0 on all 140 references before any freeze. The
  gpu-run slot is per role now (RFC accepted 9f1f41b), so pcb-g6o may run its end-to-end batch as a builder job.
- PLAN c20261009-153218: no status change (nothing scored, no floor). place512 job exit 0: 55 references routed by
  v19 (informational: T2 1 on 37, T1 0 on 53, T0 false only from layer names). pcb-512 step 4 is now at the top of
  its description; step 5 freezes the data; then pcb-g6o (block of 2). The referee launches the e5 A/A job.
- PLAN c20261009-120425: no status change (nothing scored). pcb-512 step 4: pcbnew-canonical inputs and references
  (kicad_py resave), T0 re-check of routed rows, P0 overlap checked against KiCad DRC (the rule pcb-n03 uses).
  Step 5 picks about 40 and creates the freeze task. Then pcb-g6o.
- REVIEW c20261009-114909: gate 1 still 0 of 3 (pcb-512 is data). Its routing job (gpu-run, sequential, v19)
  had routed 14 of 56 by 12:02 (informational: 13 with T2 1, T1 0). Every routed row fails T0, and only in the layers
  section: the references lack KiCad 9 user layer names, which the router's pcbnew save adds. Inputs must be
  canonicalized (pcbnew round-trip) before the freeze, or every placer output fails T0 the same way.
- REVIEW c20261009-092008: gate 1 still 0 of 3 (pcb-512 is data, no line). Step 1 (24 turns): 139 candidates
  converted to input + reference + fixed.json (filters dropped 487 input-error, 98 footprint-range, 169 not in pool,
  55 dup-uuid). Step 2: P0 check of the references, route them with v19 via gpu-run; step 3: pick ~40, freeze task.

### joint-search
- PLAN c20261010-191749: no status or count change (exploring, 4 of 9 spent toward gate 2). DECIDED: the per-board choice among placer settings by the routed result is joint-search-v2 (a search over place moves with the routed result standing in for the predictor: Method direction 3; code in router/search/); the placement line builds no copy of it and changes the placer itself. Shares: pcb-bq5 steps 1 and 1b were this line's block; the main budget is placement's again, so pcb-bq5 is deferred (note in the bead). Its step 2 is rewritten at the undefer PLAN, after place-v1's noise file (pcb-cld) and the open-connection table (pcb-cn0): 34 searches as foreground waves, the margin counted once in the time rule, spread 1 replaced, R3 read against the noise file.
- REVIEW c20261010-174734: ONE BUILDER STEP ON THE LINE (pcb-bq5 step 1, 0e491d7, bead in progress); no version scored, no History line. Counts: 3 of 9 spent toward gate 2 (2 counted, 1 pending toward joint-search-v2). STEP 1 IS NOT DONE BY ITS DONE-WHEN: THE TABLE HAS 0 OF 9 ROWS. What is there (my reads): router/search/place_search.py (189 lines: state 0 = the registered placer at spread 2, copied to OUT before any trial; trials spread 0, 3, 1, a placement with a sha already seen is dropped; each candidate is routed by a copy of the pin's command and valued by loop.value; kept only if strictly better; a trial starts only if the time left covers the longest routing seen plus its value plus 25 s; a clean state 0 returns at once), scripts/place_search_table.py, tests/test_place_search.py (7 tests; with tests/test_search_loop.py 9 pass, MY RUN). The commit touches nothing under router/place, router/fr_keepout, router/candidates or eval/ (git show --stat; router/fr_keepout against f5d8428: empty diff; the candidates file last changed at 82570db). THE TABLE RUN: launched as a background task of the session at 18:08:56 and cut when the step ended (commit 18:09:17). runs/builder/joint-search-v2 holds 2 board folders (74Logic, motor): the placements, no routed board, no log.json, newest file 18:09:06; no table.tsv; no file under runs/builder, runs/wt or runs/eval newer than 18:10; load .77 at 18:16. R1 to R4 unanswered; run card builder-bq5-01 absent. So nothing was routed to an end and there is no number, informational or other. WHY, MY SPEC: it said foreground with each call under 10 minutes, but one board can take 300 s of search plus two scorer routings of up to 300 s each, and the step also held the GPU bead's closing, the code and the tests. A 9-board table of that size is a job (tools/gpu-run: the script is committed at 0e491d7, the builder's slot is free since the GPU check ended) or a `--only` call per board with `--no-e2e` first. TWO THINGS READ IN THE CODE FOR THE NEXT SPEC: (1) every placer call's kill limit is the fixed 300 s, not the time left (place_search.py:72), so a slow trial placer could carry the command past its budget; the placer took .3 to 2.5 s on the columns' boards and about 1 to 2.5 s per call here (folder times), so no case is seen, but the spec's time item says everything ends inside the budget; (2) the table script names no CPU group (no cpu_wrap or taskset in it): beside a Referee job it needs the wrapper or the job slot. NOT CHECKED: R2 on a board whose state-0 routing ends near the stop (value() runs after it, inside the 25 s margin or not); whether the pin, run inside the placer's 300 s beside other boards of a Referee run, gives the value the scorer's own routing gives (R3's e2e columns are the first reading). pcb-h0g closed as item 0 (predictor notes).
- REVIEW c20261010-170124: no builder step on the line (the builder's step was pcb-h0g step 1, the GPU check: a measurement with no line, 14005a2). GATE 1 READING PASS, NOT DECIDED (Referee, pcb-axx step 2, 01ea92c, bead closed; scoreboard/reports/2026-10-10-joint-search-v1-e6.md and .json; History). Rule fixed in the bead before the rows: every dev-v2 and dev-v1 board has a row with T0 ok and T1 = 0, after the re-run rule. Rows (job joint-search-v1-e6-20261010-145554, router 82570db, eval cce1b7c, one run per suite): dev-v2 56 rows, T0 failures 0, shorts 0, error rows 0, mean T2 .951597, T2 = 1 on 36, clean 18; dev-v1 97 rows, 0, 0, 0, .998764 (7 real .982871, 90 synthetic 1.0), T2 = 1 on 96, clean 96. The re-run rule selected no board: nothing routed, no pinned tree, no -rr run. MY RECOUNT (one jq -s per results.jsonl): the same on rows, distinct boards, status ok, T0, T1, error rows, T2 null (0), mean T2, T2 = 1, clean, evaluator e6 on every row; longest runtime_s 264.41 and 255.751 (nothing at 265 s or more); candidate_info.moves not empty on 8 dev-v2 rows and 0 dev-v1 rows. LABEL: e6 rows read while eval/VERSION = e7; publish.status prints "informational (evaluator differs from eval/VERSION)" for both suites; they count under 6A or 6B, 6C voids them; the request's status line is open at this REVIEW, so counts stay 2 of 3 spent (0 counted, 2 pending) and the line has no best. NO VERDICT BEYOND THE GATE (one run): v21's three e6 runs give .950961 on dev-v2 (my jq, mean of per-board means), joint-search-v1 .951597: +.0006, inside the floor .005145. The Referee's table: 15 boards differ from v21's mean, 8 above, 7 below; the largest: dropbot-front-panel +.0407 (no move; v21 spread .037), deskbot +.0196 (kept move; v21 spread .0139), pwm-2420-lus -.019 (no move, v21 spread 0, on the load list), ThinkerShield +.0178 (kept move), 120-channel -.0147 (no move). THE LOOP (candidate.log, Referee): final state = state 0 on 51 of 56 dev-v2 and 97 of 97 dev-v1 boards; sets_planned 0 on 33; no sets_planned field on 15 dev-v2 boards and 1 dev-v1 board (state0_s 212.1 to 264.3: no time left; the log has no reason field); a move tried on 8, kept on 5: ThinkerShield (12 sets, 8 tried, 1 kept, 171 s), deskbot (2, 2, 1), flypi (4, 4, 1), mearm ServoPCB (3, 3, 1), prog-cc (9, 9, 1); none kept on hm-mod-rpi-rtc (4 tried), RPi_shield (2), nunchuk (26 sets, 2 tried; state 0 took 134 s). NOT IN THE REPORT, my jq of tiers.detail.deleted_copper over this run and v21's 3 A/A runs: joint-search-v1 has evaluator-deleted copper on 9 dev-v2 boards and 1 dev-v1 board (bms-c1, 5 items). 8 of the 9 had no move, and v21 has deleted copper on them in 3 of 3 runs. ThinkerShield is the ninth: 4 items deleted in 4 prune rounds, against 0 in each v21 run. Its log: state0_value shorts 0, unconnected 2, errors 0, deleted 0; moves 0 to 5 end at [0,2,0], move 6 at [0,2,1], move 7 at [0,1,1] and is kept. The loop's value is (shorts, unconnected after the evaluator's prune loop, DRC errors before pruning), router/search/loop.py:6, so it keeps a state with an error before pruning for one connection more; row T2 .9867 (v21 mean .9689), T3 1. The other way: mearm ServoPCB 0 deleted (v21 4, 4, 4) and prog-cc 0 (v21 14, 14, 14), each with a kept move and T2 equal to v21's mean; nunchuk 0 (v21 0, 5, 5), no move kept. NOT READ: which 4 items the evaluator deleted on ThinkerShield and whether the row's T3 error comes from the move; v21's T3 on these boards; whether the 33 boards with no set planned are the complete ones (36 at T2 = 1; not matched board by board). LOAD LIST (Referee, cpu.json, written before the rows): 6 dev-v2 boards started 16:07:14 to 16:18:07 (nunchuk 1.19 -> 44.06, ponchoeduciaaiot 44.06 -> 52.61, prog-cc 52.61 -> 18.72, pwm-2420-lus 18.72 -> 20.02, rotorcontrol 20.02 -> 17.33, srambo_1 17.33 -> 1.78), class neither on all (cpu_s / wall_s 1.23 to 1.95); 0 dev-v1 boards; the first window's two boards (RPi_shield, dropbot) are under 6 by the rule. Below v21's mean and on the list: pwm-2420-lus and srambo_1 (-.0126, v21 spread .0094); not run again (the rule covers T0, T1 and error rows only); no cause given. E0: a second DRC call on the 153 stored boards (17:13:18 to 17:13:28) counts 0 shorts and the row's T3 on 153; the cap per type is hit on 14 (no short type). Nothing was routed in this cycle (my find: 0 .ses, .dsn or candidate.log newer than 17:07:52 under runs/eval, runs/builder, runs/referee, runs/wt).
- REVIEW c20261010-163057: no builder step (no builder task this cycle; the builder claimed nothing, 6ae7304); no version scored; counts unchanged (2 of 3 spent, both pending), no History line. THE GATE 1 JOB ENDED exit 0 (my status call about 16:54; record runs/referee/joint-search-v1-e6/job1-record.json): dev-v2 14:55:54 to 16:28:02 (5527 s; v21 alone 4996 to 5034 s), 56 rows; dev-v1 to 16:45:47 (1064 s), 97 rows; rc 0 twice, censored none, problems none, router 82570db, eval at cce1b7c. No row read by me: the reading is pcb-axx step 2 (deferred). Two load windows sat beside its dev-v2 run (15:54 to 15:57 and 16:08 to 16:18; note below) and the dev-v1 run began at 5-minute load 4.93. Its rows carry the label e6 while the main tree's eval/VERSION is e7: read from the main tree they are "informational" (the Referee's call, pcb-y6d Part B); the release's letter decides whether they count as they are (6A, 6B) or the job runs again (6C).
- REVIEW c20261010-160200: no builder step on the line (pcb-j8g is a measurement with no line: c338f53 adds scripts/frozen_time_budget.py, a run card and a handoff, nothing under router/); no version scored; counts unchanged (2 of 3 spent, 0 counted, 2 pending); no History line. Job joint-search-v1-e6-20261010-145554 still runs (my status call about 16:19; no row read): 54 of 56 dev-v2 board folders at 16:20:21 (srambo_1 opened 16:18:07). Nothing routed this cycle (0 .ses, .dsn or candidate.log newer than 16:09:37 under runs/builder and runs/referee). PCB-J8G (builder, closed; informational; runs/builder/frozen-time-budget/rows.jsonl and report.md; the six counts recomputed by me with one jq, all equal): 168 board runs of the frozen v21 on dev-v2 (the 3 e6 A/A runs), 104 complete; 22 of 56 boards incomplete in at least one run (66 runs); 30 s or more unused in 133 of the 168 runs, but in only 31 of those 66; Freerouting's pass 1 ends by itself with connections left in 3 of 3 runs on 15 of the 22 (wavegen 25, pwm-2420-lus 13, prog-cc 8 by the report); 13 boards differ between the runs in their unconnected count, the same 13 names as the Referee's boards with T2 moved (my read of both lists). Wavegen's aa1 row equals my PLAN reading (222.06 s, 52.9 s left, pass 1 62.23 s to 25 unrouted, reroute 90.2 s 24 -> 23, fallback 62.4 s 23 -> 16, 9 deleted). From the report, not recomputed: the last gain comes from the fallback within about 1 s of the end on 14 of the 22 boards (NRC2016 among them: the fallback runs to the budget), on wavegen 16.5 s before the end (median), from pass 1 on 5 boards with 12 to 54 s after it (Aleste 53.5, nunchuk 50.5, PSLab 49.2, flypi 20.7, RPi_shield 11.9); phases that lowered the count by 0 on the incomplete boards: reroute in 31 of 66 runs (872.9 s in all, median 16.8 s), fallback in 21 (284.3 s over the 18 with seconds). Caveat (the builder's): pass 1's "after" is Freerouting's own unrouted count, not comparable with the DRC counts of later phases (NRC2016 aa1: 3 against 42). Not measured: why pass 1 ends with connections left, stitch seconds, the end second of reroute. For the third step the PLAN reads report items b and d. The table's load column showed the aa2 load window (Notes, fr-keepout). Load window beside this job (15:54:46 to 15:57:20): both CPU groups about 5 points busier in the load.tsv line of 16:01:53 (the PLAN's reading); cause not found. A SECOND, LARGER WINDOW beside the job, about 16:08 to 16:18 (load.tsv: 1-minute load 42.11, 5-minute 25.47 at 16:12:34; 2.20 and 11.05 at 16:22:53; my uptime 1.75 5.22 9.21 at 16:27:44; 2.38 at 16:03:56): over 16:01:53 to 16:22:53 each of the 32 CPUs 19 to 34% busy (average 24.5 and 24.9% against 5.6% at 15:50:53; the job's CPUs 25 to 34%), memory available 39.0 GB at 16:12:34 against 48.4 and 47.0. It spans the PLAN's end, the builder's step and the Referee's step; their commands do not explain it; cause not found (no process list open to me). In the job the 50th to 54th dev-v2 folders opened then (pwm-2420-lus 16:13:35, rotorcontrol 16:17:59, srambo_1 16:18:07). The dev-v2 run has all 56 folders since 16:23:39, the dev-v1 run's log starts 16:28:02 (dev-v2 about 92 min; v21 alone 83 to 84). For the gate 1 verdict (note on pcb-axx): the boards of both windows by their cpu.json load values before an error row, a time-limit row or a low T2 of those minutes is judged.
- REVIEW c20261010-153610: no builder step on the line (the builder's step was pcb-v9x, a measurement with no line); no version scored; counts unchanged (2 of 3 spent, 0 counted, 2 pending). Job joint-search-v1-e6-20261010-145554 still runs (status call 15:54:46, heartbeat 21 s old; no row read): 36 of 56 dev-v2 board folders at 15:55:19, still 36 at 15:59 (17 at 15:29:11). LOAD WINDOW beside it, my four uptime readings: 1.41 1.66 1.84 at 15:54:46; 13.71 6.30 3.48 at 15:57:21; 11.91 6.16 3.46 at 15:57:32; 4.35 5.13 3.34 at 15:59:04. My fit of the 1- and 5-minute values: about 13 to 15 runnable tasks from about 15:54:46 to 15:57:20, about 2 to 3 after it (the level before). In those minutes no cycle step ran but this REVIEW (rg, jq, find, sha256sum on small files); no file of the repository outside the job's worktree was written between 15:54:30 and 15:57:40 except my session file and .beads/last-touched; the Referee's step was committed at 15:54:10 (graphify log 15:54:12). In the job, by folder times only: kitspace_RPi_shield opened 15:54:52 and kitspace_dropbot-front-panel 15:55:19; which earlier boards were still running is not read. Cause NOT found. Two candidates, neither checked: the job's own processes (the loop's route moves start Freerouting again on a board; v21 alone ran at load 1.5 to 2.3 by load.tsv), or a process outside the repository (7 users logged in; ps is not open to me, /proc/pressure/cpu asked for a permission). The per-CPU line of load.tsv that covers the window is the one after 15:50:53 (see the handoff of this REVIEW). Gate 1 asks legal output only, so the window matters only if a row from these minutes is an error row or ends at its time limit: pcb-axx step 2 reads the run's cpu_s / wall_s in the job record and these times before such a row is called a failure of the route move.
- REVIEW c20261010-144258: no builder step on the line (the builder had no task); no version scored; counts unchanged (2 of 3 spent, 0 counted, 2 pending); no History line. pcb-axx STEP 1 DONE (Referee, 2f2e3d0; bead deferred until 16:56): joint-search-v1's gate 1 job joint-search-v1-e6-20261010-145554 launched 14:55:54, 2 runs of joint-search@v1-e6 (dev-v2, then dev), eval from the worktree runs/wt/joint-search-v1-e6-job1 at cce1b7c (my git rev-parse there), router_commit 82570db and CPUs 0-7,16-23 by job1.json (my jq); running at my status call 14:57 (dev-v2's first board folder 14:56:57). ONE BOARD FIRST, passed (pcbench__Neptune-Hardware_DataAcquisitionBoard, run joint-search@v1-e6-one; my jq of its row and of one-record.json): status ok, evaluator e6, T0 ok, T1 0, T2 1, T3 0, clean_pass true, 6.776 s; state0 = fr-keepout's line with fr_final.unrouted 0, moves []; record: router_pin 23 files, 0 mismatch, 0 extra, modules_in_worktree true, meta eval_commit cce1b7cd. A check, not a score, and it exercised STATE 0 ONLY: the board is complete at state 0, so the route move (reroute from the pinned tree) runs first inside the job. Two things differ from the bead's words (the Referee's finding): the run meta has no router-commit key (the record and the byte check name the commit), and the candidate log prints no module path (the modules resolve under the worktree with the same command and cwd). Machine at the launch: idle (the Referee's readings; load.tsv 14:55:53 agrees: 0.42 0.56 0.89, every CPU at 1 to 3% busy). Row field names for the verdict REVIEW: tiers.T0_integrity_ok, T1_shorts, T2_legal_completion, T3_drc_errors, tiers.evaluator; eval_commit is in the run meta, not in the row. Not checked by me: the spec file against router/candidates/joint-search.json at 82570db, loop.py:132, the canary gate's 20 of 20. Next: no routing by any role until the job's exit code; then pcb-axx step 2 (gate 1: legal output only) before any third joint-search step.
- REVIEW c20261010-100243: pcb-aji step 2 done and closed (builder, informational, 82570db). joint-search-v1 REGISTERED by the bead's rule (router/candidates/joint-search.json, version 1); no Referee result, so both steps are pending: 2 of 3 toward gate 1, 0 counted. The rule line by line, my read of the 9 rows of runs/builder/joint-search-v1/table.tsv (budget 300 s; routed about 10:08 to 10:28:20 beside the A/A job, one board at a time, CPUs 8-15,24-31 by the run card): T0 ok and shorts 0 on 9; unconnected state 0 / final on the 7 valued boards: mearm 6/6, prog-cc 1/1, flypi 1/0, ThinkerShield 3/2, nunchuk 5/5, deskbot 1/1, crossmix 0/0; DRC errors where the count is equal: 2/0, 2/0, 4/4, 0/0, 3/3; longest wall 237.0 s; both controls return state 0's file. wavegen and NRC2016 have no values (state 0 ended at 229.6 and 237.0 s, no time for a move): they hold the rule by returning state 0's file, not by a counted value. Sums: a kept move on 4 of 7 targets; unconnected 16 -> 14 over the 5 valued targets. The two T2 columns (informational, eval.metrics.tiers on state 0 and on the returned board): up on 2 boards (flypi .9912 -> 1.0, ThinkerShield .96 -> .9733), equal on 7; mearm and prog-cc have a kept move at equal T2, which by the reading fixed in my note of 10:10 means the scorer sees no change. THE LOOP HAS NO TIME ON THE TWO LOWEST BOARDS (wavegen .8973, NRC2016 .8434): state 0 takes 77% and 79% of the budget there, so v1 returns the frozen router's board. deskbot, picked as a control at T2 1.0, had 1 unconnected at state 0 (T2 .9706) and 2 moves did not close it; v21's two stored e5 runs give 1.0 and .9706 on it (my jq of both results.jsonl), so the frozen router alone differs between runs on this board and the loop's state 0 is one of its two outcomes. wavegen's state 0 took 229.6 s here against 164 and 170 s in the stored runs (another procedure; the boards ran one after another: the empty moves logs of wavegen, NRC2016 and crossmix carry their start times 10:19:05, 10:23:02 and 10:27:35): not explained. Tests: run card and close reason say pytest passed; the step changed no test file; not re-run by me beside the job. Not checked: the two sha columns (the builder's), the scorer's row for any returned board, why a move needs more than the 63 to 70 s left on wavegen and NRC2016. Next: the Referee's row for joint-search-v1 (its job slot is busy until about 14:40) before a third step.
- Hypothesis: tree search over typed moves (place, rip-up, route) with heuristics and the routed result as value
  beats a fixed pipeline; starts with rip-up and route moves on a placed dev suite (scored like a router version),
  adds place moves after placement gate 1. Kit 7's ripup-search, search (order probe) and controllers live here.
- Gate 2 milestone: written when it opens.

### predictor
- REVIEW c20261010-174734: GPU CHECK DONE, the line stays queued, no step counted on it (a measurement with no line). pcb-h0g closed in the builder's step (0e491d7; job gpu-check-20261010-173452; run card registry/runs/2026-10-10-gpu-check.json, my jq; informational): available true, device 0 gfx1100, GPU over CPU 15.6 (matmul) and 61.5 (conv), largest absolute difference GPU against CPU .001 and 6.5e-05, errors {}. By the handoff 4 "(null)" lines stand before the script's only print (out.log not read by me). The hypothesis line's "needs the GPU check" is met.
- Hypothesis: a RouteNet-style network ranks placements by routed result (mean Kendall tau-b on the Referee's
  frozen set). Gates in program.md (gate 2: tau 0.6). Needs the GPU check (pcb-h0g, waits for torch).

### own-router
- PLAN c20261009-084022: exploring -> queued (line 5: only if the inner router is the bottleneck). pcb-73y deferred.
- Hypothesis: a residual router that is legal by construction (blocker rip-up, then PathFinder) routes what
  fr-keepout leaves. It is scored as the champion followed by the line. Code lives in its own package, with pcbnew
  only through eval.kicad_py until pcb-7sc is decided. fr_keepout/gridroute.py (single-net A*) is prior art.
- Gate 1 (3 steps): legal output end to end on dev (0 T0, 0 T1, no new T3 against the champion's output).
- Gate 2 (9 steps): it routes at least 20% of the champion's unconnected real-board connections on the current
  dev suite (Referee), with no T0-T3 loss on any board and every board within 300 s.
- Gate 3 (27 steps): its best beats the champion by the Gain rules, then the hidden test says "better".
- PLAN c20261008-220311: first block = pcb-73y (2 steps: grid + A* residual stage after fr-keepout, refill + DRC,
  keep only on a better reroute._score; no rip-up yet). Ordered lhd -> qnx -> 73y -> dp5, so fr-keepout gets
  2 method steps first (Shares: at least 1 in 4, blocks of 2). Raise it to P0 when pcb-qnx closes.

### ripup-search, search, controllers
- Retired 2026-10-09 (kit 7.1): no longer listed in program.md; their ideas are parts of joint-search. No steps spent.
