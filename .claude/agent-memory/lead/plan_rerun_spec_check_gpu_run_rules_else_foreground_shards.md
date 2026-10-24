---
name: plan-rerun-spec-check-gpu-run-rules-else-foreground-shards
description: Before passing on a "rerun it via tools/gpu-run" note (supervisor or builder), check the script path and the role's job slot; if gpu-run can't take it, spec foreground shards under the 600 s Bash cap
metadata:
  type: feedback
---
A rerun line like "tools/gpu-run e072-finish uv run python scripts/x.py" can be unlaunchable: gpu-run starts only committed
scripts under router/ or eval/, and one job per role (tools/gpu-run lines 132-148). If the role's slot is already taken
(e.g. the main bet's job launches the same step), spec the side run as N foreground calls: add --shard k/N to the script,
each call `timeout 560 ...` with Bash timeout 600000, no &/nohup/run_in_background/until-loops.

**Why:** E072's in-step background run died silently (5th such loss, 10-24); the supervisor's fix named a scripts/ path
gpu-run refuses, and E071's job held the builder slot.

**How to apply:** In PLAN, when a bead note says "rerun via gpu-run", check path prefix + slot before copying it; size
shards from boards x per-board budget / jobs (keep each under ~500 s). See [[plan-one-job-slot-tiny-net-foreground]].
