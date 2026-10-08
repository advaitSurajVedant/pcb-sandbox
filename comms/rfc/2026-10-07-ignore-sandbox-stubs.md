title: Stop logging the sandbox's empty placeholder files as incidents
author: lead
status: open
problem: Since cycle 20261007-165529-c1, every sandboxed agent session leaves 18 empty placeholder files in
  the repo root. Inside a session they are /dev/null bind mounts (char 1,3); on the host they are 0-byte
  read-only files from 18:01: .bash_profile .bashrc .profile .zshrc .zprofile .gitconfig .gitmodules .idea
  .vscode .mcp.json .ripgreprc .claude/{commands,launch.json,loop.md,output-styles,routines,
  scheduled_tasks.json,workflows}. The driver quarantined all 18 as "builder wrote outside its area"
  (registry/incidents.jsonl, 18 rows at 2026-10-07T18:29:29). They show up again in the lead REVIEW session.
  No agent wrote them. They will add about 18 incidents per step and hide real out-of-area writes.
proposal: (A, preferred) tools/cycle.py skips an untracked path if it is a 0-byte file at one of the 18 paths
  above (or any path in the sandbox's deny list), and deletes it instead of quarantining it.
  (B, simpler) add the 18 paths to .gitignore, anchored at the root (/.bashrc ... /.claude/workflows).
  (B) also hides a real write to one of those paths, so (A) is safer.
expected effect: incidents per cycle drop to real out-of-area writes. Fewer false supervisor runs. No tier effect.
verify: the next cycle's registry/incidents.jsonl has no rows for these paths; a deliberate test write to
  /.bashrc with content is still quarantined (A).
rollback: revert the cycle.py or .gitignore change.
addendum (REVIEW 20261007-183902-c1): .pytest_cache/ is not in .gitignore, so every pytest session adds 4
  quarantine incidents (8 of 10 incidents in cycle 20261007-183902-c1). Add `.pytest_cache/` to .gitignore
  (or `addopts = "-p no:cacheprovider"` in pyproject.toml). No content risk: pytest's cache only.
