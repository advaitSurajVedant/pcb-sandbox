---
name: plan-status-count-from-old-version
description: Brief's WHERE IT FAILS can lag the champion (v40 vs v63); STATUS carried "Aleste 100 via opens" from v40 when v63 c3 had 21 — check autopsy summary of the champion's run before a target
metadata:
  type: feedback
---
Before writing a target or a STATUS count, read `uv run python tools/autopsy.py summary` (newest = champion's run), not the brief's WHERE IT FAILS, which on 11-07 still showed v40 (Aleste via 100; v63 run 3: via 21, wires 10, free 2).

**Why:** STATUS told the owner "Aleste's 100 via failures" for several cycles; the real champion number was 21 (E434 target).
Cause: lab.py brief picks the autopsy of scoreboard/champions.json dev-v2-rs2's champion, still fr-keepout@v40 on 11-07 (referee bead pcb-ycllp to fix).
**How to apply:** at PLAN, rg the board line in autopsy summary; quote run + version with every count. See [[plan-via-label-was-mask-floor]].
