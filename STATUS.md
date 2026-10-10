# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): end to end (schematic and starter board in, placed and routed board out); M1 covers placement too (place-v1 suite, end-to-end scorer); tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345). dev-v2 (56 real boards) promotes, dev-v1 guards. Noise floors .005 on each
group; gain bar on dev-v2: +.01 mean T2.
Champion and bar: fr-keepout v16 (20c48ec), per board the mean of its 3 A/A runs. Inner router: Freerouting 2.4.1.
v21 (router f5d8428) HAS ITS VERDICT (Referee, pcb-pfo closed, c052548): line_gain YES, rule A promote, pending the hidden test (Results). A gain: v21 is the line's best and the line's count restarts at 0 of 12 steps (W 12: 1 gain in 5 counted steps). The champion stays v16 until the hidden test "not worse" answers (pcb-t4e, Referee, open, NOT run; 0 of 4 monthly runs used). champions.json is unchanged; nothing is frozen.
Lead's checks of the verdict (REVIEW c052548): totals recomputed from the stored rows (v21 .95147, bar .93022, first run alone .95294; 0 error rows, 0 T0 failures, 0 T1 in 70 dev-v2 and 98 dev-v1 rows): the report's numbers. KiCad DRC on cat-trainer's re-run board (a copy, sha256 = the row's): 0 violations, 0 unconnected, as its row says. Most prune rounds 16 (P8000).
The task's own claim ("the fallback hands over none of its own copper that a DRC error names") is NOT shown: on NRC2016's re-run row the evaluator deleted 4 copper items in 1 round, and whose they are (the fallback's or Freerouting's) is not read. What the fix was for holds: no error row in either run. Not checked by me: decide()'s won / lost counts, the bootstrap intervals, the window run's rows.
v20 (f1ef758): no gain, rule A reject under e5 (2 evaluator error rows; RFC pcb-g5x asks how such rows count).
Placement: gate 1 passed (placement-v2, e1bac4a); gate 2 at 9 steps: 6 counted, 2 pending, so 8 spent. placement-v3 (cb429a4): no
Referee number (pcb-k9f; snoozed until about 12:30 with pcb-n03: both route, so not beside the hidden test). placement-v4 (placer option --spread 2) is NOT registered; the option stays off.
pcb-mk6 closed (builder, informational, no line: 3 runs per cell by one command, v19 300 s, v3's 12 boards, placement-v3 against --spread 2). T2 above v3 in every run: motor .826 to .836 -> .928, 74Logic .944 to .949 -> .984 to .993, 1-Wire .9375 -> .979, a123 .988 -> .994; 7 boards the same; RX5808 1.0 x3 -> .9898, .9898, 1.0.
By the reading fixed before the runs RX5808 is run-to-run variation. But with --spread 2 Freerouting's first pass leaves 1 connection on GNDA unrouted in 3 of 3 runs (v3: 0 of 3) and a second pass routes it in 1 of 3. T3 is worse in every run on 4 boards (rgb-led 6 -> 14, cat-trainer 0 -> 4, E202VAR 11 -> 14, a123 1 -> 2), better on 2 (motor 11 -> 4, 1-Wire 21 -> 11). T0 ok, T1 0 in every cell. The builder routed 05:33:31 to 05:58:41: after the re-run job's end (05:24:50) and before the Referee's step, which routed nothing.
Freeze pcb-6wn waits for fr-keepout's freeze. Scorer (pcb-n03): draft; 2c-2 deferred. Grid floor places 25 of 35 (RFC pcb-tq4). Playbook score-vs-multi-run-bar promoted to active (used for v20's and v21's verdicts).
Method lines (methods.md): fr-keepout active, freeze pending on the hidden test (0 of 12 steps since v21's gain); placement exploring (gate 2: 8 of 9 steps spent). PLAN c062026: no line changes status. The hidden test is ORDERED for this cycle's Referee step (pcb-t4e: plumbing, then the launch) and was NOT launched when this was written; before it the builder routes in the foreground (pcb-ho3, placement's 9th step). The harness reads its sides from committed files only: candidate router/candidates/fr-keepout.json@f5d8428, reference the same file @20c48ec (the task's first text named a file under runs/, which cannot be a side). eval/ at HEAD against release commit 55827e7: 14 files added, 0 modified.

## Results (referee)
e5 (release commit 55827e7), scoreboard/reports/2026-10-10-e5-champion-rows.md and 2026-10-09-e5-noise-floor.md:
- Bar, champion v16 (mean of 3 A/A runs): dev-v2 real (56) mean T2 .9302 (runs .9308 / .9294 / .9305), clean
  12 / 13 / 13, in all 3 runs 12; dev-v1 real (7) .9233, clean 5; dev-v1 synthetic (90) .9995, clean in all 3
  runs 89. T0 failures 0, shorts 0, error rows 0, 0 censored, no board at 300 s, canaries 20 of 20 per run.
- v21 (f5d8428) against the bar, first run plus one re-run of the 15 changed boards (2026-10-10-fr-keepout-v21-e5.md):
  line_gain YES (rules 1, 2 and 3), rule A PROMOTE, pending the hidden test (not run). dev-v2 real mean T2 .9515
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
- The hidden test has not run and it decides the champion: a "no" keeps v16 as champion and frozen inner router, with v21 only the line's best. How long the run takes is not measured: my estimate is 2.5 to 9 h (about 200 boards, 2 sides, 4 at a time, 300 s cap). The driver does not wait for a tools/holdout job (RFC pcb-a2u), so cycles go on beside it; my rule, a caution and not a measured limit: nothing routes while it is live. Playbook run-hidden-test is a draft whose real-run bullet has never been used.
- A promoted v21 needs its own 3-run bar and noise floor before a later version is judged (set_champion.py is single-run only). v21 is slower than v16; runtime does not gate now.
- pcb-g5x: under a raised prune cap v20's stored boards can be scored without routing, and v20 and v21 each need a verdict against a bar of that release. v21 is below v20 on mearm (.5714 against .6429, Referee rows; bar .5000).
- Load: the cause of the 28 runnable tasks beside v21's first run (03:16 to 03:32) is NOT found; by the Referee's second rows it did not change the verdict. With one row per condition, load and run-to-run variation cannot be told apart. The pressure limit .18 s per min is not calibrated.
- Placement: a P0 pass alone is not a legal placement (pad rule: the human's option at e6); the pad-box rule rejects
  18 human references KiCad passes. Grid floor: 10 of 35 boards get no placement, so gate 3 would be easy (pcb-tq4).
  Gate 2: 8 of 9 steps spent; the 9th can fall before place-v1 is released. --spread 2 costs RX5808 a connection in 2 of 3 runs and T3 on 4 boards; pcb-mk6 is the builder's table on 12 boards with inner router v19, not a Referee result. No static number separates the losing boards (pcb-spy).
- Clean ceiling unmeasured (2c-2). dev-v1 is saturated; 31 of 56 dev-v2 boards can never be clean (input errors).

## Next (PLAN c20261010-062026: the builder routes first, then the Referee launches the hidden test; nothing routes beside it)
- [builder] pcb-ho3 (P0, placement, its 9th step, the last before gate 2): route the place-v1 boards without a routed row (expected 23) with placement-v3 and --spread 2, one run per cell, v19 300 s, foreground only, at most 12 routing calls. Register placement-v4 only if no T0 or T1 failure, the T2 sum over the 35 boards is higher and no board falls by .03 or more; else register nothing. Its routing gate reads pcb-t4e's notes.
- [referee] pcb-t4e (P0, fr-keepout, in progress): release check, plumbing, then ONE bare tools/holdout run, candidate router/candidates/fr-keepout.json@f5d8428 against the same file @20c48ec, need not-worse; bd note "HIDDEN TEST LAUNCHED <id> <time>" with uptime and CPU pressure; no waiting. Later steps: one status poll each; the answer goes into the v21 report only; champions.json does not change in this task.
- [lead] REVIEW: was the run launched (the note line), and did the builder's last routing call end before it (note.txt times); pcb-ho3 is placement's 9th step, so gate 2 is due: P0 on every placement-suite board holds on the Referee's draft run of v2 and is official only on a released place-v1. Next PLAN while the run is live: only no-routing tasks for both roles. No freeze before the answer. Yes: a Referee task for v21's 3-run bar and noise floor, then park fr-keepout as the frozen inner router. No: freeze v16. Then placement active, joint-search exploring, pcb-6wn. bd undefer pcb-k9f and pcb-n03 after the answer (snoozed until about 12:30; if the run is still live then, snooze them again); pcb-k9f is retargeted to placement-v4 if it is registered.
- [human] RFC pcb-a2u (new): the driver does not see a tools/holdout job, so cycles run beside the hidden test: let it wait, keep my no-routing plan, or allow routing on the builder CPUs beside it. RFC pcb-g5x (prune cap: keep e5, or cap 200 in a new release; how the bar carries over); pcb-tq4; torch; "both runs" reading; placement gate 2 falls due at 9 builder steps (8 spent) and counts only on a released place-v1, which needs the freeze and your yes; the load of 03:16 to 03:32 beside the v21 job: `sar -q` and `sar -P ALL` for 03:10 to 03:40 would show how much and on which CPUs (my Bash needs approval for sar). Token report 10-10: lead $62 of $128.
