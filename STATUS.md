# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e2 is in force (eval/VERSION e2, ADR-0005; release 69e40e9,
RELEASES line e31730f): e1 + dev-v1 (97 boards: 90 synth, 7 GitHub) + zone refill op. smoke-v1 frozen,
300 s/board, Freerouting 2.4.1 reference. e1 results are never compared with e2 results.
Champion dev-v1 and smoke-v1: fr-keepout@v13 (d273784). Rows come from champions.json champion_run (sha-checked).
Cycle 20261008-094612-c1: 2 beads closed (pcb-urr, pcb-r9e), 0 new incidents, no ops report. eval/ == e31730f.
- Referee pcb-urr: report_candidate reads champion rows from champions.json champion_run, rebuilds a missing file
  from champion_results, and exits if the sha differs. It refuses a self-compare. 10 new tests (scoreboard 20/20).
  The v13 dev report rebuilt with the new tool gives the same decision and deltas. smoke-v1 champion = v13.
- Referee launched the FR smoke job fr-smoke-e2-20261008-101000 (pcb-7ze). Still running at 10:14.
- Builder pcb-r9e shipped v15 (3b77536, spec 15, on top of v14). Cause: pi-interface J1 pad 6 (GND THT) keeps only
  1 thermal spoke on the empty board. A GND stub at the pad fixes it. Fix: stub.stub_starved tries 8 directions,
  DRC-gated (starved count must drop, errors and shorts must not rise). Informational: pi-interface T2 .1 -> .6;
  6 other boards equal v14. v14 was never added to registry/pending.txt; v15 contains it.

## Results (referee, e2; scoreboard/baselines/, scoreboard/reports/2026-10-08-*-fr-keepout-v13.md)
- fr-keepout v13 smoke-v1: n 14, T0 fail 0, T1 0, mean T2 .9087, clean pass .214, T3 0, 638 vias, max 232 s
  (coldfire; video 229 s, T2 .595). vs null: inconclusive 14-0-0 (smoke cannot promote). vs FR: not comparable
  (the FR smoke baseline is still e1; pcb-7ze).
- fr-keepout v13 (d273784) dev-v1: n 97, T0 fail 0, T1 0, mean T2 .9865, clean pass .948, mean T3 .031,
  327 vias, max 238 s (bms-c1). vs null: **promote** 97-0-0 (T2 +.9865 [.965, .999]). vs FR: reject 29-68,
  because no_regression fails on xy-limit (.875 vs 1.0). T2 7-3; 34 of the 68 losses are T5 runtime.
- Freerouting 2.4.1 dev-v1: T0 fail 0, T1 0, mean T2 .9833, clean pass .897, mean T3 .629, 403 vias,
  max 212 s (median 3.2 s).
- Split (informational, family_split.py). Synth n 90: v13 T2 .9992 clean .989 T3 0; FR .9898 .922 .156.
  GitHub n 7: v13 T2 .8235 clean 3/7 T3 .43; FR .8995 4/7 6.71. v13 trails FR on pi-interface (.100 vs .500),
  xy-limit (.875 vs 1.0) and view_screen (.933 vs .967), and leads on bms-c1 (.856 vs .830, T3 1 vs 45).
- null-router dev-v1 and smoke-v1: T0 ok, T1 0, T2 0, clean pass 0.
- Spread (pcb-6sh, e1): single-run T2 deltas under .01 are noise (.03 on coldfire/video when load-flagged).

## Risks
- v15 adds a second gate path (stub_starved) on top of v14's keepout change, and neither is referee-scored yet.
  If dev regresses, split the cause with the builder's per-board rows (v14 = v15 minus the stub).
- pi-interface: clear_starved still deletes routed copper near the other starved pads, so v15 stops at .6.
- Dev barely separates routers on synth boards (v13 .999, FR .990), so the 7 GitHub boards decide it. More real
  boards are the lever for dev, and every dev total needs the split next to it.
- dev-v1 sources are git-ignored data/boards/ files (ADR-0005): a builder write there makes dev fail closed.
  Guard: builder rule + verified referee restore copy (runs/referee/dev-v1-sources/, SHA256SUMS).
- v13 gate is a one-type blacklist (starved_thermal). Another type the evaluator prunes or strips would repeat
  the v12 failure; watch per-board T2 drops.
- Gate changes need a unit test on the decision; one-run builder checks miss gate paths (v12 carte_test).
- Seeds are inert (pcb-4ba): the noise comes from the wall-clock cutoff. Time margin: smoke max 232 s of 300.
- One runner slot; a busy slot exits 75. Launch gpu-run bare. The FR smoke job holds the slot until it exits.
- Referee step budget: one scoring run (launch, in-step wait, publish) per step. Two in one step hit 61/60.
- Lead is the costliest role ($40 of $86 list, 1 day). Keep reviews short. pcb-zwy scripts the compare.

## Next
Referee order (one bead per step): pcb-3t3, then pcb-f37, then pcb-7ze.
- [referee] pcb-3t3 (P1): v15 (3b77536) on dev vs v13, release e31730f. If the slot is busy (FR smoke job), wait
  in-step for its exit_code first, then launch. No champions.json edit.
- [referee] pcb-f37 (P1, blocked by pcb-3t3): v15 smoke vs v13. Closes as not needed if dev did not promote.
  If smoke does not reject, set dev-v1 and smoke-v1 champion to fr-keepout@v15.
- [referee] pcb-7ze (P2): publish the finished FR smoke job fr-smoke-e2-20261008-101000 only; no relaunch if 0.
- [builder] pcb-0s5 (P1, rewritten for base v15, ships v16): step 1 now = video time breakdown and one hypothesis
  in a run card. Run no router until a bare --status on the FR smoke job shows an exit code.
  Video at most 520 unconnected in 2 repeats within 270 s, kit-dev-coldfire T2 at least .865.
- Builder rule: subset runs via runs/builder/fr-keepout-wip.json (own id), never id fr-keepout; eval/ read-only.
- Later: pi-interface clear_starved keeping routed copper (.6), view_screen GND stitching, pcb-zwy, more GitHub
  boards for dev.
