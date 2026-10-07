# supervisor knowledge base
One line per entry: recurring failure → cause → fix that worked. Newest first.
- 2026-10-07 selftest FAIL IsADirectoryError in test_guard_* → role left a dir in runs/tmp/ (test wipes runs/tmp/*) → guard fine (run the write asserts by hand); RFC pcb-hla, rm scratch.
- 2026-10-07 incidents .pytest_cache/ + "(agent commits) soft-reset" every cycle → driver noise, not roles → covered by RFC pcb-g8n; don't re-RFC, verdict continue.
