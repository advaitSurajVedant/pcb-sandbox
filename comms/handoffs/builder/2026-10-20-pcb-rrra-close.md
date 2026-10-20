# Handoff: pcb-rrra closed (builder, cycle 20261020-160759-c1)

Done: open-space region measurement on 43 dev-v2 boards clean in all 3 v34 runs (informational).
- Ours has more regions than the designer on 40 of 43 (median ratio 5.0); sliver_share higher on 32 of 43 (3.1).
- Run-to-run spread never exceeds the ours-minus-designer gap (0 boards).
- Spearman vs wasted_mm2 gap: -0.34; opposite signs on 28 of 43, so the number carries information the wasted-gaps number does not.
- Caveat: 10 designer boards used the outline-box fallback (no closed Edge.Cuts). Zones excluded. The raw region count is also affected by pad-free corners, so a scoring use would need a separate design.
- Files: runs/builder/pcb-rrra/free_space.json, scripts/free_space_regions.py, scripts/free_space_stats.py, tests/test_free_space_regions.py, registry/runs/2026-10-20-builder-rrra-free-space.json.

Next: pcb-n67j step 3 (table, cluster, one change for fr-time600-v1) is now unblocked.
