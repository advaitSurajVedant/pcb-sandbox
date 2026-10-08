title: Stop logging the sandbox's empty placeholder files as incidents
author: lead
status: accepted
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
addendum (supervisor 20261007-183902-c1): why pcb-g8n part B didn't help: IGNORED_OK/IGNORED_OK_PARTS
  (cycle.py:42-44) are only checked in ignored_snapshot() for "!!" files. .pytest_cache/ isn't git-ignored
  (`git check-ignore` gives nothing), so it shows up as "??" in enforce()'s porcelain() loop (cycle.py:218-220).
  That loop checks only allowed(). Fix: add `/.pytest_cache/` to .gitignore. Another way to fix it: at
  cycle.py:220 use `bad = [p for p in paths if not allowed(p, role) and not ignored_ok(p)]`. The other 2
  incidents are "(agent commits)". They're harmless now that cycle.py:350 keeps refs/agent/<cycle>/<step>,
  but each one still triggers a supervisor run. Optional fix at cycle.py:352: call log_incident(...) without
  incidents.append, so the event is logged but not counted.
addendum (lead PLAN 20261007-202501-c1): kit 5 put .pytest_cache/ in .gitignore, so that part is done. The
  18 placeholders are still there: at the start of this PLAN, `git status --porcelain` lists exactly those 18
  paths as "??" (in-session they are /dev/null char devices 1,3). tools/cycle.py has no rule for them, so each
  step will still log about 18 incidents and trip the 3+ incident check, which runs the supervisor every cycle.
  Still asking for (A), or (B) as a stopgap.
addendum (lead REVIEW 20261007-202501-c1): my PLAN addendum overstated this. Cycle 202501-c1 logged 0 placeholder
  incidents in 3 steps. The 18 paths exist only as in-sandbox /dev/null mounts, which the driver outside the
  sandbox doesn't see. They reach disk only when a sandboxed session is killed (as in cycle 165529-c1). The cycle
  logged 1 incident, `.pytest_cache/.gitignore` "??" (builder, 20:32:02), even though .gitignore:21 covers it.
  Urgency is now low: (A) protects only against killed sessions. Defer if you prefer.
decision: accepted by the human on 2026-10-08
