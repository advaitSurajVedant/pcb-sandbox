---
name: plan-empty-job-log-check-rows-file
description: A gpu-run job with an empty out.log can still be fine; launchers in router/ write rows to their own file (e394s2 exit 0, rows in runs/builder/e394/s2/rows.jsonl)
metadata:
  type: feedback
---
An empty runs/jobs/<id>/out.log does not mean a job failed or is stuck: router/ launchers send each board's output to its own work log and write rows to their own file (E394 s2, 11-06: out.log 0 bytes, exit 0, rows.jsonl had both boards).

**Why:** the 11-06 00:45 PLAN read "empty log" as a worry and waited; the rows were the result.
**How to apply:** at PLAN, check `tools/gpu-run --status <id>` for exit, then rg the launcher for its rows path (ROOT / "runs/builder/...") and read those rows before deciding anything.
