# Handoff: pcb-30cz (E182) launch prepared, not launched
- v40 e14 run 1 (fr-keepout@v40-e14-c1) ended exit 0, 56 rows; autopsy done: runs/autopsy/fr-keepout@v40-e14-c1/dev-v2-rs2
  (10 unclean, 175 opens: free 54, via 62, wires 44, walled 15). No score report written for it yet (pcb-sqqr).
- Claimed pcb-30cz (in progress). pcb-sqqr still open (needs run 3 and the run-1 read).
- Wrote eval/jobs/two_runs.py (runs two aa_runs plans side by side in one gpu-run job) and
  runs/referee/pcb-30cz/{make_plan.py, plan-v40-r2.json, plan-v53-r1.json, specs/}. Dry runs: no problems.
  v40 r2 at router da9944fc, v53 r1 at 24b47216, 8 cpus each from 8-15,24-31 (builder uses 0-7,16-23).
- gpu-run refused (exit 65): the script must be committed first. The driver commits this step.
- NEXT: run bare `tools/gpu-run e14-v40r2-v53r1 uv run python eval/jobs/two_runs.py
  runs/referee/pcb-30cz/plan-v40-r2.json runs/referee/pcb-30cz/plan-v53-r1.json`.
  Then early check on the first 5-10 finished v53 boards: both arms present, arm_budget_s > 0, plan arm Freerouting cap > 0;
  if not, stop the job and send back to the builder (bd create [E182] fix ... -l role:builder -p 0).
