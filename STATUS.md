# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345). dev-v2 (56 real boards) promotes, dev-v1 guards. Noise floors .005 on each
group, so the plateau and park rules apply; gain bar on dev-v2: +.01 mean T2. No line changes status.
The e5 bar is published: champion fr-keepout v16 (20c48ec), per board the mean of its 3 A/A runs. The Freerouting
2.5.0 check is done (pcb-14j closed): plain 2.5.0 is not better than plain 2.4.1, so the inner router stays 2.4.1.
v20 (f1ef758) has NO verdict yet. First-run rows are published; 13 of 153 boards changed (dev-v2 12, dev-v1 1).
First run, not a result: 9 boards up by more than max(.03, 3 x spread), 5 clean where v16 never was, 1 down
(NRC2016_usb_sio, an evaluator error row: see Risks). The one re-run of the 13 was launched at 01:08 (job
e5-v20-rr-20261010-010831; running at 01:20, exit code expected about 02:15); pcb-wfb step 3 is the verdict.
Hidden test: 0 of 4. Fix v21 (pcb-3yu), step 1 done; builder, informational, no routing: on v20's kept NRC2016
board the evaluator's loop needs 69 rounds (cap 30) and deletes 259 of 952 copper items on 7 nets the fallback
touched, one dangling segment per round. The change (the fallback deletes its own copper that a DRC error names)
is in router/, unversioned; its effect is not measured (step 2, with routing, at GATE OPEN). v20's fallback added
copper on 24 of 56 dev-v2 boards; DRC errors rose on 11 of them and fell on none.
Placement: gate 1 passed (placement-v2, e1bac4a); gate 2 at 9 steps: 3 counted, 2 pending. placement-v3 (cb429a4:
v2 plus --channel 1) has no Referee number (pcb-k9f: draft run on the 35 place-v1 boards; "about 40" asked).
Freeze pcb-6wn waits for fr-keepout's freeze. Scorer (pcb-n03): draft, in no release; 2c-2 (reference and grid
runs, routed) is deferred. Grid packing (the floor) places 25 of 35 boards under the strict row rule (RFC pcb-tq4).
Method lines (methods.md): fr-keepout active (0 of 11 counted, 3 pending; v20's verdict, v21, the freeze); placement exploring.

## Results (referee)
e5 (release commit 55827e7), scoreboard/reports/2026-10-10-e5-champion-rows.md and 2026-10-09-e5-noise-floor.md:
- Bar, champion v16 (mean of 3 A/A runs): dev-v2 real (56) mean T2 .9302 (runs .9308 / .9294 / .9305), clean
  12 / 13 / 13, in all 3 runs 12; dev-v1 real (7) .9233, clean 5; dev-v1 synthetic (90) .9995, clean in all 3
  runs 89. T0 failures 0, shorts 0, error rows 0, 0 censored, no board at 300 s, canaries 20 of 20 per run.
- Reference, plain Freerouting 2.4.1, ONE run: dev-v2 real .8726, clean 10 of 56, 15 shorts on 2 boards, 1 T0
  failure (an evaluator error row counted as T2 = 0, pcb-bmg); dev-v1 real .8995, clean 4 of 7; synthetic .9898,
  clean 83 of 90. Ahead of the bar by more than max(.03, 3 x spread) on 3 dev-v2 boards, the champion on 18.
- Plain Freerouting 2.5.0, 2 runs on dev-v2 (2026-10-10-freerouting-2.5.0-e5.md): NOT better than plain 2.4.1. Mean
  T2 .8459 (.8458 / .8461) against .8726, -.0267 (paired 95% -.062 to +.018); 10 boards up, 24 down; clean 5 and 5
  against 10; shorts 0 against 15; T0 failures 0 against 1; mean T3 124.9 / 124.6 against 64.1. No run on dev-v1.
- Noise floors .005 each (SE: dev-v2 real .001667, dev-v1 real 0, synthetic .000648). Noisy boards: 16 of 56 on
  dev-v2 (largest spread dropbot-front-panel .0522; 1 clean flip, tiny-8088), 1 of 97 on dev-v1 (synth-L2-1).
- DRC report cap reached on 13 dev-v2 boards and 1 dev-v1 board; T3 is a lower bound on 2 champion boards.
Draft placement scorer (e6 material), informational, in no release:
- Gate 1 run (scoreboard/reports/2026-10-09-place-v1-placement-v2-draft.md): placement-v2 (e1bac4a), place-v1
  35 boards, inner router v19 (6263c98, 300 s, seed 0): P0 fails 0, T0 fails 0, T1 0 on 35, pad conflicts 0, mean
  T2 .9878, T2 = 1 on 28, T3 = 0 on 20, clean 17 of 35, 0 censored. Grid packer alone: 25 of 35 fit.
- Step 1b (scoreboard/reports/2026-10-09-place-p0-calibration.md): 139 references, 59 pass; all 36 place-v1 pass.

## Risks
- v20's verdict can turn on an evaluator error: NRC2016_usb_sio's first run is "pruning did not converge"; e5
  counts it as a T0 failure with T2 0, the re-run rule fixed before the rows counts it in either run, and a new
  T0 failure is never a gain. The rule stays as written. The cap (30 rounds, one segment per round) is the
  evaluator's (pcb-bmg; the reference's Horticulture row is the same error); how such rows count is the human's.
- v21's cleanup has no routing run yet. Code read, effect not measured: when the fallback stops for time, it drops
  legal connections on the named nets and runs 2 DRCs in the 25 s left; the evaluator kills the run at 300 s (step 1b).
- v20's dev-v2 first run overlapped foreground batches; only the 13 changed boards are re-run (pcb-eur: no DRC JSON).
- Placement: a P0 pass alone is not a legal placement (pad rule: the human's option at e6); the pad-box rule rejects
  18 human references KiCad passes. Grid floor: 10 of 35 boards get no placement, so gate 3 would be easy (pcb-tq4).
- Clean ceiling unmeasured (2c-2). dev-v1 is saturated; 31 of 56 dev-v2 boards can never be clean (input errors).

## Next (PLAN c20261010-012331; the re-run job was still running at 01:23, no line changes status)
- [builder] pcb-3yu step 1b, NO routing: the cleanup ends in a few DRC rounds and inside its deadline; 24-board time count.
- [referee] pcb-wfb in progress: job has an exit code -> step 3 (v20's verdict); still running -> pcb-bmg. Then pcb-k9f.
- [human] RFC pcb-tq4; torch; how an evaluator error row counts (after pcb-bmg's report); "both runs" reading.
