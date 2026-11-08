---
name: v64 screen
description: pcb-b9osd E396 v64 CLOSED 11-08 no-gain; next v65 (pcb-hsb0b)
metadata:
  type: project
---

pcb-b9osd CLOSED 11-08: E396 no-gain (clean 45x3 vs 46, srambo_1 lost; Aleste med 45; karabas 16 vs 12). evaluated.txt line added.
NEXT: pcb-hsb0b (v66 E429), pcb-3lrjp (v67 E413), pcb-rrc9k (block-first, one run first). Reuse runs/referee/pcb-b9osd/{cmp,ak}.py (names swapped by sed).
**Why/How:** Bash refuses `$var`, pipes after gpu-run: scripts to files, gpu-run bare. Load ~45/32 at end of c3: record load_start/end from record.json.
