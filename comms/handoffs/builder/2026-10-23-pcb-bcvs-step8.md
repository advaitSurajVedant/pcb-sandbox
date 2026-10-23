# Handoff pcb-bcvs core step 8 (builder)
Result: GATE NOT MET (informational). Core-only made 140 on the 4 large boards (need 168; v1 112). No end-to-end, no v2. Task stays in progress.
Done: profile (runs/builder/bundle-core/step8/profile.md): hotspot = bundle_core/stubs.py _pt_ok -> seg_seg on kept lanes/edges, ~90% of core time. Change: pt_seg_lt with exact bbox early exit; same results verified on 4_digit and NiMH (segment/via multisets equal; file bytes vary by uuid/order). Test tests/test_bundle_core_ptseg.py, bundle_core tests green.
Large core-only made/limit: 74Logic 34 (73 time-limited), P8000 76 (111), karabas 25 (228), kitspace 5 (71 + 47 no path); core now ends ~154 s on the cap.
Next: second hotspot, seg_rect(p,p,rect) (4 seg_seg per call; 3.0M calls, ~48% of time) in _pt_ok pads/keepouts and Checker.violations: replace by a point/segment-vs-rect distance with the same value; then rerun the gate. kitspace's 47 no_direct_path is a separate reason to look at.
Files: scripts/bcvs8_{prof.sh,stats.py,same.sh,geom.py,patch.py}.
