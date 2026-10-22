---
name: v39-screen-prep
description: fr-keepout@v39 CLOSED 10-22 (cycle 144738): line_gain no on its 1 screen run (Horticulture lost), evaluated.txt line written after the lead closed pcb-50m7 "Not needed"; close_v39.py
metadata:
  type: project
---
Cycle 20261022-075719-c1: screen_e11.py tool word NO GAIN (failed no_lost), clean 44 vs bar 43; gained
mppt-2420-hc, lost Horticulture; informal reading "GAIN except the flipper". Lead dropped r2/r3 (v40 replaced them),
recorded as next_by_lead. Cycle 20261022-144738-c1: lead had closed pcb-50m7 "Not needed"; I added line_gain no +
closed_by_lead with runs/referee/pcb-50m7/close_v39.py and appended "fr-keepout@v39 9c8c9a4" to evaluated.txt.

**Why:** a pending id with a stored screen but no evaluated line stays "pending" forever; once the lead closes the
task, the screen word itself is the verdict (a reading that excuses a lost board needs confirm runs to stand).
**How to apply:** for any pending id whose task the lead closed unconfirmed, record line_gain from the tool's word
with a small idempotent script beside the frozen one (pattern: pcb-zbd6/apply_word.py, pcb-50m7/close_v39.py).
Related: [[v40-screen]], [[e11-record-v38-prep]].
