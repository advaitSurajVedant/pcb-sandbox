---
name: sandbox-pid-namespaces
description: Each Bash command runs in its own PID namespace; ps/pgrep/pkill cannot see or stop background tasks or other commands' processes
metadata:
  type: project
---
Verified 2026-10-07: inside the Bash sandbox `ps -eo pid,args` shows only the current command's own processes
(4 lines). `pkill -f <pattern>` therefore never reached a background suite run; worse, the pattern matched
the pkill command's own shell (exit 143), which looked like success. The "killed" Freerouting smoke run kept
going for 15 more minutes and nearly shared its output directory with the rerun.

**Why:** a background run you think is stopped keeps writing to runs/eval/<id>/<suite>/ and can corrupt or
mix into the next run's results.jsonl / summary.json.
**How to apply:** stop background tasks only through the harness task-stop tool. If that is unavailable,
move the run's output directory aside (open handles follow the rename) before starting a rerun, and check
that summary.json meta (started, eval_commit) belongs to the run you publish. See [[sandbox-placeholder-files]].
