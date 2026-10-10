# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345); no e5 rows yet. dev-v2 (56 real boards) promotes, dev-v1 guards.
Placement: placement@v1 is registered (pcb-g6o closed, commit bbc257e; scoring task pcb-3se deferred). Builder,
informational: the Referee's P0 check passes 35 of 35 placed boards; routed with v19 (6263c98, 300 s): T0 false
0, T1 > 0 on 6 boards, T2 = 1 on 21, mean T2 .979, T3 = 0 on 10, slowest 273 s.
Review finding: those T1 failures are not router shorts, as the builder's handoff says. All 39 are a through-hole
pad on a surface pad of another part, with no track, via or zone involved: the placement overlaps pads, and the
per-side P0 pair check passes it. As it stands placement-v1 misses gate 1 on 6 boards; 1 gate 1 step is left.
Scorer (pcb-n03 in progress; 2b grid packing and 2c the run are left): end-to-end score code exists, draft
(eval/e2e.py, eval/place_suite.py; the placer source has not run on a real board). place-v1 data = 36 boards;
pcb-bqd (drop usb_hub) open, freeze pcb-6wn deferred. Lead decision open, pcb-p73: 2 references can never be clean.
A/A: job 1 exit 0 at 19:40, nothing published yet. Job e5-aa-j2-20261009-200350 running since 20:03 (6 runs; v20
at f1ef758 on dev-v2 and dev-v1 last; exit expected about 23:35); then floors, v20's verdict, rule A and the
hidden test (0 of 4 monthly runs used). Champion: fr-keepout v16 (20c48ec).
Method lines (methods.md; no change at REVIEW c193814: nothing scored, no noise floor yet): fr-keepout active,
frozen after pcb-wfb and pcb-14j; placement exploring (gate 1: 0 of 3 counted, 2 steps pending); 3 lines queued.

## Results (referee)
Draft placement scorer, informational, in no release:
- Step 2a (referee handoff pcb-n03-2a; eval pytest 246 pass): 2 human references end to end with the pinned v19
  (6263c98, 300 s): P0 pass, T0 true, T1 0, T2 1.0; T3 12 and 17, all courtyard overlaps between fixed parts.
- Step 1b (scoreboard/reports/2026-10-09-place-p0-calibration.md): 139 human references, 59 pass and 80 fail; all
  36 place-v1 references pass. KiCad-clean 88: 59 pass, 29 fail (no board area 4, outside 7, pad box 18).
e3 (reference only since e4 was accepted; no e4 or e5 rows yet):
- fr-keepout v16 (20c48ec) smoke-v1, champion (scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v16-e3.md):
  n 14, T0 fail 0, T1 0, mean T2 .9095, clean 3/14, mean T3 0, 627 vias, max 249.8 s (video). Width scan 0/14.
- fr-keepout v19 (6263c98) dev-v1 (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v19-e3.md): n 97, T0 fail 0,
  T1 0, mean T2 .9986, clean 96/97 (bms-c1 has 57 unconnected), mean T3 .010, 332 vias, max 262.8 s. vs v16:
  26 W / 54 T / 17 L, 0 T0-T3 losses. T2 wins: synth-L2-1 (.929 -> 1.0) and pi-interface (.6 -> 1.0).
  Real/synth split: real (7) v19 .9805, v16 .9233, Freerouting e2 .8995; synth (90) 1.000, .9992, .9898.
- fr-keepout v16 dev-v1, champion: mean T2 .9937, clean 94/97, mean T3 .010, 332 vias, max 273.0 s.

## Risks
- A P0 pass is not a legal placement yet: eval P0 passes boards whose pads overlap (6 of 35 for placement-v1).
  T1 still fails them, so nothing illegal counts. Open: fix it in the placer only, or also add a pad-overlap rule
  to P0 (ADR-0007; human confirms at release). Not confirmed per board: opposite sides, or a part with no courtyard.
- place-v1: 35 boards after pcb-bqd, the lowest the rule allows; 2 can never be clean (pcb-p73) and 2
  repositories have 2 boards each, against the manifest's rule. Reserve: 5 references (4 projects), never routed.
- The pad-box rule as written rejects 18 human references that KiCad passes (3 by under 0.1 mm2); the scorer's
  release request must show that count and the cut-box option (ADR-0007 amendment 1: own-frame box as written,
  59 of 139 pass; cut to the board frame, 61). No reference exercises the keep-out rule.
- No e5 counting row yet (the referee's one job slot is the path to the freeze). torch missing. main-tree eval/
  differs from e5 (aa_runs, placement.py, e2e.py): countable runs only from release worktrees.
- Quick runs (200 s) don't compare with dev scores (300 s). T3 counts input errors, and a narrow track twice (e4).
- dev-v1 is saturated (v19 clean 96/97) and is only a guard under e5. Smoke (T2 .9095) can only reject.
  31 of 56 dev-v2 boards keep fixed input errors, so they can never be clean (T3 counts them): compare versions.
- Cost (1 day): $70 (referee 32.6, lead 27.6); referee steps run long (2a: 61 turns, its handoff says 40). DRC
  uses stored zone fills (no refill). bms-c1 uses 263-273 of 300 s. A 2nd gpu-run job per role exits 75.

## Next (REVIEW c20261009-193814; the next PLAN orders these)
- [lead] Decide pcb-p73 and the P0 pad-overlap reading before the gate 1 run and pcb-bqd are specified.
- [builder] placement step 3 (the last before gate 1): no pad overlaps across sides, as placement-v2; done when
  the 6 boards route with T1 = 0 and eval P0 still passes 35 of 35. Then pcb-bqd (data).
- [referee] pcb-n03 2b (grid packing) while j2 runs; 2c scores the newest placement version, T1 split by kind.
- When j2 exits: pcb-2mc steps 3-4 (floors, v16 rows), pcb-wfb step 2 (v20 verdict, hidden test), pcb-14j.
- Lead: park fr-keepout (frozen) after pcb-wfb and pcb-14j, then pcb-6wn. [human] torch in pyproject.toml (pcb-h0g).
