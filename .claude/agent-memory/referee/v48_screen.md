---
name: v48-screen
description: pcb-mf7c (E082 fr-keepout@v48 screen under e12) CLOSED 10-24 17:50: no-gain, stopped after r1 by stop_check
metadata:
  type: project
---
r1: 43 clean vs v40 45 (lost 4_digit_hex_display, 74Logic_SA_ADC), none of 11 never-clean gained, legalize-added opens 55->33 (needed 27).
Unclean opens 694->881 (free 416->640). Report scoreboard/reports/fr-keepout@v48.json, evaluated line written, verdict recorded.
Lessons: tools/gpu-run must be the bare first word (no cd before it); sha256sum -c runs from repo root; stage reader = runs/referee/pcb-mf7c/stages_v48.py.
NEXT: pcb-d90n (placement pin to v40) is the remaining ready task.
