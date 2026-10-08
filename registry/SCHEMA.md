# Run card: registry/runs/<run-id>.json

    {
      "run_id": "2026-10-08-builder-astar-01",
      "role": "builder",
      "task": "<bd id>",
      "hypothesis": "negotiated congestion raises legal completion on L2 boards",
      "commit": "<git sha the run used>",
      "config": {"router": "pathfinder", "pres_fac": 0.5},
      "dataset": "data/manifests/smoke-v1.json",
      "seeds": [0, 1, 2],
      "budget": {"wall_s": 600, "gpu_h": 0},
      "used": {"wall_s": 512, "gpu_h": 0},
      "outputs": ["registry/routers/pathfinder-01/"],
      "informational_metrics": {"completion": 0.93},
      "status": "done"
    }

status: done | failed | aborted. informational_metrics are the producer's own numbers and never count;
the Referee's report in scoreboard/reports/ is the result. Other registry files:
- pending.txt: candidate ids waiting for evaluation, one `id@vN` per line (ADR-0004; builder appends; the Referee records progress in
  scoreboard/evaluated.txt).
- tokens.jsonl and incidents.jsonl: written by tools/cycle.py.
