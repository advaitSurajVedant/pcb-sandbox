# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345). dev-v2 (56 real boards) promotes, dev-v1 guards. Noise floors .005 on each
group, so the plateau and park rules apply; gain bar on dev-v2: +.01 mean T2. No line changes status.
The e5 bar is published (pcb-2mc closed): champion fr-keepout v16 (20c48ec), per board the mean of its 3 A/A
runs, and the plain Freerouting 2.4.1 reference (1 run); champions.json is on e5 for dev-v2 and dev-v1.
Not published yet: v20's verdict (pcb-wfb step 2; its rows exist, unopened), the hidden test (0 of 4 monthly runs
used), FR 2.5.0 (pcb-14j step 2; job e5-fr250-20261009-233323, 2 plain runs on dev-v2, running at this REVIEW).
Placement: gate 1 passed (placement-v2, e1bac4a); gate 2 at 9 steps: 3 counted, 2 pending. placement-v3 is
registered (pcb-byh closed): v2 plus --channel 1 (routing room around parts by pin count). Builder, informational,
one run: P0 35 of 35, 0 pad conflicts; of 12 routed boards, 2 of the 7 below T2 = 1 reach 1.0, the 5 controls
stay at 1.0, no T0 or T1 failure. No Referee number on v3 yet.
place-v1 data = 35 boards ("about 40" asked); freeze pcb-6wn waits for fr-keepout's freeze. Scorer (pcb-n03):
draft, in no release; 2c-2 (reference and grid runs, routed) is deferred. Grid packing (the floor) places 25 of
35 boards under the strict row rule; RFC pcb-tq4 asks the human (strict until answered).
Method lines (methods.md): fr-keepout active (0 of 11 counted, frozen after pcb-wfb and pcb-14j); placement exploring.

## Results (referee)
e5 (release commit 55827e7), scoreboard/reports/2026-10-10-e5-champion-rows.md and 2026-10-09-e5-noise-floor.md:
- Bar, champion v16 (mean of 3 A/A runs): dev-v2 real (56) mean T2 .9302 (runs .9308 / .9294 / .9305), clean
  12 / 13 / 13, in all 3 runs 12; dev-v1 real (7) .9233, clean 5; dev-v1 synthetic (90) .9995, clean in all 3
  runs 89. T0 failures 0, shorts 0, error rows 0, 0 censored, no board at 300 s, canaries 20 of 20 per run.
- Reference, plain Freerouting 2.4.1, ONE run: dev-v2 real .8726, clean 10 of 56, 15 shorts on 2 boards, 1 T0
  failure (an evaluator error row counted as T2 = 0, pcb-bmg); dev-v1 real .8995, clean 4 of 7; synthetic .9898,
  clean 83 of 90. Ahead of the bar by more than max(.03, 3 x spread) on 3 dev-v2 boards (PSLab +.129, wavegen
  +.066, 120-channel-test-board +.043; none clean on either side); the champion is ahead on 18. A lead only.
- Noise floors .005 each (SE: dev-v2 real .001667, dev-v1 real 0, synthetic .000648). Noisy boards: 16 of 56 on
  dev-v2 (largest spread dropbot-front-panel .0522; 1 clean flip, tiny-8088), 1 of 97 on dev-v1 (synth-L2-1).
- DRC report cap reached on 13 dev-v2 boards and 1 dev-v1 board (no unconnected, short or clearance type); T3 is
  a lower bound on 2 champion boards (badge2016, karabas-nano). Every row carries drc_capped and t3_lower_bound.
Draft placement scorer (e6 material), informational, in no release:
- Gate 1 run (scoreboard/reports/2026-10-09-place-v1-placement-v2-draft.md): placement-v2 (e1bac4a), place-v1
  35 boards, inner router v19 (6263c98, 300 s, seed 0): P0 fails 0, T0 fails 0, T1 0 on 35, pad conflicts 0, mean
  T2 .9878, T2 = 1 on 28, T3 = 0 on 20, clean 17 of 35, 0 censored. Lowest T2: motor-3xdrv8833 .7487,
  74Logic_SA_ADC .9219, 1-Wire-Wing .9375. Grid packer alone: 25 of 35 fit.
- Step 1b (scoreboard/reports/2026-10-09-place-p0-calibration.md): 139 references, 59 pass; all 36 place-v1 pass.
e3 (reference only, reports/2026-10-08-dev-v1-fr-keepout-v19-e3.md): dev-v1 real v19 .9805, v16 .9233, FR .8995.

## Risks
- The reference's dev-v2 mean holds one evaluator error row scored 0 ("pruning did not converge", pcb-bmg): fair
  or an evaluator limit is not known; a fix is an RFC and a new release. FR 2.5.0's rows may carry it too.
- v20 has nothing to be paired with yet: the bar is a 3-run mean, report_candidate.py pairs with one run. Its
  dev-v2 run also overlapped foreground batches (load is kept only at a run's start and end): fixed re-run rule.
- placement-v3's v2 column is another procedure (the Referee's draft run; the same-command v2 routes were not
  run). motor-3xdrv8833 and 74Logic end within 30 s of the 300 s budget: their rises are not evidence. Why
  1-Wire, a123 and rgb-led stay below T2 = 1 is the builder's guess.
- Suite runs keep no KiCad DRC JSON per board (pcb-eur): splitting a T2 loss by kind needs DRC run again.
- A P0 pass alone is not a legal placement (v1 overlapped pads on 6 boards); a pad rule is the human's option at
  e6. The pad-box rule as written rejects 18 human references that KiCad passes (ADR-0007 amendment 1).
- Grid floor: 10 of 35 boards get no placement (strict rule), so gate 3 would be easy (RFC pcb-tq4). Clean
  ceiling unmeasured (2c-2). dev-v1 is saturated; 31 of 56 dev-v2 boards can never be clean (input errors).

## Next (for the PLAN after REVIEW c234745)
- [referee] pcb-wfb step 2 (v20's verdict): name the pairing (the bar rows) in its spec first; make it the only
  in_progress referee bead; hidden test if rule A says promote. Then pcb-14j step 2 once the job has ended.
- [referee] new: a draft run of placement-v3 on all 35 boards with the procedure of v2's draft run. [builder] no
  foreground routing beside v20's re-run job. [human] RFC pcb-tq4; torch; pcb-wfb's "both runs" reading.
