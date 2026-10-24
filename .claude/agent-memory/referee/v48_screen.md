---
name: v48-screen
description: pcb-mf7c (E082 fr-keepout@v48 screen under e12) launched 10-24 15:14, job e12-v48-screen-20261024-151438, kit runs/referee/pcb-mf7c
metadata:
  type: project
---
First e12 screen kit (own make_plan/stop_check, written fresh, not a copy of the e11 kit): bar = v40 e11 runs (tiers identical under e12),
command prefixed `env PCB_STAGES=1` (gpu-run refuses env prefixes, so it is in the spec command). Stop rule: no outside-45 clean, or a lost
bar board, or T0/T1 in r1. Release c9ee8de8, router ede9b715.
**NEXT:** poll `tools/gpu-run --status <job>` (~2.3 h/run); r1 folder runs/eval/fr-keepout@v48-e12-r1/dev-v2-rs2 -> `sha256sum -c
runs/referee/pcb-mf7c/frozen.sha256`, stop_check.py, bare `tools/gpu-run --stop`, autopsy on r1 + v40, then
`lab.py exp verdict E082` (check 1: legalize-added opens over the 11 never-clean boards 55 -> <=27, from stages/ snapshots; vias raise 0
annular/drill errors), scoreboard/reports, evaluated line "fr-keepout@v48 <sha7>". Reader (read_v48) not written yet.
