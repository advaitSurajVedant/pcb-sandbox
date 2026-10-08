# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e2 is in force (eval/VERSION e2, ADR-0005; approved ec94c66,
release commit 69e40e9): e1 + dev-v1 (97 boards) + zone refill op. smoke-v1 frozen, 300 s/board, champion
null-router, Freerouting 2.4.1 reference. e1 results (below) are never compared with e2 results.
Cycle 20261008-074121-c1: 2 beads closed (pcb-ahp, pcb-ee6), 0 new incidents, no ops report.
- Referee cut e2 (pcb-ahp). I checked the diff against ec94c66: score-neutral (EVALUATOR "e2", PROTOCOL text,
  README line). Release checks: 155 tests pass, canaries 17/17, 0 false positives, dev 97/97 hashes OK, fresh
  make_dev rebuild identical, restore copy 97 boards sha256-verified. eval/RELEASES has no e2 line yet, so every
  run stays informational until pcb-lx6 adds it.
- Builder shipped v13 (d273784): the reroute gate rejects any round that leaves starved_thermal (unit test).
  Informational: carte_test T2 .915, T3 0; interf_u T3 0; video .592 in 253 s. Not scored by the referee yet.

## Results (referee, e1, smoke-v1; scoreboard/reports/2026-10-07-smoke-v1-baselines.md, 2026-10-08-smoke-v1-fr-keepout-v{4..12}.md)
- fr-keepout v12 (735d2d3): mean T2 .8932, T1 0, T0 failures 0, clean 3/14, T3 .143, 629 vias. vs v11 REJECT
  (1-3-10, T2 delta -.0172, CI [-.0487, -.0004]). carte_test 15 to 53 unconnected (T2 .915 to .701): the gate took
  [0,14,1] and the 1 was starved_thermal, so the evaluator stripped the GND fill. interf_u T3 still 1 (missed).
  video 280 to 228.5 s (target met) but ran no reroute round: 571 to 594 (-.016). coldfire 267 to 232 s.
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test copper texts), mean T2 0.734, clean pass 3/14,
  mean T3 62.0, 1001 vias.
- fr-keepout v11 (a15f715), best so far: T0 failures 0, total T1 0, mean T2 **0.9105** (v10 .9092, a gain within
  noise), clean pass 3/14, mean T3 0.071 (same), 644 vias. vs null: inconclusive 14-0-0. vs FR: inconclusive
  9-5-0 (same 5 losses: T5 runtime on 3 trivial boards, wl on custom_pads_test, sonde_xilinx T2). No regressions.
- v11 vs v10: video unconnected 593 to 571 (gate uncapped); no-op skip cut trivial boards to 4-5 s (FR 3.2-3.6 s,
  T5 losses remain). v11 runtime: video 280.4 s (19.6 s margin), coldfire 266.9 s, stickhub 226 s, interf_u 177 s.
- Spread (pcb-6sh): single-run T2 deltas under **0.01** are noise (0.03 on coldfire/video if load-flagged).
- Earlier: v10 .909, v9 .908, v8 .905, v7 reject (HEAD-only op), v6 .858, v5 .853, v4 .826, v3 .772.

## Risks
- dev-v1 sources are git-ignored data/boards/ files (ADR-0005): a builder write there makes dev fail closed.
  Guard: builder rule + verified referee restore copy (runs/referee/dev-v1-sources/, SHA256SUMS).
- v13 gate is a one-type blacklist (starved_thermal), not the referee's prune + strip count that pcb-ee6 asked
  for. Another type the evaluator prunes or strips would repeat the v12 failure; watch per-board T2 drops.
- Time margin: video 253-280 s of 300 s. Dev boards larger than video could hit 300 s and lose T0.
- One-run builder checks miss gate paths (v12: carte_test 15 informational, 53 counted). Gate changes need a
  unit test on the decision; the referee run is the only proof.
- gpu-run must be called bare, for launch, --status and --report-only. Wrapped calls die or falsely say "killed" (pcb-aiy).
- Background runs (& or run_in_background) die with the session. Builder runs one board per foreground call.
- Seeds are inert (pcb-4ba): spec `seeds` lists are repeat counts. The noise comes from the wall-clock cutoff.
- Dev is synthetic-heavy (90/97 from one family): a dev promotion rests mostly on planted boards. Report the
  synth vs GitHub split next to every dev total.
- One runner slot (PCB_MAX_GPU_JOBS=1); smoke ~22 min; FR dev baseline may hold it for hours. Detached jobs that
  finish in another role's step get scoreboard/ writes reverted (pcb-kak): publish with bare --report-only.
- Lead is the costliest role ($40 of $86 list, 1 day, 55 runs). Keep reviews short. pcb-zwy scripts the compare.

## Next (PLAN c20261008-082736: publish FR dev, score v13 under e2; slot: FR dev, v13 dev, v13 smoke, FR smoke)
- Done last cycle: pcb-lx6 (e2 RELEASES line e31730f; null dev + smoke e2 published, champions.json dev-v1 =
  null) and pcb-b5e (v13 on 10 dev boards, informational: T0 ok, T1 0, max 238 s; no v14).
- [referee] pcb-w8f (P0) first: in-step wait on fr-dev-e2-20261008-082318 (59/97 at 08:27), check meta, publish,
  family split. Then launch pcb-8a7 dev detached (busy-slot launch exits 75; it does not queue).
- [referee] pcb-8a7 (P0): v13 (d273784) with --release-commit e31730f. Steps: dev launch, dev publish + smoke
  launch, smoke publish. champions.json only on a dev promote that smoke does not reject.
- [builder] pcb-axb (P1): why v13 routes 1 of 10 on pi-interface (15.7 s, not time); also xy-limit, view_screen.
  v14 only for a general cause, with a unit test; referee keeps scoring v13.
- Later: FR smoke e2 bead (after v13 smoke), pcb-zwy (compare script), pcb-0s5 (video throughput).
- [human] driver RFCs open: pcb-kak, pcb-rmi, pcb-aiy, pcb-3i0, pcb-4lv.
