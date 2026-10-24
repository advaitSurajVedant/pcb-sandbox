task: pcb-hbcm [E066] score bundle-finish-v1          status: CLOSED
did:
- frozen.sha256 all OK (run from repo root; from the kit dir it shows a false failure).
- stop_check.py must run before read_core.py (the reader needs stop_check.json): action let_run, 3 full runs.
- read_core.py mode full, line_gain no: clean 46/46/45 vs v40 45; clean in every run 45 vs 45, gained 0, lost 0;
  Aleste-520EX candidate timeout in r3 counts as T0/T1 added; mean T2 -0.0038.
- Horticulture: BUNDLE_FINISH r2 1->0 opens (5 s, done), r3 2->1 (88 s), not clean in r3.
- Wrote evaluated line "bundle-finish@v1 10b4546 no"; E066 verdict no-gain; report
  scoreboard/reports/e11-screen-dev-v2-bundle-finish-v1.{json,md}.
notes:
- Kit runs/referee/pcb-hbcm (read_core.py share block is bundle-core-specific; share fields null here).
- No pending versions left to score.
