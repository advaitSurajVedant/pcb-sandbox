# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345); no e5 rows yet. dev-v2 (56 real boards) promotes, dev-v1 guards.
Placement passed gate 1 (legal output end to end) at REVIEW c212929, at 3 of 3 builder steps: placement-v2
(e1bac4a) on the 35 place-v1 boards has P0 35 of 35, no T0 or T1 failure and 0 pad conflicts (Referee draft run,
see Results). Next gate: gate 2 at 9 steps (P0 on every place-v1 board; it holds on the draft run and counts on
the released suite). 7 boards are below T2 = 1: 5 are not fully routed in 300 s (motor-3xdrv8833 46 connections
open, 74Logic 30, 3 boards 1 each); 1-Wire-Wing and rgb-led are fully routed, with copper the scorer deletes.
place-v1 data = 35 boards, "about 40" asked (pcb-bqd closed: 3 out, 2 reserve boards in, neither in a dev
suite; dropped folders moved to runs/builder/place-v1-dropped/); freeze pcb-6wn waits for fr-keepout's freeze.
Scorer (pcb-n03, 2c-1 done; 2c-2 = the reference and grid runs, routed, deferred one cycle): draft, in no release.
Grid packing (the floor) places 25 of 35 boards under the strict row rule. RFC pcb-tq4 asks the human: keep it,
or allow first fit. The strict rule stays until the answer.
A/A: jobs 1 and 2 exit 0 (job 2 seen 23:22: 6 runs done, 0 censored; v20's rows exist), nothing published yet.
Next on the freeze path: e5 floors (pcb-2mc step 3), v16 and FR 2.4.1 rows, v20's verdict, rule A, the hidden
test (0 of 4 monthly runs used), FR 2.5.0 (pcb-14j; job launched with step 3). Champion: fr-keepout v16 (20c48ec).
Method lines (methods.md): fr-keepout active, frozen after pcb-wfb and pcb-14j (nothing scored, no noise floor);
placement exploring, gate 1 passed, gate 2 at 3 of 9 steps; 3 lines queued.

## Results (referee)
Draft placement scorer (e6 material), informational, in no release:
- Gate 1 run (scoreboard/reports/2026-10-09-place-v1-placement-v2-draft.md): placement-v2 (e1bac4a), place-v1
  35 boards, inner router v19 (6263c98, 300 s, seed 0): P0 fails 0, T0 fails 0, T1 0 on 35, pad conflicts 0, mean
  T2 .9878, T2 = 1 on 28, T3 = 0 on 20, clean 17 of 35, 0 censored; placer 3.0 s at most, slowest board 271.6 s.
  Lowest T2: motor-3xdrv8833 .7487, 74Logic_SA_ADC .9219, 1-Wire-Wing .9375. Grid packer alone: 25 of 35 fit.
- Step 2a: 2 human references with v19 (300 s): P0 pass, T0 true, T1 0, T2 1.0; T3 12, 17 (fixed-part courtyards).
- Step 1b (scoreboard/reports/2026-10-09-place-p0-calibration.md): 139 references, 59 pass; all 36 place-v1 pass.
e3 (reference only since e4 was accepted; no e4 or e5 rows yet):
- fr-keepout v16 (20c48ec), champion: smoke-v1 (scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v16-e3.md) n 14,
  T0 fail 0, T1 0, mean T2 .9095, clean 3/14; dev-v1 mean T2 .9937, clean 94/97, mean T3 .010, max 273.0 s.
- fr-keepout v19 (6263c98) dev-v1 (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v19-e3.md): n 97, T0 fail 0,
  T1 0, mean T2 .9986, clean 96/97 (bms-c1 has 57 unconnected), max 262.8 s; vs v16 26 W / 54 T / 17 L, 0 T0-T3
  losses. Real (7): v19 .9805, v16 .9233, Freerouting e2 .8995; synth (90) 1.000.

## Risks
- Gate 1 rests on one draft run: one seed, foreground batches (--jobs 4, builder CPUs), not a pinned job. Enough
  for legality, not for a comparison. motor-3xdrv8833 and 74Logic end within 31 s of the 300 s budget.
- A P0 pass alone is not a legal placement: eval P0 passed placement-v1 boards with overlapping pads (6 of 35
  shorted; T1 fails them). ADR-0007 amendment 2: a pad rule is the human's option at e6. v2: 0 pad conflicts.
- Grid floor: 10 of 35 boards get no placement (strict rule), so the first champion would have 10 P0 failures
  and gate 3 would be easy for any placer that passes P0 (RFC pcb-tq4).
- Clean ceiling unmeasured: placement-v2 is clean on 17 of 35; solder_mask_bridge on 11 boards, 17 courtyard
  overlaps between fixed parts on Teensy v2, malformed_courtyard on 2 boards. Whether the references have these
  too is 2c-2's run. KiCad's report cap was reached on 8 boards (silk warnings only; the row has no flag).
- The pad-box rule as written rejects 18 human references that KiCad passes; the release request must show that
  count and the cut-box option (ADR-0007 amendment 1). No reference exercises the keep-out rule.
- No e5 counting row yet (one referee job slot; a 2nd job exits 75). Countable runs only from release worktrees.
- dev-v1 is saturated (guard only); smoke can only reject; 31 of 56 dev-v2 boards can never be clean (input errors).

## Next (PLAN c20261009-232139)
- [builder] pcb-byh P0, placement block of 2 steps: placement-v3. On motor-3xdrv8833 Freerouting leaves 60 of 195
  unrouted at its 203 s timeout (no deleted copper); the reason is open. Table placed vs reference on all 35
  first, then one change; P0 and pad check on 35 before routing; 12 boards routed (7 losers, 5 controls).
- [referee] pcb-2mc step 3 (in progress): launch pcb-14j's FR 2.5.0 job (item 0), then the e5 noise files. Later
  steps: step 4 (v16, FR 2.4.1 rows), pcb-wfb step 2, hidden test, pcb-14j step 2; pcb-n03 2c-2 (deferred +3h).
- Lead: a Referee draft run of v3 once registered; park fr-keepout (frozen) after pcb-wfb and pcb-14j.
- [human] RFC pcb-tq4 (grid floor: strict or first fit); torch (pcb-h0g waits).
