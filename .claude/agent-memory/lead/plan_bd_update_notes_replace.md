---
name: plan-bd-update-notes-replace
description: bd update --notes overwrites a bead's notes (lost referee launcher notes on pcb-1sho4, 12-06); -t is type not title
metadata:
  type: feedback
---
Use `bd update <id> --append-notes "..."` on any bead another role works; `--notes` replaces all notes. `-t` sets the issue type; use `--title`.
**Why:** 12-06 PLAN overwrote the Referee's launcher notes on the confirm bead; restored from its handoff.
**How to apply:** every bead edit in PLAN: rewrite with -d only on my own spec, append notes otherwise. Also: for multi-arm diag jobs, dry-run the launcher with all arms (one job) before writing the launch bead [[plan-builder-idles-on-running-smoke]].
