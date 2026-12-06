---
name: v10-confirm
description: pcb-1sho4 E575 confirm runs r2,r3 of v10 pin74; launcher written, launch next step
metadata:
  type: project
---
Launcher eval/jobs/pcb1sho4_run23.py (copy of runs/referee/pcb-1sho4/run23.py; gpu-run needs script committed, so launch the NEXT step). Run ids joint-search-v10-place-v2-rs2-e14-pin74-r2/-r3. NEXT: bare `tools/gpu-run pcb-1sho4-v10-r23 uv run python eval/jobs/pcb1sho4_run23.py`; poll; then results file, set_champion if clean>=20 and no r1-clean board unclean in both.
