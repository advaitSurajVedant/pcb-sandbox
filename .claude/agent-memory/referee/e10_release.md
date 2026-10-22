---
name: e10-release
description: pcb-u6kj CLOSED 10-21: e10 = 600 s on dev-v2 + designers' wide widths (eval/wide.py, rs2 suites); bars dev-v2 v34 42/56, place-v2 js-v5 19/35; wildcard + E0 lessons
metadata:
  type: project
---
pcb-u6kj (owner's answers (a) and (c) of 2026-10-20 15:02). Owner set eval/VERSION = e10 in 6be720d5 (10-20 18:25).
CLOSED 10-21 18:20. RELEASES lines e10, dev-v2-rs2, place-v2-rs2 = 6be720d5. Guard scoreboard/tools/e10_tree_rule.py.
PROTOCOL.md has NO e10 section ON PURPOSE: eval/PROTOCOL.md is under eval/, pinned by blob in e10_tree_rule.py (only
RELEASES exempt), so editing it turns the guard red in the main tree (I did it 10-21 19:00 and restored it). Draft:
runs/referee/pcb-9f4t/protocol-e10-section.md; it goes in with the next release's staged content (note on pcb-nc4l).
E0 for e10 dev runs = pcb-9v24 (after the running jobs).

Staged code: eval/wide.py, suites eval/suites/rs/dev-v2-rs2 (manifest "budget" 600) and place-v2-rs2;
run_suite.budget_of; metrics.EVALUATOR "e10". Width reaches the router only through .kicad_pro classes, the scorer
only through .kicad_dru -> write both.

KEY LESSON: KiCad DRC expressions: a string LITERAL holding * or ? is a WILDCARD pattern, and string == is
case-insensitive. e9's frozen class-width rules use the same == form (latent).
IDENTITY LESSON: a guard that wants the record line can't pass the approval commit -> e10_tables checks content == e10
on the run tree + guard ok on the main working files.

BARS (scoreboard/reports/, tool e10_tables.py sha 2b34f3e4, --e9 DIRS gives the lost list):
- dev-v2 v34 r1: 42/56 (25/10/7), mean T2 .983057 (e10-bar-dev-v2-v34).
- place-v2 js-v5 r1 (pin34): 19/35 (11/7/1), T1 1 (NavigationThing, as e9), mean T2 .94898 (e10-bar-place-v2-js5);
  lost vs e9's 21: avr_frs_shield (7 opens, all wide nets), iCE40-IO (GND, wide). open_nets.py = informational.
E0 LESSON: the PLACE runner keeps <board>/routed_drc.json (35/35); the dev runner keeps none. `ls` a board folder
before writing an E0 line (I first wrote "none" from the dev bar's text and had to fix it).
