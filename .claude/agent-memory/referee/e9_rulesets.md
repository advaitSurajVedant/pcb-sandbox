---
name: e9-rulesets
description: pcb-mrxc e9 clean rule — per-board rule sets (eval/rulesets.py), designer lists, KiCad 9.0.8 rule precedence facts, step status and NEXT
metadata:
  type: project
---
pcb-mrxc (P0, human-approved 2026-10-14, budget 3 referee steps). Step 1 DONE 10-14 (cycle 20261014-200509-c1).

Built: eval/rulesets.py (e9 content, NOT yet released) + eval/tests/test_rulesets.py (9 pass).
`uv run python -m eval.rulesets build <dev-v2|place-v2> runs/referee/pcb-mrxc/rs/<suite> --jobs 6` (~5 s a suite).
Staged per board: input.kicad_pro, input.kicad_dru, input.rules.json (value + reason), input.designer.json.
Checks: runs/referee/pcb-mrxc/check_dru.py (91/91: an injected track 0.01 under the widest net's min gets exactly
one track_width hit at that min; 84 boards exercise an "e9 width" rule); summarize.py writes
scoreboard/reports/e9-rulesets.md + e9-designer-errors.json.

Facts learned (KiCad 9.0.8, verified in runs/referee/pcb-mrxc/exp/):
- later .kicad_dru rules win; custom rules can go below board min_track_width / min_clearance and override class
  clearance; net-class track_width alone is NOT checked by DRC (so width needs a custom rule).
- intersectsCourtyard('REF'), memberOfFootprint('REF'), NetClass ==, hasNetclass() all work.
- Default class at priority -1 OUTRANKS named classes at priority >= 0 (eval/widths.classes_of) → width rules keyed
  on NET NAMES grouped by effective width, never on class names.
- Neither suite has designer copper (references are placed, unrouted): fine-pitch exceptions come from pad gaps.
- designer "capped" must count only types holding counted errors (silk/lib warnings hit 199 too and do not matter).

Numbers: dev-v2 56 boards (26/13/17 small/medium/large), 31 with designer errors; place-v2 35 (12/18/5), 17 with
designer errors (courtyards_overlap only). Capped designer lists (3, dev-v2): Horticulture annular_width,
badge2016 solder_mask_bridge, karabas-nano solder_mask_bridge.

NEXT (step 2): move rule sets into eval/suites with sha256 manifest + overlay (like eval/w1_cases.py); metrics:
rule-set DRC, exempt by (type, sorted item uuids) vs designer list, T3 + T3_all, left-out errors and teardrop
count in detail, drop e8 width/neck own-checks; complete capped lists (footprint-group partition) or flag rows;
canaries (designer-only courtyard overlap clean; track near pad not clean; placed-part overlap fails P0);
EVALUATOR="e9", re-pin test_p1_release, release record with the tree rule. Step 3: score v21/v23/v25 dev-v2 and
grid/placement-v4/joint-search-v2 place-v2 (e8 job ENDED exit 0 at 20:28; read nothing from it; no waves 2-3).
