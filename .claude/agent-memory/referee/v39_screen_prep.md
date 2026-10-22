---
name: v39-screen-prep
description: pcb-50m7 in_progress 10-22: v39 e11 screen PREPARED and frozen (runs/referee/pcb-50m7, frozen.sha256), not launched; NEXT gate -> bare launch -> defer
metadata:
  type: project
---
Cycle 20261022-045207: placement job e11-js5-pin37-r1 still ran, so the v39 launch waited (one job per role).
Prepared before any v39 row: make_plan.py plan|gate (gate refuses while any runs/jobs/*/ with role referee lacks
exit_code), screen_v39.json for screen_e11.py (72bcd9fc), word_v39.py = the lead's pre-rules applied AFTER the
tool's word (Horticulture excused only if pour log nothing kept + 0 added zones; 4_digit excused), 6 tests.

**Why:** a step with a running job can still freeze the next launch's plan and the report's rules, so the launch
step is one gate + one bare launch, and the rules provably precede the rows.
**How to apply:** next step: gate, bare `tools/gpu-run e11-v39-r1 uv run python eval/jobs/aa_runs.py
runs/referee/pcb-50m7/plan.json`, defer; report = `sha256sum -c frozen.sha256`, screen_e11.py cfg, word_v39.py.
Related: [[pin37-move]], [[e11-record-v38-prep]].
