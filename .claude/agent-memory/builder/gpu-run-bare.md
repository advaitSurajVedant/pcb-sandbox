---
name: gpu-run-bare
description: tools/gpu-run must be launched and polled as a bare command, never piped or chained
metadata:
  type: feedback
---
Run `tools/gpu-run <name> ...` and `tools/gpu-run --status <id>` bare, with no `| tail` or `&&`.
**Why:** a piped call is not matched by excludedCommands, so it runs sandboxed; the job died at once with no log or heartbeat (pcb-512, 2026-10-09).
**How to apply:** every GPU or long job launch and status poll.
