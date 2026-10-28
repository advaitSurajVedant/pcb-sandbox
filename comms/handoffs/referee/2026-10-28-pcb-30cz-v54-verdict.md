# Handoff: pcb-30cz closed (E189 v54 broken); pcb-yau8 launch pending
- v54 e14 run 1 vs v40 e14 run 1 (no run 2 exists): clean 44 vs 46, mean T2 .977221 vs .993772.
  Lost Horticulture + flypi (pick kept plan, 1 open each), gained none; Aleste wrote no board (timeout, T0/T1 fail).
- Autopsy opens 90 vs 175 (free 36/54, via 13/62, wires 35/44, walled 6/15), Aleste's 61 not counted.
  PSLab 28->10, 120ch 25->21, ExG 18->4, P8000 18->17.
- Written: scoreboard/reports/fr-keepout-v54.json, evaluated.txt line, E189 verdict "broken". Tools: runs/referee/pcb-30cz/cmp54.py.
- pcb-yau8 (claimed, still in progress): plans for v40 r2 + e190-v1 r1 in runs/referee/pcb-yau8 (make_plan.py).
- MISTAKE: two_runs.py has no --dry-run; I ran it plain and it started the real runs in the session background
  (task by5eox6z5, cannot be stopped by me; ends by ~12:48). Memory: two_runs_no_dryrun.md.
- NEXT: when dead, move runs/wt/e14-v40-r2, runs/wt/e14-e190-r1, runs/wt/e14-v53-r1 and partial runs/eval/*-c2,
  e190@v1* to runs/quarantine/; then bare
  `tools/gpu-run e14-v40r2-e190r1 uv run python eval/jobs/two_runs.py runs/referee/pcb-yau8/plan-v40-r2.json runs/referee/pcb-yau8/plan-e190-r1.json`;
  check out.log in the first 60 s for no 'problems'. Then autopsy, E190 verdict, pcb-sqqr report.
