---
name: sandbox-quirks
description: Supervisor tool limits — scratch scripts must live under runs/, inline python with braces+quotes is blocked, dotfile char devices in git status are sandbox mounts
metadata:
  type: project
---
- The guard hook blocks Write outside the repo, including $TMPDIR. For a throwaway check script, write it under
  runs/supervisor/, run it, then rm it. Bash heredocs or `python3 -c` with `{"` patterns are blocked as obfuscation.
- `git status` in the supervisor sandbox shows untracked .bashrc, .gitconfig, .mcp.json, .idea, .claude/commands,
  and similar. They are /dev/null char devices from the sandbox mounts, not real files. Ignore them.
- tools/cycle.py: the turn_cap problem fires when turns >= MAX_TURNS (referee 60), even if the step succeeded and
  closed its bead. Check `bd show` before you treat it as stuck.

**Why:** these cost turns in cycle 20261007-154108-c1.
**How to apply:** use them when you need to verify something by hand during a supervise run. See [[failure-patterns]] in kb/supervisor/INDEX.md.
