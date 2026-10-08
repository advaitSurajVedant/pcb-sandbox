"""Write the run card for pcb-b5e from runs/builder/dev-gh-v13/rows.txt."""
import json
import subprocess

rows = [json.loads(line) for line in open("runs/builder/dev-gh-v13/rows.txt")]
sha = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
card = dict(
    run_id="2026-10-08-builder-v13-dev-gh-01", role="builder", task="pcb-b5e",
    hypothesis="fr-keepout v13 has no T0 failure, T1>0 or runtime >270 s on the 7 GitHub dev-v1 boards "
               "plus synth L0/L1/L2 (PROTOCOL 6 condition 1 risk check)",
    commit=sha,
    config=dict(candidate="router/candidates/fr-keepout.json", spec_version=13, flags="--skip-gate"),
    dataset="eval/suites/dev.json (10 boards)", seeds=[0], budget=dict(wall_s=1800, gpu_h=0),
    used=dict(wall_s=370, gpu_h=0), outputs=["runs/builder/dev-gh-v13/"],
    informational_metrics=dict(
        rows=rows, boards_at_risk=[], max_runtime_s=max(r["runtime_s"] for r in rows),
        notes="No T0 false, no T1>0. Max runtime 237.8 s (bms-c1): 62 s under the 300 s cap, 32 s under 270. "
              "bms-c1 T2 .856, 60 unconnected, T3=1 track_dangling; pi-interface T2 .1, T3=2: incomplete "
              "but legal, not rejection conditions. No v14."),
    status="done")
json.dump(card, open("registry/runs/2026-10-08-builder-v13-dev-gh-01.json", "w"), indent=1)
