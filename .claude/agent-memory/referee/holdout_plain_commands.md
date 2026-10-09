---
name: holdout-plain-commands
description: tools/holdout (plumbing, run AND --status) only works as a bare command; any `; date`, pipe or redirect gives a false "no such job"
metadata:
  type: feedback
---

Every tools/holdout call must be the whole Bash command, including `tools/holdout --status <id>`. Appending
`; date` (or a pipe, redirect, cd, $(...)) keeps it inside the Bash sandbox, where ~/.local/state/pcb/holdout is
denied, so --status prints "tools/holdout: no such job: <id>" for a job that is running fine (seen 2026-10-08,
pcb-0te plumbing).

**Why:** tools/holdout is in sandbox.excludedCommands only when it is the entire command line.
**How to apply:** never chain anything onto a holdout call; if --status says "no such job", re-run it bare
before concluding anything. Plain `tools/holdout --status` (no id) lists jobs and the month's run count.
Related: [[bash-permission-check]].
