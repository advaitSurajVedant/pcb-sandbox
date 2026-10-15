# Handoff: pcb-mrxc step 1 (cycle 20261014-200509-c1), referee

In short: the first part of the new "clean board" scorer is done. Every board in the two main test suites (56
routing boards, 35 placing boards) now has one written rule set, made from the fab's standard limits, the board's
own stricter rules, and narrow exceptions only inside parts whose own pads need finer limits. Each value comes with
a reason. I also ran the checker once on each designer's own board with that rule set, so we know which errors the
designers' boards already have and must not be blamed on our tools: 31 of the 56 routing boards and 17 of the 35
placing boards have some. The scorer itself has not changed yet, and nothing has been scored. No answer needed from
the human.

## Done
- eval/rulesets.py (new, e9 content, not released) + eval/tests/test_rulesets.py (9 pass). The docstring holds
  the fab limits with sources and every rule. CLI: `uv run python -m eval.rulesets build <suite> <out> --jobs 6`.
- Staged rule sets: runs/referee/pcb-mrxc/rs/{dev-v2,place-v2}/<id>/ input.kicad_pro, input.kicad_dru,
  input.rules.json (each value + reason), input.designer.json (the designer list: type, severity, sorted item uuids).
- Check: runs/referee/pcb-mrxc/check_dru.py → 91/91 ok (KiCad 9.0.8 reports an injected track 0.01 mm under the
  widest net's minimum at exactly that minimum; 84 boards exercise an "e9 width" rule); every designer uuid exists
  in the input board.
- Tables: scoreboard/reports/e9-rulesets.md (fab limits once, short table, designer errors by type, capped lists),
  scoreboard/reports/e9-designer-errors.json.
- Fix found while testing: KiCad gives Default (priority -1) precedence over named classes of priority >= 0, so
  width rules are keyed on net names grouped by effective width, never on class names.
- e8 job e8-s8-dev-w1-20261014-165240: `tools/gpu-run --status` says finished exit=0. Nothing read from it.

## Numbers (informational until e9 is released)
- dev-v2: 56 boards (small 26, medium 13, large 17); designer errors on 31: annular_width 3/492,
  courtyards_overlap 22/117, drill_out_of_range 3/172, malformed_courtyard 5/55, solder_mask_bridge 14/862.
  3 part exceptions, 1 part without courtyard (OpenHardwareExG_Shield U1, by net).
- place-v2: 35 boards (small 12, medium 18, large 5); designer errors on 17, all courtyards_overlap (112).
  18 part exceptions, 2 without courtyard (OpenHardwareExG_Shield U1, stm32f407riser U1).
- Designer lists capped at 199 (incomplete): Horticulture_Light_EQ annular_width, badge2016 solder_mask_bridge,
  karabas-nano solder_mask_bridge (all dev-v2).

## Next (step 2, then step 3)
1. Move the rule sets into eval/suites/ (sha256 manifest + overlay like eval/w1_cases.py), dev-v2, place-v2 and
   their w1 forms (same boards, same rule sets).
2. eval/metrics: DRC with the board's rule set (replaces e8's width/neck checks); an error counts toward T3 only
   if the designer list has no error of the same type on the same item uuids; keep T3 and T3_all, left-out errors
   in the detail; joints without teardrops counted in the detail only; clean_pass on the new T3.
3. Capped lists: complete by DRC on footprint-group partitions, or flag rows whose exemption rests on a capped type.
4. Canaries: designer-only courtyard overlap = clean; routed track too close to a pad = not clean; placed-part
   overlap fails P0. EVALUATOR="e9", re-pin test_p1_release, release record with the tree rule e9 runs count under.
5. Step 3 (after release): one run each of v21, v23, v25 on dev-v2 and grid, placement-v4, joint-search-v2 on
   place-v2; per-suite tables in scoreboard/reports/ (clean per size band first, then mean T2, counted errors).

Note: `bd update --notes` replaced the bead's notes; I put the lead's four notes back with --append-notes.
