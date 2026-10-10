# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345). dev-v2 (56 real boards) promotes, dev-v1 guards. Noise floors .005 on each
group, so the plateau and park rules apply; gain bar on dev-v2: +.01 mean T2. No line changes status.
Champion and bar: fr-keepout v16 (20c48ec), per board the mean of its 3 A/A runs. Inner router: Freerouting 2.4.1.
v20 (f1ef758) has its verdict (pcb-wfb closed): NO gain, rule A reject, no hidden-test run (0 of 4 used). Its T2
is up past the threshold on 6 dev-v2 boards in both runs and down in both on none, but 2 boards have an evaluator
error row in one of their two runs and e5 counts each as a T0 failure (Results, Risks). v16 stays the line's best.
v21 (router f5d8428) is registered, NOT scored (pcb-3yu closed). Builder, informational, 12 dev-v2 boards routed once:
no timeout (wall max 264.6 s of 300), at most 19 evaluator rounds (NRC2016 56 -> 2, mearm 29 -> 2 against the v20 side
of the same run), T0 ok, 0 shorts, no T2 below the board before the fallback. Against the v20 side with the cap lifted
its T2 is lower on mearm (.643 -> .571) and NRC2016 (.795 -> .771), higher on wavegen and 120-channel, equal on 7.
Error rows (pcb-bmg closed; Referee replay, not a result): all 3 are the evaluator's 30-round cap, not the board. With
the cap lifted they end after 32, 69 and 46 rounds at T2 .9281, .8554, .9630. Release request with the human: pcb-g5x.
Placement: gate 1 passed (placement-v2, e1bac4a); gate 2 at 9 steps: 3 counted, 2 pending. placement-v3 (cb429a4)
has no Referee number (pcb-k9f). Freeze pcb-6wn waits for fr-keepout's freeze. Scorer (pcb-n03): draft, in no
release; 2c-2 deferred. Grid packing (the floor) places 25 of 35 boards under the strict row rule (RFC pcb-tq4).
Method lines (methods.md): fr-keepout active (2 of 11 steps since a gain, 3 pending; v21's score, then the freeze); placement exploring.

## Results (referee)
e5 (release commit 55827e7), scoreboard/reports/2026-10-10-e5-champion-rows.md and 2026-10-09-e5-noise-floor.md:
- Bar, champion v16 (mean of 3 A/A runs): dev-v2 real (56) mean T2 .9302 (runs .9308 / .9294 / .9305), clean
  12 / 13 / 13, in all 3 runs 12; dev-v1 real (7) .9233, clean 5; dev-v1 synthetic (90) .9995, clean in all 3
  runs 89. T0 failures 0, shorts 0, error rows 0, 0 censored, no board at 300 s, canaries 20 of 20 per run.
- v20 (f1ef758) against the bar, first run plus one re-run of the 13 changed boards (2026-10-10-fr-keepout-v20-e5.md):
  line_gain NO, rule A REJECT. dev-v2 real mean T2 .9369 (+.0066; +.01 needed). In both runs: 3 boards clean that
  v16 never had clean, none unclean; 4 boards up by .10 or more, none down. 2 new T0 failures, both error rows
  "pruning did not converge", each in one run (NRC2016_usb_sio run 1, 4_digit_hex_display run 2; their other runs
  score .8795 and .9630); a new T0 failure is never a gain. Clean in every run 16 against 12. No short in a scored row. Guard
  holds (real .9836 against .9233, synthetic +.0005). Slower: 12 of 56 dev-v2 boards tie through T3 and lose on time.
- Reference, plain Freerouting 2.4.1, ONE run: dev-v2 real .8726, clean 10 of 56, 15 shorts on 2 boards, 1 T0
  failure (an error row, pcb-bmg); dev-v1 real .8995, clean 4 of 7; synthetic .9898, clean 83 of 90.
- Plain Freerouting 2.5.0, 2 runs on dev-v2 (2026-10-10-freerouting-2.5.0-e5.md): NOT better than 2.4.1: mean T2
  .8459 against .8726 (paired 95% -.062 to +.018); 10 boards up, 24 down; clean 5 and 5 against 10; shorts 0 against 15.
- Noise floors .005 each (SE: dev-v2 real .001667, dev-v1 real 0, synthetic .000648). Noisy boards: 16 of 56 on
  dev-v2 (largest spread dropbot-front-panel .0522), 1 of 97 on dev-v1. DRC report cap reached on 13 dev-v2 boards.
Draft placement scorer (e6 material), informational, in no release:
- Gate 1 run (scoreboard/reports/2026-10-09-place-v1-placement-v2-draft.md): placement-v2 (e1bac4a), place-v1
  35 boards, inner router v19 (6263c98, 300 s, seed 0): P0 fails 0, T0 fails 0, T1 0 on 35, pad conflicts 0, mean
  T2 .9878, T2 = 1 on 28, T3 = 0 on 20, clean 17 of 35, 0 censored. Grid packer alone: 25 of 35 fit.
- Step 1b (scoreboard/reports/2026-10-09-place-p0-calibration.md): 139 references, 59 pass; all 36 place-v1 pass.

## Risks
- v21 can still get an e5 error row: it leaves Freerouting's dangling chains alone (dropbot 19, P8000 18 rounds here;
  P8000 had 30 in v20's Referee row) and the row moves between runs. 44 of 56 dev-v2 boards were not run with v21.
- Which version is ahead depends on the human's answer to pcb-g5x: under e5 v21 avoids v20's capped rows; under a raised
  cap v20's stored boards can be scored without routing, and v21 gives up T2 on mearm and NRC2016 (one run, informational).
- v20's dev-v2 first run overlapped foreground batches; only the 13 changed boards were re-run (pcb-eur: no DRC JSON).
- Placement: a P0 pass alone is not a legal placement (pad rule: the human's option at e6); the pad-box rule rejects
  18 human references KiCad passes. Grid floor: 10 of 35 boards get no placement, so gate 3 would be easy (pcb-tq4).
- Clean ceiling unmeasured (2c-2). dev-v1 is saturated; 31 of 56 dev-v2 boards can never be clean (input errors).

## Next (REVIEW c20261010-015057: for the next PLAN; no task is in progress, no line changes status)
- [referee] v21's e5 score against the v16 bar (bead to write: pcb-wfb's procedure, verdict_rerun.py; the re-run rule
  and the error-row case fixed before any row is read); the hidden test only if rule A says promote. Then pcb-k9f.
- [builder] a placement block: fr-keepout has no builder work until v21's verdict; the freeze follows that verdict.
- [human] RFC pcb-g5x (prune cap: keep e5, or cap 200 in a new release; how the bar carries over); pcb-tq4; torch; "both runs" reading.
