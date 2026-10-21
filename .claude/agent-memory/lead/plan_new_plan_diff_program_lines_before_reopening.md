---
name: plan-new-plan-diff-program-lines-before-reopening
description: PLAN when the human approves a new plan that re-lists parked lines — git diff program.md per line; unchanged text = the park stands; restarted text = protected budget
metadata:
  type: feedback
---
When the human's new plan (structure-first, 2026-10-21) re-lists lines that were parked, `git diff <old> <new> -- program.md`
per Method-direction item before deciding. Placement's line was the same text (renumbered 2 -> 3, "groups" -> "bundles"),
so its park stood; the grouping model said "restarted with a protected budget", so it got a fresh row (EXPLORING,
counts 0). The human's own tasks (label structure-first) got lead notes via a python subprocess call to
`bd update --append-notes` (no shell quoting of long specs), and old-plan deferred tasks were closed with --force.

**Why:** reopening an unchanged parked line would spend the side share on a line its own clause still blocks; the
human only asked to "start the tasks labelled structure-first".
**How to apply:** at any program.md replacement, combine with [[plan-human-replaces-program-archive-close-and-restart-counts]];
in this Bash tool, `$i` loops and zsh `echo ===` fail: use one call per id and `echo ----`.
