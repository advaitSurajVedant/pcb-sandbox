# Handoff: E590 temp-dir fix done, relaunch pending (pcb-adpgf still in progress)
- Fix: router/e590_rerun.py route_one sets tempfile.tempdir with TMPDIR per layout and restores both after (scripts/e590_patch.py applied it).
- Proof: FREE-spread0 and PIN-OURS-state0 in one process, --budget-s 60: both rows in runs/e590/rows_proof.jsonl (3 lines), no traceback.
- Blocked: tools/gpu-run refuses unless router/ is committed (HEAD 7a69676). Builder cannot commit; the driver commits this step.
- Next step, first action: bare `tools/gpu-run e590-rerun uv run python router/e590_rerun.py`. Then write the real start time to runs/e590/launch_times.txt (last line there is a stray stamp from this step) and check rows.jsonl reaches 2 lines. ETA ~1.9 h for 8 rows.
- After that: claim pcb-wtgbd (E591, write-only while the job runs). pcb-ohtoj read stays deferred to 06:00Z.
