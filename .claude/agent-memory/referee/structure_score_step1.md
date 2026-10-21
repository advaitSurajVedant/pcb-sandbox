---
name: structure-score-step1
description: pcb-nc4l structure score: tool scoreboard/tools/structure_score.py (out of eval/ until the release after e10); designers' raw boards need a KiCad resave; split-rule saturation
metadata:
  type: project
---
pcb-nc4l step 1 done 10-21 on v34 e9 r1 dev-v2 (56 boards, 21 s): runs/referee/pcb-nc4l/NOTE.md + json/table.
Tool lives under scoreboard/ until step 3's release (the lead's override: the e10 tree guard fails on extra eval/ files).

KEY LESSON: connectivity.raw_board files are OLD KiCad formats ("module" parts): rulesets.read_pads returns 0 pads
silently, and 10 of 56 use renamed copper layers (Top/Bottom). Read KiCad 9.0.8's resave (pcbnew Load+Save; proved
copper-identical, pads = suite input's). e9's stored designer layout numbers were computed on raw (layer-name-agnostic
pairing, so fine). Any new designer-side geometry must use the resave.
Facts: KiCad's GetBoardPolygonOutlines closes all 56 dev-v2 outlines (builder's own reader failed on 10).
Open: split rule (gap <= 1.25c) marks 419/481 designer group nets as splits -> proposed "gap < w+2c" before release.
NEXT: v34 r2-r3 + js-v5 r1-r3 place-v2, then step 2 (check); see [[e10-release]] for the job order.
