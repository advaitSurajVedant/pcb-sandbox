---
name: plan-pin-move-spec-from-registration-commit
description: PLAN a placement pin move to a new router champion: take its command from git show <registration commit>:router/candidates/<line>.json (the file holds only the newest version); 3 measuring steps, pre-write the read scripts in step 1
metadata:
  type: project
---
router/candidates/fr-keepout.json holds only the newest registered version (v41 at 2026-10-22), so a pin spec for an older champion (v40) takes its command from `git show <commit in scoreboard/evaluated.txt>:router/candidates/fr-keepout.json` and quotes it in the bead.

**Why:** PLAN c20261022-185927-c1 (pcb-d90n) spent 6 calls finding v40's command; the run folders have no cmd.txt/meta.json for router runs (place runs do: meta.json key.cmd + inner_router).

**How to apply:** pin move = spec step (pin_vN.json + RELEASES line + pre-written read/writer scripts), bare launch step then defer, read + champions entry step: 3 measuring steps. Under a 4-of-20 cap the read lands ~5 cycles after the launch; poll steps take the non-measuring side task (noise file part 1). Recipe bead: pcb-l0hq. See [[plan-defer-launching-task-so-no-job-step-runs-beside]].
