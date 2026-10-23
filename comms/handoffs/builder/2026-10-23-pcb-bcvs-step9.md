# Handoff pcb-bcvs core step 9 (builder)
Result: partial, informational. Task stays in progress; no v2, no end-to-end.
Done: stubs.py point checks made exact and cheaper: pt_rect (== seg_rect(p,p,r), test tests/test_bundle_core_ptrect.py) in _pt_ok/_via_ok, pt_seg_lt in _via_ok edges/kept. bundle_core tests green.
Effect on 74Logic core-only (profiled): checks per second about 2x (pt_ok calls 1.05M -> 1.82M, via_ok 154k -> 433k), but made stays 34 (73 time-limited, 7 no path): speed alone is not yet moving the count.
Next: remaining hotspot is seg_seg (10M calls, 67 s cum) in route2 segment checks (_seg_ok / Checker.violations seg_rect in model.py:67) and _pt_seg; add bbox early exit there, or cache per-cell candidate lists (spatial index over ck.kept) so each check touches only nearby wires. Then rerun the 4 large boards core-only (scripts/bcvs8_prof.sh <board> <tag>).
Files: scripts/bcvs9_patch.py, bcvs9_patch2.py.
