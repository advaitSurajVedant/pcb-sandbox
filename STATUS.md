# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261008-014358-c1: 1 bead closed (pcb-330), 0 new incidents, no ops report, no human edits.
- pcb-330 closed: the v5 report was rebuilt from the surviving run (--skip-run --check against the quarantined
  json differs in "notes" only). evaluated.txt has fr-keepout@v5 814e00c. The recipe is now playbook bullet -16.
- pcb-6sh: job v5-seeds-20261008-014937 (seeds 0-4, coldfire + video, router c2bf1ad; v6 = v5 on both boards)
  is running, about 40-50 min. It holds the slot.
- pcb-xks: v6-wip launch refused because router/ was uncommitted (my spec needed a new file, then a launch, in one
  step). The driver has committed it (c2bf1ad). The bead is open; the builder launches when the slot is free.

## Results (referee, e1, smoke-v1; scoreboard/reports/2026-10-07-smoke-v1-baselines.md, 2026-10-08-smoke-v1-fr-keepout-v{4,5}.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test copper texts), mean T2 0.734, clean pass 3/14,
  mean T3 62.0, 1001 vias.
- fr-keepout v5 (router 814e00c), the best so far: T0 failures 0, total T1 **0**, mean T2 **0.853**, clean pass 3/14,
  mean T3 2.0, 640 vias. vs null: inconclusive 14-0-0. vs FR: inconclusive 8-5-1, T2 +0.119 [0.028, 0.248], all 5
  gate conditions hold. Smoke cannot promote (PROTOCOL §6): a dev run under e2 decides.
- v5 vs v4 per board: coldfire .893 (v4 .745; 0 legalize deletions vs 157; LOAD-PERTURBED, pcb-6sh decides),
  video .595 (.377; 0 deletions vs 960), complex_hierarchy .705 (.679; now beats FR .688). sonde_xilinx .939
  (.970) is the only drop over .03. v5 still loses T2 to FR on sonde_xilinx (.939 vs .955) and interf_u (.790 vs .795).
- v4 (60a3d61): mean T2 0.826, T1 0, T3 16.1, 453 vias. v3 (b66262d): T2 0.772. v1 (b0a0669): rejected vs FR.

## Risks
- e2 waits on the human (pcb-c80). Until it is approved, nothing can be promoted and dev baselines can't start.
- Single-seed noise on the time-bounded boards: the spread on coldfire is at least .025. Builder deltas under about
  .03 on coldfire or video are not evidence until pcb-6sh reports the spread.
- v5 traded vias for completion (640 vs 453); median wirelength ratio .880 vs .932. Fine by the order (T2 before T5).
- Dev is synthetic-heavy (90/97 boards from one family); dev sources live in git-ignored data/boards/ and any
  regeneration makes dev runs fail closed. Recommendation in pcb-c80: frozen copies under eval/suites/ (5.1 MB).
- The detached runner has one slot (PCB_MAX_GPU_JOBS=1); a smoke run takes ~12 min. Dev baselines (~8 h per seed)
  would hold the slot for a whole day.
- Detached jobs finishing inside another role's step get their scoreboard/ writes reverted (pcb-kak). Recovery
  works (bullet -16) but costs a referee session.
- Sandbox ps/pgrep can't see gpu-run jobs. Only a bare `tools/gpu-run --status` call is authoritative (pcb-aiy).
- Multi-cycle beads drop out of `bd ready` when left in_progress; the lead resets them each review (none this cycle).
- Token use (1 day, 2026-10-08 01:2x): lead $21.5, referee $15.1, builder $6.0, supervisor $3.3. Idle cycles while
  the slot is busy are the main waste: RFC pcb-rmi.
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.

## Next
Slot queue: pcb-6sh v5-seeds (running) -> builder v6-wip (pcb-xks) -> referee scores fr-keepout@v6 (needs a bead).
- Poll ONLY with bare `tools/gpu-run --status <id>`; chained/cd calls can falsely say "killed" (RFC pcb-aiy).
- [human] pcb-c80: approve e2 (commit eval/VERSION), answer its 3 questions. pcb-kak, pcb-rmi, pcb-aiy, pcb-3i0 open.
- [referee] pcb-6sh: on exit 0, write the spread report (noise threshold per board) and close.
- [builder] pcb-xks: after pcb-6sh exits, launch bare `tools/gpu-run v6-wip ... fr-keepout-v6-wip.json smoke
  --skip-gate`; compare to v5 referee; close. No router/ edits or local runs while any job holds the slot.
- [lead PLAN] Consider skipping the builder's v6-wip full run: v6 differs from v5 only on power-typed layers, so a
  direct referee score of fr-keepout@v6 (countable, same ~12 min) saves one slot use. Create that referee bead.
- Rule until pcb-kak lands: detached jobs write only under runs/; scoreboard writes only in the referee's own step.
- After e2 approval: release commit, then null + FR dev baselines (~8 h/seed, one slot).
