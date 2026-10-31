# Builder handoff 2026-10-30: pcb-seba (E256 step 1), closed
Result: STOP LINE HIT. Informational numbers. No whole-board run was made.
Ribbons alone on the empty board, each bus on the layer v40 routed most of its nets on:
- Once-counted kept mm: 110 of 2518 designer mm on the 5 boards (srambo 6, Control 0, tiny 83, wavegen 0, thermal 21).
- v40 keeps 1319 on the same boards; the GO line is 1719. Out of reach, so the lead stops E256.
- Wires laid of planned: srambo 6/58, Control 44/196, tiny 36/63, wavegen 4/7, thermal 17/50 (all core copper, direct wires included).
- Why: whole-bundle drop when one member has no path. srambo no_path_cap 42 of 58; Control no_path_room 77.
- New DRC errors against the input: 2 on srambo, 0 on the others.
Part A: the P8000 designer file names its layers Front/Back, so tools/autopsy.parse_board read 0 copper (D=0).
scripts/e256_lib.py renames them; e255_split.py uses it. Fixed once-counted total: designer 12483, kept 5291 (0.424),
L 721, A 3285, O 3186. The 5 boards are unchanged.
Code: flag PCB_E256_LAYERS=<routed board> (default off) in router/bundle_core/corridor.py.
Scripts: scripts/e256_alone.py (run with system python3: pcbnew), e256_lib.py, e256_stats.py.
Files: runs/builder/e256/alone.md, per-board stats.json and DRC reports beside it.
Left for the lead: stop E256 with a lesson naming the part that failed: ribbons not laid alone (laid counts above).
tools/autopsy.py needs the Front/Back layer fix (RFC; tools/ is human-owned).
