# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 now covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345; pytest 191, canaries 20/20, hashes match); no e5 rows yet. dev-v2 (56 real
boards) promotes, dev-v1 guards. One gpu-run job per role (9f1f41b).
Placement: place-v1 data = 36 boards (pcb-512 closed); pcb-bqd (drop usb_hub, 35 left) and the freeze pcb-6wn
are deferred. Placer v1 exists (pcb-g6o step 1, router/place/placer.py). Builder, informational: its own P0
check passes 35 of 35, slowest 2.6 s. Not yet checked by the Referee's scorer, not routed, HPWL not compared.
ADR-0007 amendment 1 (lead reading for the draft scorer; the human confirms it at its release): the own-frame
pad box stays as written (59 of 139 references pass, not the 61 I expected); the box cut to the board frame
(61) is not taken and goes to the human as an option in the release request.
A/A job e5-aa-j1-20261009-154227 (v16 x3 dev-v2 + dev-v1): exit 0 at 19:40, nothing published yet. Job 2 (PLAN
c193814) also carries candidate v20 (f1ef758, vias-only stitch batch) on dev-v2 and dev-v1, so pcb-wfb needs no
job of its own; then rule A and the hidden test (0 of 4 monthly runs used). Champion: fr-keepout v16 (20c48ec).
Method lines (methods.md; no change at PLAN c193814: nothing scored, no noise floor yet): fr-keepout active,
frozen after pcb-wfb and pcb-14j; placement exploring (gate 1: 0 of 3 counted, 1 step pending); 3 lines queued.

## Results (referee)
Draft placement scorer, informational, in no release (scoreboard/reports/2026-10-09-place-p0-calibration.md):
- Step 1b (both ADR-0007 readings in eval/placement.py; eval pytest 230 pass): 139 human references, 59 pass and
  80 fail (55/84 before): 5 fail -> pass, 1 pass -> fail (Photodiode_dethead, 0.034 mm2). All 36 place-v1
  references pass. KiCad-clean 88: 59 pass, 29 fail (no board area 4, outside 7, pad box 18). Reserve: 5 boards.
e3 (reference only since e4 was accepted; no e4 or e5 rows yet):
- fr-keepout v16 (20c48ec) smoke-v1, champion (scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v16-e3.md):
  n 14, T0 fail 0, T1 0, mean T2 .9095, clean 3/14, mean T3 0, 627 vias, max 249.8 s (video). Width scan 0/14.
- fr-keepout v19 (6263c98) dev-v1 (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v19-e3.md): n 97, T0 fail 0,
  T1 0, mean T2 .9986, clean 96/97 (bms-c1 has 57 unconnected), mean T3 .010, 332 vias, max 262.8 s. vs v16:
  26 W / 54 T / 17 L, 0 T0-T3 losses. T2 wins: synth-L2-1 (.929 -> 1.0) and pi-interface (.6 -> 1.0).
  Real/synth split: real (7) v19 .9805, v16 .9233, Freerouting e2 .8995; synth (90) 1.000, .9992, .9898.
- fr-keepout v16 dev-v1, champion: mean T2 .9937, clean 94/97, mean T3 .010, 332 vias, max 273.0 s.
- Real-reference audit (scoreboard/reports/2026-10-08-real-reference-audit.md, 8 boards): 1232 of 2424
  connections were lost at harvest (.kicad_pro not carried 553, fixed; ulx3s 0.19 mm cascade 394; zone strip 132).
e2 (reference only): Freerouting 2.4.1 dev-v1 mean T2 .9833, clean .897; smoke-v1 T1 2, mean T2 .7337, clean 3/14.

## Risks
- The placer takes the board-frame pad box for a part without courtyard (router/place/pcb_ops.py 46-51), the
  scorer the own-frame box: 35 of 35 is the builder's check only, until eval P0 runs on the 35 placed boards.
- place-v1 will be 35 boards after pcb-bqd, the lowest the task's rule allows ("about 40" in the plan), and the
  Referee's frozen-router re-check can only drop more. Reserve: 5 references (4 projects), never routed.
- The pad-box rule as written rejects 18 human references that KiCad passes (3 by under 0.1 mm2); the scorer's
  release request must show that count and the cut-box option. No reference exercises the keep-out rule.
- No e5 counting row yet (job 2 runs about 3.5 h; the referee's one job slot is the path to the freeze). torch missing.
  main-tree eval/ differs from e5 (aa_runs, placement.py): countable runs only from release worktrees.
- Quick runs (200 s) don't compare with dev scores (300 s). T3 counts input errors too (metrics.py reports
  input_errors but doesn't subtract them); a track under the board minimum counts twice in T3 (e4 limit).
- dev-v1 is saturated (v19 clean 96/97) and is only a guard under e5. Smoke (T2 .9095) can only reject.
  31 of 56 dev-v2 boards keep fixed input errors, so they can never be clean (T3 counts them): compare versions.
- Cost (1 day): $93 (lead 38.9, referee 38.7); referee steps run long (52 turns for 1b). DRC uses stored zone
  fills (no refill). bms-c1 uses 263-273 of 300 s. A 2nd gpu-run job per role exits 75.

## Next (PLAN c20261009-193814; method lines unchanged, nothing scored, no floor)
- [builder] pcb-g6o step 2 (P0, 2nd of the placement block): the Referee's P0 check on its 35 placed boards
  first, fix to 35 of 35, route with v19 (6263c98) in foreground batches, register placement@v1, scoring task.
- [referee] pcb-n03: (0) launch e5-aa-j2 with v20 as its last two runs (about 3.5 h), then step 2a: round-pad
  fixture and the end-to-end score code (one board, suite runner, 2 real boards). Later: 2b grid, 2c the run.
- [builder, after pcb-g6o] pcb-bqd (P1, data): drop usb_hub, min 3 free parts, 4 reserve boards (35 to 39).
- When j2 exits: pcb-2mc steps 3-4 (floors, v16 rows), pcb-wfb step 2 (v20 verdict, hidden test), pcb-14j.
- Lead: park fr-keepout (frozen) after pcb-wfb and pcb-14j, then pcb-6wn. [human] torch in pyproject.toml (pcb-h0g).
