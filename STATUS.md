# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261007-225319-c1: both P1 beads closed, 0 new incidents, no ops report.
- pcb-234 (builder): fr-keepout v4 drops KiCad "auto-placement-area" rule zones (all items allowed) that the DSN
  export turned into full keepouts. Informational (HEAD eval, registry/runs/2026-10-07-builder-fr-keepout-v4-01.json):
  multichannel_mixer T2 .06 -> .84 (v3 also .06 under e1, so this gain is real), mean T2 .828, T1 0, track_width 0.
  Its claimed coldfire .566 -> .77 is probably Freerouting variance: v3 got .770 under e1 too.
- pcb-92q (referee, 61 turns vs a 30 cap): v3 scored under e1, router pinned at b66262d (check_router_pin.py).
  Playbook score-candidate-release promoted (first reuse ok).

## Results (referee, e1, smoke-v1; scoreboard/reports/2026-10-07-smoke-v1-{baselines,fr-keepout,fr-keepout-v3}.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test copper texts), mean T2 0.734, clean pass 3/14,
  mean T3 62.0, 1001 vias.
- fr-keepout v3 (router b66262d): T0 failures 0, total T1 **0**, mean T2 **0.772**, clean pass 3/14 (same 3 as FR),
  mean T3 16.0, 426 vias. Below FR only on complex_hierarchy (.679 vs .688, one connection).
- v3 vs null: inconclusive, 14-0-0, T2 +0.772 [0.621, 0.896]. v3 vs FR: inconclusive, 8-5-1 (4 losses are ~1 s
  runtime), T2 +0.038 [0.013, 0.068]; all 5 gate conditions hold: first candidate to pass vs the reference.
  Smoke cannot promote (PROTOCOL §6): a dev run under e2 decides.
- fr-keepout v1 (b0a0669): mean T2 0.378 (6 boards' DSN unloadable), T1 0; vs FR reject. Superseded by v3.
- T3 left on v3: 206 of 224 are track_dangling (video 199, coldfire 7) after legalize deletions (986, 128).

## Risks
- e2 waits on the human (pcb-c80). Until it is approved, nothing can be promoted and dev baselines can't start.
- Single-seed noise: on coldfire (215 s) and video (225 s) Freerouting hits its 203 s job_timeout, so runs are
  time-bounded and probably not repeatable (builder v3 .566 vs referee v3 .770). Unmeasured. Builder deltas on
  those boards are not evidence until the spread is known.
- Candidate ids have no version (pcb-61l): evaluated.txt lists fr-keepout, yet v4 (60a3d61) is unscored.
- Dev is synthetic-heavy (90/97 boards from one family); dev sources live in git-ignored data/boards/ and any
  regeneration makes dev runs fail closed. Recommendation in pcb-c80: frozen copies under eval/suites/ (5.1 MB).
- Referee scoring runs cost 61-69 turns (~$2) even with report_candidate.py; pcb-o7f scripts the whole flow.
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.
- runs/tmp is 117 MB; deleting data needs the human, so ask when it starts to matter.
- Synthetic boards: L0/L1 declare 2 copper layers (KiCad 9 rejects F.Cu-only), planted on F.Cu only.

## Next
Next cycle (M1: measurement first, then e2 dev baselines; builder keeps working on completion).
- [human] pcb-c80: approve e2 (commit eval/VERSION), answer the RFC's 3 questions. RFC pcb-3i0: low urgency.
- [referee] score v4 (router 60a3d61) on smoke under e1, stem ...-fr-keepout-v4; pcb-o7f (script, P2) can come first.
- [referee or builder] measure run-to-run spread: 3 repeats of v4 on coldfire and video under e1 (informational
  unless referee), so later single-seed comparisons on large boards have an error bar.
- [lead] pcb-61l: pick a version convention (spec field "version" + id@commit in evaluated.txt); route by RFC.
- [builder] next completion lever: legalize leaves dangling stubs (T3 206) and deletes routed items (coldfire 128).
- After e2 approval: referee release commit, then null + Freerouting dev baselines via tools/gpu-run (~8 h/seed).
- Facts: KiCad 9.0.8; kicad-cli caps DRC at 199/type and 499 unconnected, no zone refill (pcbnew ZONE_FILLER).
