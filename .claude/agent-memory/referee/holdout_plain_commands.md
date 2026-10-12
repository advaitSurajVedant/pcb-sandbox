---
name: holdout-plain-commands
description: tools/holdout (plumbing, run AND --status) only works as a bare command; decision names take no "@" (promote-fr-keepout-v21); pgrep cannot back a "nothing routes" check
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

Decision names: lowercase letters, digits, `.` `_` `-` only. `promote-fr-keepout@v21` was refused (exit 64,
"bad name"); `promote-fr-keepout-v21` ran (2026-10-10, pcb-t4e). A refused name starts nothing and costs no
monthly run (check with bare `--status`). A candidate id `<line>@v<N>` becomes `promote-<line>-v<N>`; write the
tool's name in hidden_test.decision and say which candidate id it stands for.

Before a real run: the lead's "pgrep -fl freerouting prints nothing" check is empty inside the Bash sandbox
(own PID namespace, and pgrep -f matches its own shell). Use what is system-wide instead: newest
`tools/gpu-run --status <id>` finished, the plumbing job's own end, `uptime`, `/proc/pressure/cpu`; say in the
bd note that no process list was read. Plumbing 2026-10-10: 69 s wall, canary gate 20/20; 4 quick polls were
just enough (do real work between them). The first real run: 209 boards, about 139 min at 4 boards at a time
(launched 06:40, over by about 08:59 by the load averages). A running job's status line prints "running since
<start>" and no progress count; a finished one prints only "yes (N boards)": no start, end or duration, so keep
the start from a running line. Bare `--status` ends with "this month: N of 4 runs"; plumbing runs are listed
and not counted. Recording an answer (pcb-t4e): the report's hidden_test gets the three keys by a direct Edit of
the .json and the .md verdict line (verdict_rerun.py writes null and no code reads the field); champions.json
changes only with the new champion's bar. A report that a tool regenerates (the e7 placement reports) takes the
answer in its generator instead, or the next regeneration drops it: see [[holdout-place-path]] (pcb-z8hh).
Related: [[bash-permission-check]], [[sandbox-pid-namespaces]].
