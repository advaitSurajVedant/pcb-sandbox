---
name: two-runs-no-dryrun
description: eval/jobs/two_runs.py has no --dry-run; calling it as a plain command starts the real runs in the session background
metadata:
  type: feedback
---

Never run eval/jobs/two_runs.py (or any job script) as a plain Bash command to "dry run" it; check with `rg -n dry` first. aa_runs.py has --dry-run, two_runs.py does not and launched the real runs (10-28 12:17), which I cannot stop (no TaskStop, ps blind).

**Why:** cost a wasted background run and stale worktrees to quarantine. **How to apply:** validate plans with `uv run python eval/jobs/aa_runs.py <plan> --dry-run` per plan; launch only bare through tools/gpu-run.

Also: E189 v54 screened 10-28: broken/no-gain (44 vs 46 clean). pcb-yau8 plans in runs/referee/pcb-yau8 ready.
