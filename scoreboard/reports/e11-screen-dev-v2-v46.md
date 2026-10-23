# fr-keepout@v46 on dev-v2-rs2 under e11: line_gain NO

line_gain: verdict no; rule: lead's stop rule in pcb-olus after run 1 (job stopped): (b) no board outside the 45 clean in run 1: gained = 0; run 1 clean 45 vs 45; vs: fr-keepout@v40 (e11 r1-r3 on dev-v2-rs2, provisional router champion; pcb-16b5, pcb-d5az)

Mode stopped (job e11-v46-screen-20261023-001809, exit stopped). Bar: v40 clean in every run 45 ({'small': 26, 'medium': 11, 'large': 8}).

| run | clean | small | medium | large |
|---|---|---|---|---|
| v46 r1 | 45 | 26 | 11 | 8 |

Horticulture (large) per run: r1 clean False, opens 3, T3 1
- r1 unconnected_legal 1, deleted_copper 2, error_types {"annular_width": 201, "drill_out_of_range": 3, "malformed_courtyard": 3, "solder_mask_bridge": 24, "track_dangling": 1}
- r1 candidate.log: dangling-clean: rounds=8 deleted=9 left=0 | dangling-guard: rounds=8 deleted=9 undone=0 opens before/after=2/2 | dangling-trim: found=0 trimmed=0 opens before/after=2/2 | dangling-trim (post-retry 2): found=1 trimmed=1 opens before/after=1/1 | post-retry 2: score [0, 1, 230], 15 s, kept yes | dangling-trim (post-retry 3): found=1 trimmed=1 opens before/after=1/1 | post-retry 3: score [0, 1, 230], 15 s, kept no | {"router": "fr-keepout", "threads": 1, "seed": 0, "seed_inert": true, "budget_s": 560.0, "permissive_keepouts_removed": 0, "power_layers_to_signal": 0, "mask_clearance_floor_mm": 0.0, "edge_keepouts_g

Rows sha256: {"bar1": "9a7ca124a35051fb56f864e1567566ffb265c1b778685eb4b820a342e2ce4ce2", "bar2": "bd72623a72fba7e0c4e3660f4e78a38031046438eecbfd2d7770e670c92f151f", "bar3": "efcc43ae38f89fc6353c6a48af36e4793e6def16116d8d9e82e57494741e500e", "cand1": "c93ceeccce9cfb3e091709afb354678af49f224fe29ffdb6666e49b7e93027c1"}
Main-tree read accepted by: ['only_e12_stage']
Tidy / structure numbers decide nothing (owner's answer of 2026-10-21, option (a)).
