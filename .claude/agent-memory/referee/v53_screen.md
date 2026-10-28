---
name: v53-screen
description: pcb-30cz (E182) 10-28 05:55: v40 e14 r1 autopsied; plans + eval/jobs/two_runs.py written, launch waits for the driver commit
metadata:
  type: project
---
Run 1 of v40 e14 autopsied (10 unclean, 175 opens: free 54 via 62 wires 44 walled 15); runs/autopsy/fr-keepout@v40-e14-c1/.
Plans in runs/referee/pcb-30cz/ (plan-v40-r2.json, plan-v53-r1.json, 8 cpus each from 8-15,24-31; v53 router commit 24b47216, v40 da9944fc). Runs are sequential per board (~1.2 cores), so two side by side fit.
gpu-run refuses scripts outside eval/ or router/ AND uncommitted ones (exit 65): eval/jobs/two_runs.py was created in this step.
NEXT (next cycle): `tools/gpu-run e14-v40r2-v53r1 uv run python eval/jobs/two_runs.py runs/referee/pcb-30cz/plan-v40-r2.json runs/referee/pcb-30cz/plan-v53-r1.json` bare; then early check of first 5-10 v53 boards (both arms, cap>0); sqqr still needs r3 + score read of r1.
