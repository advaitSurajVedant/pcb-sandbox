# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345). dev-v2 (56 real boards) promotes, dev-v1 guards. Noise floors .005 on each
group, so the plateau and park rules apply; gain bar on dev-v2: +.01 mean T2. No line changes status.
The e5 bar is published: champion fr-keepout v16 (20c48ec), per board the mean of its 3 A/A runs, and the plain
Freerouting 2.4.1 reference (1 run); champions.json is on e5 for dev-v2 and dev-v1.
v20 (f1ef758) has NO verdict yet. pcb-wfb step 2 is done: pairing and re-run rule copied into the report draft
before any row was read; first-run rows published; 13 of 153 boards changed (dev-v2 12, dev-v1 1, 0 synthetic).
First run, not a result: 9 boards up by more than max(.03, 3 x spread), 5 clean where v16 never was, 1 down
(NRC2016_usb_sio, an evaluator error row: see Risks). The FR 2.5.0 job ended (exit 0, 0 censored): the re-run of
the 13 (job4.json) launches in this cycle's referee step. Hidden test: 0 of 4. PLAN 005157 opened fix pcb-3yu
(v21): on NRC2016 v20's only stage beyond v16 is the grid fallback (own DRC errors 7 -> 15); a lead, not a cause.
Placement: gate 1 passed (placement-v2, e1bac4a); gate 2 at 9 steps: 3 counted, 2 pending. placement-v3 (cb429a4:
v2 plus --channel 1) has no Referee number (pcb-k9f: draft run on the 35 boards). Builder, informational (pcb-yf8):
v3's placer on 104 pool boards outside place-v1. Reference passes P0 (22): 21 placed and pass; 1 has 0 free parts
and the placer raises. Reference fails P0 (82): 58 pass; 14 no feasible cell, 9 open outlines, 1 pad-box overlap.
place-v1 data = 35 boards ("about 40" asked); freeze pcb-6wn waits for fr-keepout's freeze. Scorer (pcb-n03):
draft, in no release; 2c-2 (reference and grid runs, routed) is deferred. Grid packing (the floor) places 25 of
35 boards under the strict row rule; RFC pcb-tq4 asks the human (strict until answered).
Method lines (methods.md): fr-keepout active (0 of 11 counted, 2 pending; v21 fix, then the freeze); placement exploring.

## Results (referee)
e5 (release commit 55827e7), scoreboard/reports/2026-10-10-e5-champion-rows.md and 2026-10-09-e5-noise-floor.md:
- Bar, champion v16 (mean of 3 A/A runs): dev-v2 real (56) mean T2 .9302 (runs .9308 / .9294 / .9305), clean
  12 / 13 / 13, in all 3 runs 12; dev-v1 real (7) .9233, clean 5; dev-v1 synthetic (90) .9995, clean in all 3
  runs 89. T0 failures 0, shorts 0, error rows 0, 0 censored, no board at 300 s, canaries 20 of 20 per run.
- Reference, plain Freerouting 2.4.1, ONE run: dev-v2 real .8726, clean 10 of 56, 15 shorts on 2 boards, 1 T0
  failure (an evaluator error row counted as T2 = 0, pcb-bmg); dev-v1 real .8995, clean 4 of 7; synthetic .9898,
  clean 83 of 90. Ahead of the bar by more than max(.03, 3 x spread) on 3 dev-v2 boards, the champion on 18.
- Noise floors .005 each (SE: dev-v2 real .001667, dev-v1 real 0, synthetic .000648). Noisy boards: 16 of 56 on
  dev-v2 (largest spread dropbot-front-panel .0522; 1 clean flip, tiny-8088), 1 of 97 on dev-v1 (synth-L2-1).
- DRC report cap reached on 13 dev-v2 boards and 1 dev-v1 board; T3 is a lower bound on 2 champion boards.
Draft placement scorer (e6 material), informational, in no release:
- Gate 1 run (scoreboard/reports/2026-10-09-place-v1-placement-v2-draft.md): placement-v2 (e1bac4a), place-v1
  35 boards, inner router v19 (6263c98, 300 s, seed 0): P0 fails 0, T0 fails 0, T1 0 on 35, pad conflicts 0, mean
  T2 .9878, T2 = 1 on 28, T3 = 0 on 20, clean 17 of 35, 0 censored. Grid packer alone: 25 of 35 fit.
- Step 1b (scoreboard/reports/2026-10-09-place-p0-calibration.md): 139 references, 59 pass; all 36 place-v1 pass.

## Risks
- v20's verdict can turn on an evaluator error: NRC2016_usb_sio's first run is "pruning did not converge"
  (T0_integrity_ok true, 0 diffs; v16 .594 in 3 of 3 runs). e5 counts it as a T0 failure with T2 0, the re-run
  rule fixed before the rows says a T0 failure in either run counts, and a new T0 failure is never a gain. The
  rule stays as written. v20's copper or the evaluator's prune cap: not known (pcb-bmg, 2 cases; the reference's
  dev-v2 mean holds the other). How such a row counts is the human's decision (a new release).
- v20's dev-v2 first run overlapped foreground batches (wall 5229 s against 4333 to 4410 s); only the 13 changed
  boards are re-run. Suite runs keep no KiCad DRC JSON per board (pcb-eur).
- placement-v3's v2 column is another procedure; motor-3xdrv8833 and 74Logic end within 30 s of the 300 s budget.
- A P0 pass alone is not a legal placement (v1 overlapped pads on 6 boards); a pad rule is the human's option at
  e6. The pad-box rule as written rejects 18 human references that KiCad passes (ADR-0007 amendment 1).
- Grid floor: 10 of 35 boards get no placement (strict rule), so gate 3 would be easy (RFC pcb-tq4). Clean
  ceiling unmeasured (2c-2). dev-v1 is saturated; 31 of 56 dev-v2 boards can never be clean (input errors).

## Next (PLAN c20261010-005157)
- [referee] pcb-14j: item 0 launches v20's re-run (job4.json); then the FR 2.5.0 verdict from stored rows.
- [builder] pcb-3yu step 1, no routing: prune loop on v20's kept NRC2016 board, one fallback change; step 2 at GATE OPEN.
- [referee, next] pcb-wfb step 3 (verdict) once the re-run has an exit code, else pcb-bmg (P1); later pcb-k9f.
- [human] RFC pcb-tq4; torch; how an evaluator error row counts (after pcb-bmg's report); "both runs" reading.
