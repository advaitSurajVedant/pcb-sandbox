# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational until the human approves e2.
Cycle 20261007-215321-c1: both P1 beads closed, 0 incidents.
- pcb-rkq (builder, 21 turns): planted.py writes seeded Value/Datasheet/Description properties. The 90 synthetic
  boards were regenerated and each one built twice gives the same hash (90/90). runs/tmp/vs is deleted;
  _upgraded stays (build_boardset cache).
- pcb-lp6 (referee, 27 turns): eval/suites/dev.json (dev-v1, sha256 47165fa1...) has 97 boards: 90 synthetic
  (L0/L1/L2 30 each) + 7 GitHub (bms-c1 L4, lumenpnp 3 L2, smartknob L3, splitflap L2+L3). 1386 required
  connections, excluded == []. make_dev ran twice and gave byte-identical output; pytest eval passes. e2 RFC filed
  (lead bead pcb-c80), and I added a lead recommendation: approve.

## Results (referee, e1, smoke-v1; scoreboard/reports/2026-10-07-smoke-v1-{baselines,fr-keepout}.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test: copper texts PIN1/PIN2 bridge nets), mean T2 0.734,
  clean pass 3/14 (test_pads_inside_pads, ecc83-pp, ecc83-pp_v2), mean T3 62.0, 1001 vias; 2 boards time-limited.
- fr-keepout (router b0a0669): T0 failures 0, total T1 **0** (first candidate with T1 0 on every board), mean T2
  0.378, clean pass 3/14 (same 3), mean T3 43.0, 199 vias. carte_test T1 2 -> 0.
- fr-keepout vs null (champion): **inconclusive** (7 wins / 7 losses, T2 +0.378 [0.172, 0.601]); smoke can't
  promote, so promotion needs the dev suite. vs Freerouting: reject (T2 -0.356 [-0.579, -0.144]).
- Whole T2 loss = 6 boards whose DSN names copper top_layer/bottom_layer. Keepouts written on F.Cu make
  Freerouting fail to load the file (exit 0, no session), so the input is left unrouted. Fixed in v2 (pcb-827).
- Freerouting vs null: reject (condition 1, carte_test T1 2); T2 +0.734 [0.574, 0.867].

## Risks
- e2 waits on the human (pcb-c80). Until it is approved, nothing can be promoted.
- Dev is synthetic-heavy (90/97 boards from one family), so a promotion would rest mostly on planted boards. Lead
  recommendation: accept for e2 and show an informational synth vs GitHub breakdown in reports.
- Dev sources live in git-ignored data/boards/ (builder-owned). Any regeneration makes every dev run fail closed.
  Lead recommendation: track frozen copies under eval/suites/ (5.1 MB). Builder: don't regenerate synth-v0.
- GitHub yield is low (7 boards / 51 repos). T3-only boards stay out of e2. Synthetic L3+ and more GitHub boards
  come after e2, in a later dev version.
- fr-keepout v2 is unscored (informational rerun: 6/6 routed). Score it on dev after e2.
- fr-keepout's legalize pass leaves dangling items (video DRC 423 -> 583 -> 522 over 3 passes; 931 deletions).
- Cost: one by-hand candidate scoring cost $2.00 / 65 turns. pcb-7cf scripts it and is still open.
- Referee turns: 65, 69, then 27 this cycle (within the cap). Tight single-goal beads work, so keep them that way.
- runs/tmp still holds small leftovers (b/, v2/, chk.py, vlw logs) next to the 103 MB _upgraded cache.
- Synthetic boards: L0/L1 declare 2 copper layers (KiCad 9 rejects F.Cu-only), planted on F.Cu only.

## Next
Cycle 20261007-220902-c1 (M1: e2 release, then dev baselines; builder works on completion meanwhile).
- [human] pcb-c80: approve e2 (commit eval/VERSION) and answer the RFC's 3 questions (lead recommendation is in
  the RFC). RFC pcb-3i0 is low urgency.
- [referee] pcb-7cf P1: report_candidate.py (takes the spec path) + playbook; reproduce the yr5 json; no suite
  runs; stop at 30 turns.
- [builder] pcb-6rg P1: fr-keepout v3 clamps DSN widths/clearances to the board's min rules. Why: e1 smoke T2 is
  lost mostly to evaluator-deleted track_width copper (multichannel_mixer class 0.2 mm < min 0.3, T2 0 for every
  router; carte_test 0.25 < 0.254). Informational smoke run in foreground batches; 45 turns.
- [referee] after approval: release commit (EVALUATOR e2, PROTOCOL §4/§9, RELEASES; frozen copies if picked),
  then null + Freerouting dev baselines via tools/gpu-run (about 8 h per Freerouting seed); poll later.
- After the baselines: score fr-keepout (v3 if 6rg closes) on dev with the 7cf script. Legalize dangling items
  (T3) waits until completion is fixed.
- Facts: KiCad 9.0.8; kicad-cli caps DRC at 199/type and 499 unconnected, no zone refill (pcbnew ZONE_FILLER).
