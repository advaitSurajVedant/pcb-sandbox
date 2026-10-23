import json
p = "router/candidates/bundle-core.json"
d = json.load(open(p))
d["version"] = "bundle-core-v2"
d["note"] += (" bundle-core-v2 (pcb-bcvs steps 8-10): same command; the core's checks are faster (kept-wire spatial hash, "
              "exact bbox exits), results on small boards unchanged (sha-equal), core-only makes 233 connections on the 4 large "
              "boards vs 112 for v1. Builder runs (informational): runs/builder/bundle-core/step11/table.md: core made 197 of "
              "242 on the 10 small/medium boards (v1 160); 2 of the 10 not clean vs v40 (NRC2016 3 opens, 4_digit 1 open).")
json.dump(d, open(p, "w"))
c = {"run_id": "2026-10-23-builder-bcvs-step11", "role": "builder", "task": "pcb-bcvs",
     "hypothesis": "The faster core (step 10) keeps the small/medium results and makes more of the bundle connections itself than v1, losing at most 2 of the 10 boards vs v40",
     "commit": "working tree (router/bundle_core/model.py, stubs.py, tests/test_bundle_core_near.py, scripts/bcvs11_*)",
     "config": {"budget_s": 600, "switch": "none new; registration of steps 8-10 speedups as bundle-core-v2"},
     "dataset": "dev-v2 10 small/medium boards of step 4 + Thremal-Printer", "seeds": [0],
     "budget": {"wall_s": 2400, "gpu_h": 0}, "used": {"wall_s": 2100, "gpu_h": 0},
     "outputs": ["runs/builder/bundle-core/step11/table.md", "runs/builder/bundle-core/step11/e2e_rows.txt"],
     "informational_metrics": {"same_results": "equal on 4_digit and NiMH", "core_share": "197/242 = 81%",
                               "lost_vs_v40": "2/10 (NRC2016, 4_digit)"}, "status": "done"}
json.dump(c, open("registry/runs/2026-10-23-builder-bcvs-step11.json", "w"), indent=1)
open("registry/pending.txt", "a").write("bundle-core@v2\n")
