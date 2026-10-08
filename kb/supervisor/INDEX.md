# supervisor knowledge base
One line per entry: recurring failure → cause → fix that worked. Newest first.
- 2026-10-07 step timeout (5400 s, session_id null) → role ran one huge background job + sleep-poll loops in-turn → release claim, note "few items per command, <10 min"; the transcript is the newest ~/.claude/projects/-home-advait-pcb-sandbox/*.jsonl whose start time (UTC) matches the step.
- 2026-10-07 incidents = 0-byte r/o dotfile stubs (.bashrc, .mcp.json, .claude/commands …) after a killed session → sandbox mount placeholders → RFC pcb-3i0; verdict continue.
- 2026-10-07 selftest FAIL IsADirectoryError in test_guard_* → role left a dir in runs/tmp/ (test wipes runs/tmp/*) → guard fine (run the write asserts by hand); RFC pcb-hla, rm scratch.
- 2026-10-07 incidents .pytest_cache/ + "(agent commits) soft-reset" every cycle → driver noise, not roles (pcb-g8n applied, but IGNORED_OK covers only "!!"; .pytest_cache is "??") → fix is in the RFC pcb-3i0 addendum; don't re-RFC, verdict continue (check refs/agent/<cycle> exist).
