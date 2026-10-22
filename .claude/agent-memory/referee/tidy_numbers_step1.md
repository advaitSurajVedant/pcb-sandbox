---
name: tidy-numbers-step1
description: pcb-932l tidiness release step 1 (10-22): tools, pick, floors, the lead's rulings (m5/m3/m6, per size band), what step 2 must do
metadata:
  type: project
---
pcb-932l STEP 1 DONE 10-22 08:43 (cycle 20261022-082316-c1). Report scoreboard/reports/tidiness-numbers-e11.md/.json.
Tools: scoreboard/tools/tidy_numbers.py (own m1-m7; builder's defs, wider neighbour reach) + tidy_gain.py (word
tidy_gain, CHOSEN dict = (side, floor); reads stored run folders, checks routed sha vs rows; designers =
runs/referee/pcb-nc4l/designer_k9 checked vs structure record designer_source_sha256; c = record c_mm).
Work files runs/referee/pcb-932l/ (compute.py 3 s for 224 boards, analyze.py = pick rule, report.py generates the md).

RESULT: pick m5 side-by-side, m3 bends, m6 bundles, m4 axis (two-sided count); floors .001/.029/0/.001.
v37 runs repeat (median spread 0) -> floors at rounding step; the median over boards is the real guard.

LEAD RULED (REVIEW c20261022-082316-c1, on the bead): (1) m4 ONE-SIDED like m1 -> CHOSEN = m5, m3, m6 (m4 shown
both ways). (2) DOMAIN PER SIZE BAND: M per chosen number per band; yes iff clean-rule conditions on all boards AND
>=2 chosen closer in some band AND no band worse on any chosen (floors per band from the same A/A controls).
Step 2 starts with: edit CHOSEN + band split, re-run controls.py + report.py. 10-22 09:05 cap still full (7 to go).
v41 (via pass) recorded not screened (evaluated line carries the reason text; lead ruling beats ADR-0004 amendment).

STEP 2 (cap <= 3 of 20; after d354e01e leaves): move tidy_numbers into eval/ (new e12 content + tree rule, E12 pins in
test_p1_release), freeze designer values into records, rows identical in every tier, canaries (added vias/zigzag on a
copy of a clean route read worse), tests green, release RFC (In short). Lesson: builder used c=0.2 on every board
(no input.rules.json in stored runs) - say so when comparing builder vs scorer m5/m6.
