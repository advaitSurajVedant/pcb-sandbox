# Handoff: pcb-an75 CLOSED (E252 own-finisher-v1 confirmed, 3 runs)
- Runs own-finisher@v1-e14-c1..c3 on dev-v2-rs2: clean 46/46/46 = v40 46/46; 0 lost, 0 gained in every run; T0/T1 0.
- Mean T2 .9951/.9955/.9955 vs v40 .9938/.9928. Opens 280 -> 128/126/115. DRC sum 1/2/2 vs v40 2/2; no board worse than v40 c1 (1 board worse than v40 c2, in all three).
- Verdict E252 gain filed (with autopsy of c3). Champion unchanged: clean count did not move.
- Autopsies: runs/autopsy/own-finisher@v1-e14-c{2,3}/dev-v2-rs2. Script: runs/referee/pcb-an75/cmp3.py.
- Launched pcb-hqkz job e14-own-finisher-v2-r1-20261031-1056-20261031-105509 (plan runs/referee/pcb-hqkz/plan.json). Not checked: that PCB_FINISHER_R4=1 reached the job env; check the argv/env first.
- NEXT (pcb-hqkz): poll `tools/gpu-run --status <job>`, autopsy the run, compare against v1 (opens 128, clean 46, per-board DRC), verdict E269.
