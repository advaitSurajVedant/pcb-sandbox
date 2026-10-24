---
name: plan-router-script-launch-by-referee-same-cycle
description: PLAN when a builder's router/ job script needs a fix before gpu-run (refuses uncommitted code) — builder fixes + dry-checks, Referee launches it the same cycle
metadata:
  type: feedback
---
When a builder job script under router/ needs a fix, gpu-run refuses to start it until the driver commits (end of the
builder step), which costs a whole cycle. The Referee runs after that commit, so a P0 Referee task "launch only" can
start it in the same cycle (it checks the builder's dry-run marker file first; job id in the close reason).
Also: `uv run python router/x.py` puts router/ first on sys.path, so `from eval import ...` fails unless the script does
sys.path.insert(0, repo root); `--dry` must exit AFTER the imports or it proves nothing; `-m` is not allowed by gpu-run.

**Why:** E071 lost 3 starts on 10-24 (P0 rules, then the import bug after a dry run that exited before the imports).
**How to apply:** any spec with "fix then launch": dry check after imports, builder no gpu-run, Referee launch task.
Related: [[plan-rerun-spec-check-gpu-run-rules-else-foreground-shards]]
