---
name: plan-never-run-builder-scripts-for-help
description: Builder launchers parse sys.argv by hand and ignore --help; `router/e285_launch.py --help` started the full 8-worker label job from the lead's shell (2026-10-31 11:19)
metadata:
  type: feedback
---

Never run a builder script (router/, scripts/) to read its usage, not even with --help. Read its docstring
(`Read` with limit 15, or `rg -n "usage" <file>`). Also: `bd update --notes` REPLACES the notes; use
`--append-notes` on tasks owned by others.

**Why:** 2026-10-31, PLAN c20261031-111703-c1: e285_launch.py reads sys.argv by hand, treats unknown flags as
nothing and launches every board (jobs=8 default). It ran 10 min in my shell beside e284full and the Referee's
scoring job (load notes added to both tasks); the same step, `bd update pcb-hqkz --notes` wiped the referee's
notes (bd history does not keep note text; restored job id + plan path by hand).

**How to apply:** for a launcher's options, read its top 15 lines. Lead runs only tools/ commands, bd, gpu-run
--status and read-only counts. Notes on another role's task: always --append-notes.
