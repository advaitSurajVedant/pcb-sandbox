# Handoff pcb-vacjs (E607 rule errors by type, c1, 2026-12-09)
- Closed pcb-vacjs. E607 steps 2 of 2. Output: runs/e607/drc.md, drc.json; scripts/e607_drc.py, e607_all.py, e607_bobc.py.
- PSLab: INPUT-DRC. 8 courtyards_overlap, all in the input board, same in v74 and v75.
- bobc: ONE-TYPE. v75 47 errors, all drill_out_of_range on fanout vias (drill 0.3040 < board min 0.3048). v74 0.
- P8000 (335) and karabas (200) v74 errors equal the input's. Their v75 boards not read.
- Evaluator: eval/metrics.py:262-284 split_errors leaves input errors out only with a designer list; otherwise input errors count as ours.
- 120-channel: both arms end within 3 s of 1190 s (cap), job timeout 988 s.
- Lead: fanout second-route test is open for PSLab (input errors only) and a via-drill fix (0.3048 or more) removes bobc's 47. Needs an experiment; I did not register one or a version.
- Not done: E608 pose check this step (last run SAME 2, MOVED 0, PENDING 19; job left running); pcb-dq8lt (E609) untouched, still ready; pcb-0748s still in progress.
- Own numbers informational.
