# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): end to end (schematic and starter board in, placed and routed board out); M1 covers placement too (place-v1 suite, end-to-end scorer); tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345). dev-v2 (56 real boards) promotes, dev-v1 guards. Noise floors .005 on each
group; gain bar on dev-v2: +.01 mean T2.
Champion and bar: fr-keepout v16 (20c48ec), per board the mean of its 3 A/A runs. Inner router: Freerouting 2.4.1.
v21 (router f5d8428) HAS ITS VERDICT (Referee, pcb-pfo closed, c052548): line_gain YES, rule A promote, pending the hidden test (Results). A gain: v21 is the line's best and the line's count restarts at 0 of 12 steps (W 12: 1 gain in 5 counted steps). The champion stays v16 until the hidden test "not worse" answers: LAUNCHED 2026-10-10 06:40:18 (pcb-t4e, Referee, in progress; run promote-fr-keepout-v21-20261010-064018, 209 boards, v21 at f5d8428 against v16 at 20c48ec; plumbing yes right before it), RUNNING, no answer. champions.json is unchanged; nothing is frozen.
Lead's checks of the verdict (REVIEW c052548): totals recomputed from the stored rows (v21 .95147, bar .93022, first run alone .95294; 0 error rows, 0 T0 failures, 0 T1 in 70 dev-v2 and 98 dev-v1 rows): the report's numbers. KiCad DRC on cat-trainer's re-run board (a copy, sha256 = the row's): 0 violations, 0 unconnected, as its row says. Most prune rounds 16 (P8000).
The task's own claim ("the fallback hands over none of its own copper that a DRC error names") is NOT shown: on NRC2016's re-run row the evaluator deleted 4 copper items in 1 round, and whose they are (the fallback's or Freerouting's) is not read. What the fix was for holds: no error row in either run. Not checked by me: decide()'s won / lost counts, the bootstrap intervals, the window run's rows.
v20 (f1ef758): no gain, rule A reject under e5 (2 evaluator error rows; RFC pcb-g5x asks how such rows count).
Placement: gate 1 passed (placement-v2, e1bac4a). GATE 2 IS DUE and not decided: 9 of 9 builder steps spent (6 counted, 3 pending); its condition (P0 on every place-v1 board) counts only as a Referee number on a released place-v1. No Referee number for placement-v3 (cb429a4) or v4
(pcb-k9f names v3; snoozed until about 12:30 with pcb-n03: both route, so not beside the hidden test). placement-v4 is REGISTERED (pcb-ho3 closed, c28ee7c: v3 plus placer option --spread 2), by the rule fixed before the runs.
pcb-ho3 (builder, informational; v19 300 s, 35 place-v1 boards: 12 as the mean of pcb-mk6's 3 runs, 23 in one run), recomputed by me from its table and both route.jsonl files: T0 ok, T1 0 in every row; T2 sum 34.6636 (v3) -> 34.8671 (v4), mean .9904 -> .9962; T2 = 1.0 on 28 -> 29 boards; largest drop .0068 (RX5808). Of the +.2035: motor +.099, 74Logic +.042, 1-Wire +.042, a123 +.006 (3 runs each); AVR-ISP and kitspace_aquarius reach 1.0 in one run each (no gain claimed).
Costs the rule accepted: RX5808 is complete in 3 of 3 runs under v3 and in 1 of 3 under v4; T3 worse on 5 boards (rgb-led 6 -> 14, cat-trainer 0 -> 4, E202VAR 11 -> 14, a123 1 -> 2, kitspace_aquarius 0 -> 1), better on 2 (motor, 1-Wire). The builder routed 06:29:11 to 06:35:30, before the launch. The spec's check "pytest passes" did NOT hold: tests/test_strip.py::test_manifest_schema fails (102 of 211 lines of data/manifest.jsonl lack sha256_reference and pads; not from this step; bead pcb-gu9).
Freeze pcb-6wn waits for fr-keepout's freeze. Scorer (pcb-n03): draft; 2c-2 deferred. Grid floor places 25 of 35 (RFC pcb-tq4). Playbook score-vs-multi-run-bar promoted to active (used for v20's and v21's verdicts).
Method lines (methods.md): fr-keepout active, freeze pending on the hidden test (0 of 12 steps since v21's gain); placement exploring, gate 2 due (9 of 9 steps spent): no method step until it has its Referee number. REVIEW c062026: no version scored, no line changes status. The harness reads its sides from committed files (router/candidates/fr-keepout.json@f5d8428 and @20c48ec). eval/ at HEAD is the e5 tree plus 14 added files, 0 modified; the Referee took it as the release evaluator for a yes or no. Not polled by me (the status call is the Referee's). Load beside the run at 06:42:59, this REVIEW only: 6.61, 4.16, 2.92.

## Results (referee)
e5 (release commit 55827e7), scoreboard/reports/2026-10-10-e5-champion-rows.md and 2026-10-09-e5-noise-floor.md:
- Bar, champion v16 (mean of 3 A/A runs): dev-v2 real (56) mean T2 .9302 (runs .9308 / .9294 / .9305), clean
  12 / 13 / 13, in all 3 runs 12; dev-v1 real (7) .9233, clean 5; dev-v1 synthetic (90) .9995, clean in all 3
  runs 89. T0 failures 0, shorts 0, error rows 0, 0 censored, no board at 300 s, canaries 20 of 20 per run.
- v21 (f5d8428) against the bar, first run plus one re-run of the 15 changed boards (2026-10-10-fr-keepout-v21-e5.md):
  line_gain YES (rules 1, 2 and 3), rule A PROMOTE, pending the hidden test (launched 06:40:18, no answer). dev-v2 real mean T2 .9515
  (+.0212; +.01 needed; paired 95% +.0103 to +.0347). In both runs: 3 boards clean that v16 never had clean
  (SynthDrumTrigger, cat-trainer, mini-whip), none unclean; 4 up by .10 or more (NRC2016, bypass_crossmix, cat-trainer,
  esp-leipa); 8 above their threshold, 0 below it in any run. No T0 or T1 failure, no evaluator error row (most prune
  rounds 16; v16 25). Clean in every run 16 against 12. Won / lost / tied 21 / 13 / 22 (losses: 2 on T2 inside their
  thresholds, 9 runtime, 1 T3, 1 vias). Guard holds: dev-v1 real .9829 against .9233, synthetic 1.0000 against .9995.
  4 of the 15 first-run changes did not repeat and count for nothing. The load window does not change the verdict (with the 19 window boards' second rows: line_gain yes at +.0217, rule A promote). Slower: dev-v2 run 4990 s against 4333 to 4410 s; the first run alone had .9529.
- v20 (f1ef758) against the bar (2026-10-10-fr-keepout-v20-e5.md): line_gain NO, rule A REJECT. dev-v2 real mean T2
  .9369 (+.0066; +.01 needed); 2 new T0 failures, both evaluator error rows "pruning did not converge", each in one run (NRC2016_usb_sio, 4_digit_hex_display); a new T0 failure is never a gain.
- Reference, plain Freerouting 2.4.1, ONE run: dev-v2 real .8726, clean 10 of 56, 15 shorts on 2 boards, 1 T0
  failure (an error row, pcb-bmg); dev-v1 real .8995, clean 4 of 7; synthetic .9898, clean 83 of 90.
- Plain Freerouting 2.5.0, 2 runs on dev-v2 (2026-10-10-freerouting-2.5.0-e5.md): NOT better than 2.4.1: mean T2
  .8459 against .8726 (paired 95% -.062 to +.018); 10 boards up, 24 down; clean 5 and 5 against 10; shorts 0 against 15.
- Noise floors .005 each (SE: dev-v2 real .001667, dev-v1 real 0, synthetic .000648). Noisy boards: 16 of 56 on
  dev-v2 (largest spread dropbot-front-panel .0522), 1 of 97 on dev-v1. DRC report cap reached on 13 dev-v2 boards.
Draft placement scorer (e6 material), informational, in no release:
- Gate 1 run (scoreboard/reports/2026-10-09-place-v1-placement-v2-draft.md): placement-v2 (e1bac4a), place-v1
  35 boards, inner router v19 (6263c98, 300 s, seed 0): P0 fails 0, T0 fails 0, T1 0 on 35, pad conflicts 0, mean
  T2 .9878, T2 = 1 on 28, T3 = 0 on 20, clean 17 of 35, 0 censored. Grid packer alone: 25 of 35 fit. Step 1b (scoreboard/reports/2026-10-09-place-p0-calibration.md): 139 references, 59 pass; all 36 place-v1 pass.

## Risks
- The hidden test is running and decides the champion: a "no" keeps v16 as champion and frozen inner router, with v21 only the line's best. Its run time is not measured: my estimate is 2.5 to 9 h from 06:40 (209 boards, 2 sides, 300 s cap). The driver does not wait for a tools/holdout job (RFC pcb-a2u), so cycles go on beside it; my rule, a caution and not a measured limit: nothing routes while it is live. Nobody saw whether another process routed at the launch (the Referee's pgrep sees its own namespace; load 2.28 18 s after the plumbing's routes). Whether the answer can be written into the published report with eval/ at HEAD (14 files past the release tree) is not checked. Playbook run-hidden-test is a draft; its name bullet is wrong (promote-<line>@v<N> is refused).
- A promoted v21 needs its own 3-run bar and noise floor before a later version is judged (set_champion.py is single-run only). v21 is slower than v16; runtime does not gate now.
- pcb-g5x: under a raised prune cap v20's stored boards can be scored without routing, and v20 and v21 each need a verdict against a bar of that release. v21 is below v20 on mearm (.5714 against .6429, Referee rows; bar .5000).
- Load: the cause of the 28 runnable tasks beside v21's first run (03:16 to 03:32) is NOT found; by the Referee's second rows it did not change the verdict. With one row per condition, load and run-to-run variation cannot be told apart. The pressure limit .18 s per min is not calibrated.
- Placement: a P0 pass alone is not a legal placement (pad rule: the human's option at e6); the pad-box rule rejects
  18 human references KiCad passes. Grid floor: 10 of 35 boards get no placement, so gate 3 would be easy (pcb-tq4).
  Gate 2 is due before place-v1 is released: the line waits with 3 uncounted steps and no Referee number. placement-v4 trades RX5808's completion (complete in 1 of 3 runs) for T2 on 4 incomplete boards, and costs T3 on 5: the builder's table with inner router v19, not a Referee result, and 23 boards have one run. No static number separates the losing boards (pcb-spy). The test suite has 1 failure (pcb-gu9), so "pytest passes" in a spec was no check.
- Clean ceiling unmeasured (2c-2). dev-v1 is saturated; 31 of 56 dev-v2 boards can never be clean (input errors).

## Next (REVIEW c20261010-062026: the hidden test runs since 06:40:18; nothing routes beside it)
- [referee] pcb-t4e (P0, fr-keepout, in progress): each step ONE bare `tools/holdout --status promote-fr-keepout-v21-20261010-064018` and a bd note with the time. At yes or no: hidden_test into the v21 report (decision name promote-fr-keepout-v21, candidate id beside it in the .md line), note "HIDDEN TEST ANSWERED <yes|no> <time>", close. At error: note it, launch nothing again, leave the task open. champions.json does not change in this task.
- [builder] while the run is live, only no-routing work: pcb-gu9 (the failing manifest test; 15 tool calls). No placement method step: gate 2 is due and a 10th step would pass it unjudged.
- [lead] PLAN while the run is live: bd ready must hold nothing that routes (pcb-k9f and pcb-n03 are snoozed until about 12:30: snooze them again if the run is still live); rewrite pcb-t4e's description for the poll steps (its launch steps are done); write the measured run time into memory when the run ends. No freeze before the answer. Yes: a Referee task for v21's 3-run bar and noise floor, then park fr-keepout as the frozen inner router. No: freeze v16. Then placement active, joint-search exploring, pcb-6wn; pcb-k9f retargeted to placement-v4 (the 3 pending steps count at its result).
- [human] RFC pcb-a2u: the driver does not see a tools/holdout job, so cycles run beside the hidden test (live since 06:40): let it wait, keep my no-routing plan, or allow routing on the builder CPUs beside it. RFC pcb-g5x (prune cap: keep e5, or cap 200 in a new release; how the bar carries over); pcb-tq4; torch; "both runs" reading; placement gate 2 IS due (9 of 9 builder steps spent) and counts only on a released place-v1, which needs the freeze and your yes: until then the line gets no method step; the load of 03:16 to 03:32 beside the v21 job: `sar -q` and `sar -P ALL` for 03:10 to 03:40 would show how much and on which CPUs (my Bash needs approval for sar). Token report 10-10: lead $62 of $128.
