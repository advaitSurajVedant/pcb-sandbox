---
name: sandbox-placeholder-files
description: Untracked dotfiles at repo root (.bashrc, .gitconfig, .mcp.json, .idea, .claude/commands...) in git status are sandbox /dev/null mounts, not real files
metadata:
  type: project
---
Inside the Bash sandbox, `git status` lists untracked .bash_profile, .bashrc, .gitconfig, .gitmodules, .mcp.json,
.profile, .ripgreprc, .zprofile, .zshrc, .idea, .vscode, .claude/{commands,workflows,routines,output-styles,
launch.json,loop.md,scheduled_tasks.json}. They are character devices 1,3 (/dev/null) that the sandbox bind-mounts
over denied paths. They are not created by agent work.

**Why:** they look like stray files that someone created, so they invite cleanup or `git add -A`.
**How to apply:** never `git add -A`/`git add .`; stage explicit paths (eval/, scoreboard/, comms/...). Don't delete them.
