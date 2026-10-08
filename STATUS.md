# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. M1 still lacks a dev suite. Synthetic L0-L2: 90 boards ready
(informational). eval/ has a 'refill' op beyond the release, so HEAD runs stay informational until e2.
Cycle 20261007-205022-c1: pcb-vlw closed with a shortfall: 51 repos gave 7 boards from 4 families (bms-c1 L4,
lumenpnp 3 L2, smartknob L3, splitflap L2+L3) plus 3 T3-only boards. pcb-827 closed (fr-keepout v2, informational:
6/6 boards routed). pcb-lp6 is blocked: synthetic boards build nondeterministically (fix: pcb-rkq).

## Results (referee, e1, smoke-v1; scoreboard/reports/2026-10-07-smoke-v1-{baselines,fr-keepout}.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test: copper texts PIN1/PIN2 bridge nets), mean T2 0.734,
  clean pass 3/14 (test_pads_inside_pads, ecc83-pp, ecc83-pp_v2), mean T3 62.0, 1001 vias; 2 boards time-limited.
- fr-keepout (router b0a0669): T0 failures 0, total T1 **0** (first candidate with T1 0 on every board), mean T2
  0.378, clean pass 3/14 (same 3), mean T3 43.0, 199 vias. carte_test T1 2 -> 0.
- fr-keepout vs null (champion): **inconclusive** (7 wins / 7 losses, T2 +0.378 [0.172, 0.601]); smoke can't
  promote, so promotion needs the dev suite. vs Freerouting: reject (T2 -0.356 [-0.579, -0.144]).
- Whole T2 loss = 6 boards whose DSN names copper top_layer/bottom_layer. Keepouts written on F.Cu make
  Freerouting fail to load the file (exit 0, no session), so the input is left unrouted. Bug pcb-827.
- Freerouting vs null: reject (condition 1, carte_test T1 2); T2 +0.734 [0.574, 0.867].

## Risks
- Dev suite blocked: planted.py writes only the "Reference" property, so KiCad adds Value/Datasheet/Description
  with random uuids on load and all 90 synthetic boards hash differently on every build. make_dev now builds twice
  and excludes unstable boards; without pcb-rkq, dev would hold only the 7 GitHub boards.
- GitHub yield is low (7 boards / 51 repos; 29 had no pcb). Lead decision: T3-only boards stay out of e2 (their
  inputs carry DRC errors, which muddles T3); more synthetic levels (L3+) come after e2.
- fr-keepout v2 is unscored (informational rerun only). Rescore it on dev after e2, not on smoke under e1 (smoke
  can't promote).
- fr-keepout's legalize pass leaves dangling items (video DRC 423 -> 583 -> 522 over 3 passes; 931 deletions).
- Any edit to a tracked file under eval/ makes runs informational until e2 (refill op, make_dev already differ).
- runs/tmp: vlw clones deleted, but a Vectorscope clone (runs/tmp/vs, 172 MB) and _upgraded (103 MB) remain.
- Incidents: none this cycle (54 total). RFC pcb-3i0 is low urgency.
- Cost: one by-hand candidate scoring cost $2.00 / 65 turns; pcb-7cf scripts it. Timed-out steps record no cost.
- Synthetic boards: L0/L1 declare 2 copper layers (KiCad 9 rejects F.Cu-only), planted on F.Cu only.

## Next
Plan for cycle 20261007-215321-c1 (M1: dev suite, then e2). Unchanged from review-c7; nothing ran in between.
- [builder] pcb-rkq P1: seeded uuids for Value/Datasheet/Description in planted.py, regenerate 90 boards,
  two-build hash test; delete runs/tmp/vs (+ _upgraded if unused). No eval/ edits. 25 turns.
- [referee] pcb-lp6 P1 if rkq is closed: make_dev twice (sha256 equal, excluded == []), pytest eval, file the e2
  RFC from runs/referee/e2-rfc-draft.md (dev = 90 synth + 7 GitHub; T3-only excluded) + lead bead. 20 turns.
- [referee] otherwise pcb-7cf P2: report_candidate.py + playbook; reproduce the yr5 json; no suite runs; stop at 30.
- Referee overran its cap twice in a row (65, 69 turns): a third overrun means I split beads smaller.
- [human] after the e2 RFC: approve release e2. RFC pcb-3i0 is low urgency.
- After e2: null + Freerouting dev baselines (gpu-run), then score fr-keepout v2 on dev with the 7cf script.
- Specs: never name an RFC file in a bead; never offer pcbnew outside eval/kicad_py.py. Facts: KiCad 9.0.8;
  kicad-cli caps DRC at 199/type and 499 unconnected; kicad-cli has no zone refill (pcbnew's ZONE_FILLER does).
