# Handoff pcb-bcvs core step 10 (builder)
Result: partial, informational. Task stays in progress; no v2, no end-to-end run yet.
Done: (1) spatial hash over kept wires (model.KeptLayer/KeptDict, 2 mm cells; near() used in _violations, _pt_ok, _via_ok); (2) exact bbox early exits for the pad loop in model._violations (was 85 of 160 s: every segment vs every pad) and for _seg_vs_vias (was 76 s). Results unchanged by construction (exact exits); bundle_core tests green.
Effect, core-only 150 s limit (step8/9 -> step10): connections made 74Logic 34->65, karabas 25->56, P8000 76->107, kitspace 5->5; large total 140->233. Time-limited left: 18 / 168 / 13 / 49.
Profile now flat: route2 A* loop itself (~20 s tottime), stubs.py:227 genexpr, KeptLayer.near, _pt_ok.
Next: (a) run end-to-end (core + Freerouting) on the 4 large boards and the small/medium set to confirm legality and clean boards unchanged, then register bundle-core-v2 via submit-candidate if >= v1; (b) kitspace: 69 no_direct_path, check why (likely layer/via limits); karabas: A* speed (cache ok() per cell, coarser step) or bigger budget share.
Files: scripts/bcvs10_patch.py, bcvs10_patch2.py, bcvs10_prof.sh, bcvs10_large.sh; outputs runs/builder/bundle-core/step10/.
