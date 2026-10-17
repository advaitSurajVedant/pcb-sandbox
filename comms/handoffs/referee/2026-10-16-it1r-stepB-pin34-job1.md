# Referee handoff 2026-10-16 17:44 (cycle 20261016-173116-c1)

## Done (pcb-it1r step B; task stays in progress by plan)
- eval/RELEASES: `pin34 078a9164… 078a9164… docs/PCB_PROVISIONAL_CHAMPION.md` (step A's commit). The tree rule
  reads ok as e9+h3+pin34 at that commit and in the working tree; the release tests pass.
- One board under pin v34 (runs/eval/referee-pin34-check2): kitspace_Potentiometer_mount_16LED, grid source,
  clean, router ok in 9.4 s from tree 3d4a87c37d6b-eval-ab2f80ca5219 with v34's switches on. The reference source
  is no check on rule-set boards: P0 fails on the .kicad_pro rule diff before the router runs (referee-pin34-check).
- Job 1 launched after the gate: `tools/gpu-run --status pin34-js4-20261016-174220` = joint-search@v4 (f51787f3,
  --budget-s 300 --v4) on place-v2-rs, run joint-search-v4-place-v2-rs-e9-pin34-r1, --pin-spec
  runs/referee/pcb-it1r/pin_v34.json, jobs 4, CPUs 8-15,24-31.

## Next
- Poll job 1. When it ENDS with exit 0: publish row 1 (informational, pin v34), then launch job 2 = joint-search@v5
  under the same pin (registry/runs/2026-10-16-builder-js5.json gives commit and command) = pcb-3wlk's screen
  (bar = row 1). Then placement-v4, then grid packing, one job a step. Close pcb-it1r after row 4.
- Launch recipe: copy the command from `tools/gpu-run --status pin34-js4-20261016-174220`, change the run id,
  commit and command.

Lookup order: playbooks → bd search → your memory/handoff → graphify query → do
