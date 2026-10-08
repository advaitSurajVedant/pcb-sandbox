# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e2 is in force (eval/VERSION e2, ADR-0005; release 69e40e9,
RELEASES line e31730f): e1 + dev-v1 (97 boards: 90 synth, 7 GitHub) + zone refill op. smoke-v1 frozen,
300 s/board, Freerouting 2.4.1 reference. e1 results are never compared with e2 results.
Champion dev-v1: fr-keepout@v13 (d273784), the first router champion (pcb-8a7). smoke-v1: null-router for now.
Cycle 20261008-090545-c1: 2 beads closed (pcb-8a7, pcb-oke), 1 new (pcb-urr), 0 new incidents, no ops report.
- Referee scored v13 on smoke (job v13-smoke-e2-20261008-092003, 1222 s, router pin byte-checked). Not reject, so
  champions.json dev-v1 = fr-keepout@v13. A builder 1-board run had overwritten runs/eval/fr-keepout/dev, the
  path report_candidate reads champion rows from. The referee worked around it (champion id fr-keepout@v13,
  run rebuilt and sha-checked against the published baseline). Tool fix: pcb-urr.
- Builder pcb-oke shipped v14 (commit 2c94d22). Cause: KiCad's DSN export turns Edge.Cuts holes into all-layer
  keepouts with only the DSN clearance (.2), but the edge clearance is .5. Legalize then deleted a 22.5 mm track.
  Fix: keepout.inflate_edge_keepouts. Informational: xy-limit T2 .875 -> 1.0, 6 re-checked boards unchanged.

## Results (referee, e2; scoreboard/baselines/, scoreboard/reports/2026-10-08-*-fr-keepout-v13.md)
- fr-keepout v13 smoke-v1: n 14, T0 fail 0, T1 0, mean T2 .9087, clean pass .214, T3 0, 638 vias, max 232 s
  (coldfire; video 229 s, T2 .595). vs null: inconclusive 14-0-0 (smoke cannot promote). vs FR: not comparable
  (the FR smoke baseline is still e1).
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
- Builder verification runs write runs/eval/<candidate id>/<suite> in the main tree, which is where reports read
  champion rows from. Until pcb-urr lands, the referee checks the run with runs/referee/check_champ_run.py.
- With a null smoke champion, the smoke gate cannot reject a regression from v13. Fixed by the pcb-urr decision.
- Dev barely separates routers on synth boards (v13 .999, FR .990), so the 7 GitHub boards decide it. More real
  boards are the lever for dev, and every dev total needs the split next to it.
- pi-interface: the input's own fill fails DRC (starved_thermal) and the whole GND fill is stripped. FR reaches
  .5, so router copper can avoid it; pcb-r9e looks for which copper does.
- dev-v1 sources are git-ignored data/boards/ files (ADR-0005): a builder write there makes dev fail closed.
  Guard: builder rule + verified referee restore copy (runs/referee/dev-v1-sources/, SHA256SUMS).
- v13 gate is a one-type blacklist (starved_thermal). Another type the evaluator prunes or strips would repeat
  the v12 failure; watch per-board T2 drops.
- Gate changes need a unit test on the decision; one-run builder checks miss gate paths (v12 carte_test).
- Seeds are inert (pcb-4ba): the noise comes from the wall-clock cutoff. Time margin: smoke max 232 s of 300.
- One runner slot; a busy slot exits 75. Launch gpu-run bare. Background shells die with the session.
- Referee step budget: one scoring run (launch, in-step wait, publish) per step. Two in one step hit 61/60.
- Lead is the costliest role ($40 of $86 list, 1 day). Keep reviews short. pcb-zwy scripts the compare.

## Next
PLAN c20261008-094612. Referee order (one bead per step): pcb-urr -> pcb-3t3 -> pcb-7ze publish.
- [referee] this step, pcb-urr (P1): step 1 launches the FR smoke job (pcb-7ze, bare, no wait); then the
  champion_run fix in scoreboard/ only, test in scoreboard/tests; smoke-v1 champion = v13. Publish FR only if
  the job is done by turn 35.
- [referee] next step, pcb-3t3 (P1, blocked by pcb-urr): v14 (2c94d22) dev vs v13, release e31730f, one job.
  No champions.json edit; REVIEW plans v14 smoke if dev promotes.
- [referee] pcb-7ze (P2): publish the FR smoke job (no relaunch if it exited 0).
- [builder] pcb-r9e (P1): pi-interface starved_thermal diagnosis, then v15 if a general rule. pcb-0s5 (P2) after.
- Builder rule: subset runs via runs/builder/fr-keepout-wip.json (own id), never id fr-keepout; eval/ read-only.
- Later: pcb-zwy (compare script), more GitHub boards for dev.
