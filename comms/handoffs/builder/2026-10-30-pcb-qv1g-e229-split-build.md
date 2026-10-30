# Handoff: pcb-qv1g (E229 step 5), closed
Built the PA split inputs on P8000. Nothing launched (gpu slot held by e228use until ~05:20).

- H (hole): S1 after pre-pass minus all 8 PA nets; 16 designer nets (same as S1) absent; no copper of ours. Copy-DRC: 0 new errors.
- Z (flat): our PA, vias (24) removed, one layer per pad-to-pad piece, 16 nets dropped (2891.6 mm). Copy-DRC: 0 shorts, 0 clearance, 7 tracks_crossing between our own PA wires. Searched all 2^13 layer assignments: best still 7 crossings (5 pieces off the designer's layer). So our PA path cannot go flat without crossing itself. Z is not a clean one-layer control: read its opens, not its DRC. Lead may call this finding itself (PA needs >=7 layer changes in our XY path).
- Job: router/e229_job.py --only H1,H2,Z1,Z2 (copies of H/Z); not run end-to-end, only syntax-checked.
- Launch (next bead pcb-n1mx): tools/gpu-run e229s uv run python router/e229_job.py --only H1,H2,Z1,Z2 --jobs 4 --out runs/builder/e229s
- Read rule: runs/builder/e229/split_launch.md.

Files: router/e229_swap.py (split mode), router/e229_job.py, scripts/e229_split_check.py, runs/builder/e229s/{H,Z}/.
Quirk: pcbnew LoadBoard after SaveBoard in the same process broke; drop step runs as a subprocess (dropnets mode).
