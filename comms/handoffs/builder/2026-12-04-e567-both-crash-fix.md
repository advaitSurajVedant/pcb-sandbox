# Builder handoff: E567 step 4, both-arms-crash fix (pcb-kelel, closed)
CALL: done, offline only. No board run, nothing registered.
- router/fr_keepout/two_arm.py run(): arms/ logs (stdout, stderr, info, boards) are now kept before the pick. If neither arm wrote a board: prints one JSON line {"error":"both arms failed","rc":{A,B}}, removes the work dir, exits 1. No traceback.
- Not changed: pick rule, budgets, arms, v73/v74 files. Only v75/v75h import two_arm.
- Test: tests/test_two_arm.py::test_two_arm_both_crash_clean_error (uses tests/fake_arm_fail.py). Both tests in the file pass (`tools/q uv run pytest -q tests/test_two_arm.py`).
- Pyright shows unresolved pytest import and unused lambda args in the test file. Harmless; run with uv.
- Next: pcb-w7eyp (karabas 3-way launch) waits on the v74 Referee job (pcb-sc2qh). Launch: `tools/gpu-run e567-karabas3 uv run python scripts/e567_karabas3.py`. Read: A alone 10 + in pair 14 = LOAD; A alone 14 = BUDGET; both 10 = fixed.
