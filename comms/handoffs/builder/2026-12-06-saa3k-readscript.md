# Handoff: E590 read script ready, launch blocked (pcb-saa3k, still in progress)
- Done: scripts/e590_read.py (opens at 60 s / 180 s / 10% budget from the picked arm's fr_passes.jsonl; Spearman over 9 and over the 6 non-designer layouts; validity = final within 8 of own E589 row; prints the coarse-only SHORT-OK line). Dry-run on runs/e590/rows_proof.jsonl OK. E590 step 2 logged.
- Blocked: `tools/gpu-run e590-rerun uv run python router/e590_rerun.py` exits 75: one builder job per role, E589 job (e589-split-20261206-101124) runs to ~20:30. Not launched; no E589 file touched.
- Next: after E589 job ends (or lead/owner allows a 2nd job), launch the bare command, write local+Z time to runs/e590/launch_times.txt, then run scripts/e590_read.py ~2 h later (pcb-ohtoj).
- Note: E590 rerun deadline slips from ~16:15 to ~22:45; the E590 read bead (00:30Z) may need to move.
