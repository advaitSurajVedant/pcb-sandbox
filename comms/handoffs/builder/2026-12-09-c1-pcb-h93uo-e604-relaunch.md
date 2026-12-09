# Handoff pcb-h93uo (in progress) (c1, 2026-12-09, step 2)
- Job e604-20261209-041626 had died at its first import (`No module named 'router'`), 0 rows.
- Fixed: router/e604_rows.py now does sys.path.insert(ROOT) before `from router...`. At the end it runs scripts/e604_table.py, which writes runs/e604/table.md (rows, needless vias via autopsy.via_plan_only, ExG inner signal mm, WORD, PLANES line). Run it by hand on a partial rows.jsonl to test it.
- `uv run python router/e604_rows.py --dry` exits 0; row-16 proof OK (In1.Cu, In2.Cu closed).
- Launch NOT done: tools/gpu-run refuses code that is not committed (exit 65). The driver commits after this step.
- Next step, first act: `tools/gpu-run e604 uv run python router/e604_rows.py` (bare). After 60 s check `tools/gpu-run --status <id>` and runs/e604/rows.jsonl. An exit in under a minute is a failed launch: fix and relaunch.
- Then work E606 (pcb-5e7eb, offline) while the job runs. Do not start another job beside it.
- Steps counted: E604 step 7 of 7 (recorded). Bead stays in progress until the job exits 0 and table.md exists.
- Editor type warnings in both files (Pyright, optional-member): not looked at.
