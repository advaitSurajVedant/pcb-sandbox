"""One-off: stamp fr-keepout v5, append pending, write run card (pcb-260)."""
import json

p = 'router/candidates/fr-keepout.json'
d = json.load(open(p))
d['version'] = 5
d['note'] = ("v5 (pcb-260): Freerouting runs with fanout skipped (no_fanout default; its fanout phase took "
             "100-150 s of the budget on coldfire/video so no routing pass finished). " + d['note'])
json.dump(d, open(p, 'w'))
open('registry/pending.txt', 'a').write('fr-keepout@v5\n')
c = dict(
    run_id="2026-10-08-builder-v5-smoke-01", role="builder", task="pcb-260",
    hypothesis="Skipping Freerouting fanout (no_fanout) lets routing passes run within job_timeout, raising T2 "
               "on coldfire and video without hurting other boards.",
    commit="7e4a0ce",
    config=dict(router="fr-keepout v5 (no_fanout default)", evaluator="HEAD eval, --skip-gate, informational"),
    dataset="smoke-v1 (14 boards)", seeds=[0], budget=dict(wall_s=3000, gpu_h=0), used=dict(wall_s=1500, gpu_h=0),
    outputs=["runs/builder/v5-smoke/results.jsonl", "scripts/cmp_v5.py", "runs/jobs/v5-smoke-20261008-010445"],
    informational_metrics={
        "mean T2 v5 vs v4 referee": [0.853, 0.826], "T0 failures": 0, "T1 total": 0,
        "coldfire T2 v4,v5": [0.745, 0.893], "video T2 v4,v5": [0.377, 0.594],
        "sonde_xilinx T2 v4,v5": [0.970, 0.939], "clean": "3/14", "mean T3 v4,v5": [16.1, 2.0]},
    notes="Single rep (lead plan dropped extra reps). Strict bead gate 'no other board drops >.03' marginally "
          "missed by sonde_xilinx (-0.0303, 1 of 33 nets); lead criterion (mean T2 > .826, T0/T1 0) met.",
    status="done")
json.dump(c, open('registry/runs/2026-10-08-builder-v5-smoke-01.json', 'w'), indent=1)
