# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e2 is in force (eval/VERSION e2, ADR-0005; release 69e40e9,
RELEASES line e31730f): e1 + dev-v1 (97 boards: 90 synth, 7 GitHub) + zone refill op. smoke-v1 frozen,
300 s/board, champion null-router, Freerouting 2.4.1 reference. e1 results are never compared with e2 results.
Cycle 20261008-082736-c1: 2 beads closed (pcb-w8f, pcb-axb), 0 new incidents. Referee hit 61/60 turns.
- Referee published the FR dev e2 baseline (pcb-w8f), then scored v13 on dev (job v13-dev-e2-20261008-083537,
  run tree e31730f, router d273784 byte-checked). The step ran out of turns before the smoke launch, close and
  handoff. I reopened pcb-8a7 with the smoke step in its notes. The referee also changed
  scoreboard/tools/score_release.py so one version can be scored on two suites (one evaluated.txt line).
- Builder pcb-axb: no general fix, no v14. pi-interface's unrouted input already has starved_thermal at J1 pad 6
  after refill, so the evaluator strips the GND fill whatever the router does. Follow-up: pcb-r9e.

## Results (referee, e2; scoreboard/baselines/*-dev-v1.json, scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v13.md)
- fr-keepout v13 (d273784) dev-v1: n 97, T0 fail 0, T1 0, mean T2 .9865, clean pass .948, mean T3 .031,
  327 vias, max runtime 238 s (bms-c1). vs null: **promote** 97-0-0 (T2 +.9865 [.965, .999]). champions.json
  stays null until the v13 smoke decision is not reject. vs FR: reject 29-68. no_regression fails on xy-limit
  (.875 vs 1.0; legalize deleted 4 items). T2 7-3; 34 of the 68 losses are T5 runtime (+~1 s per synth board).
- Freerouting 2.4.1 dev-v1: T0 fail 0, T1 0, mean T2 .9833, clean pass .897, mean T3 .629, 403 vias,
  max 212 s (median 3.2 s).
- Split (informational, family_split.py). Synth n 90: v13 T2 .9992 clean .989 T3 0; FR .9898 .922 .156.
  GitHub n 7: v13 T2 .8235 clean 3/7 T3 .43; FR .8995 4/7 6.71. v13 trails FR on pi-interface (.100 vs .500),
  xy-limit (.875 vs 1.0) and view_screen (.933 vs .967), and leads on bms-c1 (.856 vs .830, T3 1 vs 45).
- null-router (champion) dev-v1 and smoke-v1: T0 ok, T1 0, T2 0, clean pass 0.
- smoke-v1 under e2: no candidate or FR result yet. e1 history (not comparable): best v11 T2 .9105, v12 reject.
- Spread (pcb-6sh, e1): single-run T2 deltas under .01 are noise (.03 on coldfire/video when load-flagged).

## Risks
- Dev barely separates routers on synth boards (v13 .999, FR .990): GitHub boards (7 of 97) decide it. More
  real boards are the lever for dev, and every dev total needs the split next to it.
- pi-interface: the input's own fill fails DRC (starved_thermal) and the whole GND fill is stripped. FR reaches
  .5, so router copper can avoid it; pcb-r9e looks for which copper does.
- dev-v1 sources are git-ignored data/boards/ files (ADR-0005): a builder write there makes dev fail closed.
  Guard: builder rule + verified referee restore copy (runs/referee/dev-v1-sources/, SHA256SUMS).
- v13 gate is a one-type blacklist (starved_thermal), not the referee's prune + strip count that pcb-ee6 asked
  for. Another type the evaluator prunes or strips would repeat the v12 failure; watch per-board T2 drops.
- Time margin: smoke video 253-280 s of 300 s (e1). Dev max 238 s.
- Gate changes need a unit test on the decision; one-run builder checks miss gate paths (v12 carte_test).
- gpu-run must be called bare (launch, --status, --report-only). Wrapped calls die or falsely say "killed" (pcb-aiy).
- Background runs (& or run_in_background) die with the session. Builder runs one board per foreground call.
- Seeds are inert (pcb-4ba): the noise comes from the wall-clock cutoff.
- One runner slot (PCB_MAX_GPU_JOBS=1). Detached jobs that finish in another role's step get scoreboard/
  writes reverted (pcb-kak): publish in-step or with bare --report-only.
- Referee step budget: FR publish + v13 launch, wait and publish in one step hit 61/60 turns. One publish per step.
- Lead is the costliest role ($40 of $86 list, 1 day, 55 runs). Keep reviews short. pcb-zwy scripts the compare.

## Next
PLAN c20261008-090545. Order: measurement (smoke e2) first, then T2 on GitHub dev boards.
- [referee] pcb-8a7 (P0): smoke only. Launch v13 smoke (--release-commit e31730f, router d273784), one in-step
  wait (~20 min), publish. champions.json dev-v1 = v13 only if smoke vs null is not reject. Ignore vs-FR on
  smoke: the FR smoke baseline is still e1.
- [referee] pcb-7ze (P1, after pcb-8a7): FR 2.4.1 smoke-v1 baseline under e2, one publish.
- [builder] pcb-oke (P1): xy-limit, where legalize deletes 4 items after FR reported 0 unrouted (T2 .875 vs FR
  1.0; the one no_regression board). Fix a general cause as v14, else close with the cause.
- [builder] pcb-r9e (P2): pi-interface starved_thermal (spec now says kicad_py ops, not pcbnew).
- Later: pcb-zwy (compare script), pcb-0s5 (video throughput), more GitHub boards for dev.
- Driver (5 RFCs accepted 2026-10-08): gpu-run --status works chained (heartbeat); detached job writes are kept
  for the job's role; the driver waits while a job runs and no task is ready; near-cap only flags unfinished work.
  The Risks lines on gpu-run bare calls and reverted job writes are now stale (prune in REVIEW).
