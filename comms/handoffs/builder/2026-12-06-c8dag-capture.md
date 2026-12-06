# Handoff: E590 capture (pcb-c8dag closed)
- Pinned router runs from a git archive (commit 281b7617): router/ edits can't add a flag. Capture is in router/e590_rerun.py (TMPDIR per row + 1 s watcher copying freerouting.log; flag set by the launcher only). v74.py edit reverted; no E589 file changed.
- Proof: runs/e590/capture.md (bobc PIN-DES-state0, 150 s, 6 timed pass rows). Arms A and B both log; read uses the picked arm.
- Next: new bead "[E590] Launch bobc 9-layout rerun": `tools/gpu-run e590-rerun uv run python router/e590_rerun.py` (bare), beside E589. Then read (validity ranges, Spearman, within-6 >= 0.6).
- pcb-i93fz (E589) still in progress: job e589-split-20261206-101124 running, ETA ~20:30; read step then.
