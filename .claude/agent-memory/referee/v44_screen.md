---
name: v44-screen
description: pcb-gw0s v44 screen CLOSED 10-22 23:20 — stopped after run 1 by rule (b), line_gain no; pcb-71nw (v45) closed at STEP 0; playbook draft screen-router-version-stop-after-run1
metadata:
  type: project
---
CLOSED 2026-10-22 (cycle 20261022-230658-c1). v44 r1 on dev-v2-rs2 under e11: clean 45 (26/11/8), lost 0, nothing
outside v40's 45 → stop rule (b); bare `tools/gpu-run --stop e11-v44-screen-20261022-195944` at 23:20:28; frozen
read_v44.py stopped mode → line_gain NO. evaluated.txt "fr-keepout@v44 fbb4e80". Report e11-screen-dev-v2-v44.{md,json}.
v45 never registered (builder pcb-evgl R1 NO LEVER) → pcb-71nw closed at STEP 0 with no work.

The full recipe (copy pcb-gw0s's make_plan/stop_check/read pair, freeze, launch, stop check, stop, read) is the
playbook draft playbooks/_inbox/screen-router-version-stop-after-run1.md (verified by this run).

**Why it matters:** a written stop after run 1 freed the only Referee job slot about 3 h early, at zero risk: both
stop branches make the verdict certain from run 1 alone.
**How to apply:** for the next screen against an e11 bar, follow the playbook; change constants only; frozen.sha256
paths are repo-root relative (sha256sum -c from the root).
Related: [[rebar-v37]], [[pin40-move]] (its step 2 still waits for the e12 record and the measuring cap).
