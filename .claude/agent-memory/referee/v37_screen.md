---
name: v37-screen
description: pcb-9f4t 10-21: fr-keepout@v37 one-run e10 dev-v2 screen vs v34 e10 r1; launch recipe for a screen = copy the bar's make_plan
metadata:
  type: project
---
pcb-9f4t (lead's P0). LAUNCHED 10-21 18:31 PDT: job e10-v37-r1-20261021-183151; expect the end near 20:25 (v34 took 6721 s).
Files: runs/referee/pcb-9f4t/{make_plan.py, plan.json, specs/, record.json}. Rows land in runs/eval/fr-keepout@v37-e10-r1/.
NEXT: the table vs v34 e10 r1, bands, and the screen word as the bead states it (Horticulture clean, or +2 clean; no lost; no new T0/T1;
mean T2 drop at most .005). On GAIN, launch r2 in the same step.

SCREEN LAUNCH RECIPE (worked first try): copy the bar run's make_plan (runs/referee/pcb-u6kj/e10_v34/make_plan.py) and keep
its release commit, CPUs, suite and cpu_wrap prefix. Set router_commit = the builder's commit that REGISTERED the version.
Assert that the new command = the bar's command + only the new switch. Gate: check that later router/ edits stay off the path.
Then `aa_runs.py --dry-run` and a bare tools/gpu-run. jq works for reading JSON fields (python -c is refused).
