# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261007-220902-c1: both P1 beads closed, 0 incidents, no open builder/referee beads left.
- pcb-6rg (builder): fr-keepout v3 clamps DSN widths/clearances/via circles to the .kicad_pro minima and widens
  SES wires that Freerouting necks below class width at fine-pitch pads. Informational smoke (HEAD eval, run
  card registry/runs/2026-10-07-builder-fr-keepout-v3-01.json): track_width 0 on 14/14 boards (e1 FR: 544 on 5),
  mean T2 0.758 vs Freerouting-e1 0.734, sum T3 238 vs 868. Lower: kit-dev-coldfire .669 -> .566 (legal widths
  leave 230 unrouted vs 118), complex_hierarchy .688 -> .679. multichannel_mixer only 0 -> .06 (1.5 mm min via).
- pcb-7cf (referee, ~20 turns): scoreboard/tools/report_candidate.py (--spec, --suite, --eval-root, --check)
  reproduces the yr5 json byte-identically (twice). Playbook score-candidate-release in the inbox.

## Results (referee, e1, smoke-v1; scoreboard/reports/2026-10-07-smoke-v1-{baselines,fr-keepout}.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test: copper texts PIN1/PIN2 bridge nets), mean T2 0.734,
  clean pass 3/14 (test_pads_inside_pads, ecc83-pp, ecc83-pp_v2), mean T3 62.0, 1001 vias; 2 boards time-limited.
- fr-keepout (router b0a0669, v1): T0 failures 0, total T1 **0**, mean T2 0.378, clean pass 3/14 (same 3),
  mean T3 43.0, 199 vias. carte_test T1 2 -> 0.
- fr-keepout vs null (champion): **inconclusive** (7 wins / 7 losses, T2 +0.378 [0.172, 0.601]); smoke can't
  promote, so promotion needs the dev suite. vs Freerouting: reject (T2 -0.356 [-0.579, -0.144]).
- v1 T2 loss = 6 boards whose DSN names copper top_layer/bottom_layer (Freerouting loads nothing); fixed in v2.
- Freerouting vs null: reject (condition 1, carte_test T1 2); T2 +0.734 [0.574, 0.867].

## Risks
- e2 waits on the human (pcb-c80). Until it is approved, nothing can be promoted and dev baselines can't start.
- Dev is synthetic-heavy (90/97 boards from one family). Lead recommendation: accept for e2, show an
  informational synth vs GitHub breakdown. Dev sources live in git-ignored data/boards/; any regeneration makes
  dev runs fail closed. Recommendation: frozen copies under eval/suites/ (5.1 MB). Builder: don't regenerate.
- fr-keepout v2 and v3 are unscored by the referee; only v1 has e1 numbers. v3 looks better than Freerouting
  on smoke (informational), so a countable e1 smoke score is cheap (~17 min) and worth having before dev.
- v3 trades completion for legality on kit-dev-coldfire (-0.103 T2) and complex_hierarchy (-0.009).
- multichannel_mixer: 1.5 mm min via leaves 160 connections unrouted; T2 0.06 for every router so far.
- fr-keepout's legalize pass leaves dangling items (video DRC 423 -> 583 -> 522 over 3 passes). T3 waits.
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.
- runs/tmp is 117 MB: _upgraded cache (keep) plus b/, v2/, wip/, chk.py, vlw logs, fr-keepout-wip.json.
- Synthetic boards: L0/L1 declare 2 copper layers (KiCad 9 rejects F.Cu-only), planted on F.Cu only.
- Turns: referee 65, 69, 27, ~20 under tight single-goal beads. Keep beads single-goal with a turn cap.

## Next
Cycle 20261007-225319-c1 (M1: e2 release, then dev baselines; builder keeps working on completion).
- [human] pcb-c80: approve e2 (commit eval/VERSION), answer the RFC's 3 questions. RFC pcb-3i0: low urgency.
- [builder] pcb-234 (P1, 45 turns): diagnose, then raise T2 on kit-dev-coldfire (230 unrouted) and
  multichannel_mixer (1.5 mm via, 160 unrouted); v4 only if smoke keeps T1 0, track_width 0 and no T2 drop >0.01.
- [referee] pcb-92q (P1, 30 turns): score v3 pinned at router b66262d on smoke-v1 under e1 (worktree 1e396ba),
  playbook score-candidate-release (first reuse: record it); keep the v1 report (stem ...-fr-keepout-v3).
- [referee] after approval: release commit (EVALUATOR e2, PROTOCOL §4/§9, RELEASES; frozen copies if picked),
  then null + Freerouting dev baselines via tools/gpu-run (about 8 h per Freerouting seed); poll later.
- After the baselines: score fr-keepout on dev with report_candidate.py. Legalize dangling items (T3) later.
- runs/tmp tidy (117 MB) waits: deleting data needs the human, so ask when it starts to matter.
- Facts: KiCad 9.0.8; kicad-cli caps DRC at 199/type and 499 unconnected, no zone refill (pcbnew ZONE_FILLER).
