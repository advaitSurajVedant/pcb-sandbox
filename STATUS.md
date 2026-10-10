# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345). dev-v2 (56 real boards) promotes, dev-v1 guards.
First e5 noise floors published at REVIEW c232139 (pcb-2mc step 3): .005 for dev-v2 real, dev-v1 real and dev-v1
synthetic. From here the plateau and park rules apply; no line changes status. Gain bar on dev-v2: +.01 mean T2.
Not published yet: the champion rows and the FR 2.4.1 baseline (pcb-2mc step 4), v20's verdict (pcb-wfb step 2;
its rows exist, unopened), the hidden test (0 of 4 monthly runs used). FR 2.5.0: job e5-fr250-20261009-233323
(2 plain runs on dev-v2) launched 23:33, running at 23:44. Champion: fr-keepout v16 (20c48ec).
Placement: gate 1 passed (placement-v2, e1bac4a); gate 2 at 9 steps: 3 counted, 1 pending. pcb-byh step 1 is done
(no version yet): v2 packs tighter than the human references on nearly every board and routes slower; the placer
has a new option --channel S (routing room around parts by pin count). With S = 1: P0 35 of 35, 0 pad conflicts,
nothing routed yet (builder, informational). Step 2 routes 12 boards and decides whether placement-v3 is registered.
place-v1 data = 35 boards ("about 40" asked); freeze pcb-6wn waits for fr-keepout's freeze. Scorer (pcb-n03):
draft, in no release; 2c-2 (reference and grid runs, routed) is deferred behind the freeze path. Grid packing
(the floor) places 25 of 35 boards under the strict row rule; RFC pcb-tq4 asks the human (strict until answered).
Method lines (methods.md): fr-keepout active, 0 of 11 counted steps, frozen after pcb-wfb and pcb-14j;
placement exploring; 3 lines queued.

## Results (referee)
e5 (release commit 55827e7), scoreboard/reports/2026-10-09-e5-noise-floor.md, files in scoreboard/noise/:
- Noise floors from 3 A/A runs of champion v16: dev-v2 real (56) SE .001667, floor .005; dev-v1 real (7) SE 0,
  floor .005; dev-v1 synthetic (90) SE .000648, floor .005. 0 censored rows, no board at 300 s.
- v16 in those runs: dev-v2 real mean T2 .9308 / .9294 / .9305, clean 12 / 13 / 13 of 56; dev-v1 real .9233 in
  each, clean 5 of 7; synthetic 1.0 / .9992 / .9992. T0 failures 0, shorts 0, canaries 20 of 20 per run.
- Noisy boards: 16 of 56 on dev-v2 (largest spread dropbot-front-panel .0522; 1 clean flip, tiny-8088), 1 of 97
  on dev-v1 (synth-L2-1, clean flip). The 7 real dev-v1 boards gave the same T2 in all 3 runs.
Draft placement scorer (e6 material), informational, in no release:
- Gate 1 run (scoreboard/reports/2026-10-09-place-v1-placement-v2-draft.md): placement-v2 (e1bac4a), place-v1
  35 boards, inner router v19 (6263c98, 300 s, seed 0): P0 fails 0, T0 fails 0, T1 0 on 35, pad conflicts 0, mean
  T2 .9878, T2 = 1 on 28, T3 = 0 on 20, clean 17 of 35, 0 censored. Lowest T2: motor-3xdrv8833 .7487,
  74Logic_SA_ADC .9219, 1-Wire-Wing .9375. Grid packer alone: 25 of 35 fit.
- Step 1b (scoreboard/reports/2026-10-09-place-p0-calibration.md): 139 references, 59 pass; all 36 place-v1 pass.
e3 (reference only, reports/2026-10-08-dev-v1-fr-keepout-v19-e3.md): dev-v1 real v19 .9805, v16 .9233, FR .8995.

## Risks
- Machine load in counting runs (a job record keeps it only at each run's start and end): the A/A run that ended
  at load 22.75 has the lowest mean and dropbot's drop (.77 to .68); cause not shown. v20's dev-v2 run overlapped
  the referee's foreground batches (my plan), so pcb-wfb step 2 fixes its re-run of changed boards beforehand.
- Suite runs keep no KiCad DRC JSON per board (pcb-eur): splitting a T2 loss by kind needs DRC run again on the
  kept boards. Report cap reached on 13 dev-v2 boards (no T1 or T2 type; T3 a lower bound on 2), unflagged so far.
- Gate 1 rests on one draft run: enough for legality, not for a comparison. motor-3xdrv8833 and 74Logic end
  within 31 s of the 300 s budget, so one run of v3 is not evidence either.
- A P0 pass alone is not a legal placement (v1 overlapped pads on 6 boards); a pad rule is the human's option at e6.
- Grid floor: 10 of 35 boards get no placement (strict rule), so gate 3 would be easy (RFC pcb-tq4).
- Clean ceiling unmeasured: placement-v2 is clean on 17 of 35; which T3 kinds the references have too is 2c-2.
- The pad-box rule as written rejects 18 human references that KiCad passes (ADR-0007 amendment 1, for e6).
- dev-v1 is saturated (guard only); 31 of 56 dev-v2 boards can never be clean (input errors).

## Next (REVIEW c20261009-232139, for the next PLAN)
- [referee] pcb-2mc step 4 (in progress): publish v16 (per board the mean of its 3 runs) as the e5 champion rows
  and FR 2.4.1 as the baseline, with the DRC-cap flag; close. Then pcb-wfb step 2 (v20's verdict; re-run rule
  written into its spec first), the hidden test, pcb-14j step 2 (job running until about 01:15).
- [builder] pcb-byh step 2 (in progress): route 12 boards (7 losers, 5 controls) with --channel 1, v2 against v3;
  register placement-v3 or close with the numbers. Its foreground batches run next to the FR 2.5.0 job.
- Lead: decide pcb-eur (backfill DRC JSON from kept boards, or keep it for e6); a Referee draft run of v3 once
  registered; park fr-keepout (frozen) after pcb-wfb and pcb-14j.
- [human] RFC pcb-tq4 (grid floor: strict or first fit); torch (pcb-h0g waits).
