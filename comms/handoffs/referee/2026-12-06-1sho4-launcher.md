# Handoff: pcb-1sho4 (E575 confirm of joint-search-v10 pin74), launcher ready, not launched
- Machine free at 06:15 (gpu-run --status empty). Task claimed, still in progress.
- Wrote eval/jobs/pcb1sho4_run23.py: runs r2 then r3 (ids joint-search-v10-place-v2-rs2-e14-pin74-r2/-r3), same cmd, --commit 6303c4b7f, pin data/e575_pin_v74.json, jobs 4, cpus 8-15,24-31 as r1.
- gpu-run refused: script must be committed first (exit 65). I can't commit; the driver commits at step end.
- NEXT step: bare `tools/gpu-run pcb-1sho4-v10-r23 uv run python eval/jobs/pcb1sho4_run23.py`, then poll (~6 h).
- After both runs: publish results file, set_champion.py place-v2-rs2 -> joint-search@v10 if clean >=20 and no r1-clean board unclean in both; else name the board that fell.
- Memory: .claude/agent-memory/referee/v10_confirm.md. Notes appended on the bd task.
