# Handoff: referee, pcb-mrxc step 2b-0a (rulings R1 + R2), cycle 20261014-225952-c1
Status: step DONE, task stays in progress. Next for the Referee: pcb-mrxc 2b-0b (R3's control on 91 boards).

## What changed (e9 content, not released)
- R1, eval/rulesets.py: `designer_sets(raw)` = the board-rule keys the designer's own file sets (a KiCad 4/5 file's
  setup: trace_min, via_min_size, via_min_drill, hole_to_hole_min; from KiCad 6 on, its .kicad_pro).
  `board_rules(pro, own_keys)`: a key outside it is the fab standard, whatever the converted project says; each value
  records `designer_file_sets`. build_one reads the raw board through connectivity.raw_board (fails if missing).
  All 91 raw boards are KiCad 4/5 and none sets edge or hole clearance.
- R2, eval/refill.py + eval/refill_pcbnew.py: the system Python's pcbnew (9.0.8, the same KiCad tools/kicad-cli runs)
  fills every zone that is not a rule area on a copy with the rule set beside it; only the new fills go back into the
  scorer's tree (matched by zone uuid, fill flag set), so nothing else moves. Fails closed (an error row) on a zone
  without a unique uuid, a zone count that differs, or a pcbnew version other than the DRC's.
  metrics.tiers refills every rule-set board before its DRC and connectivity (record in detail `zone_refill`, added
  to both readers' DETAIL_KEYS; test_w1_cases' E9_KEYS updated); legal-completion rounds keep that fill minus pruned
  copper (no second refill); integrity still reads the files as written. rulesets.designer_list DRCs a refilled copy
  of the reference (record `zone_refill` in input.designer.json; reference_sha256 stays the file's own).
- Boards without a rule set (other suites, old canaries) are not refilled: they score as under e8.

## Result: runs/referee/pcb-mrxc/s2b0a.json (freeze.py; both suites as they were: s2b0a/before/)
- Refrozen 91 of 91 boards (56 dev-v2-rs, 35 place-v2-rs). Only one value moved: copper to board edge 0.5 -> 0.3
  (fab standard) on every board. Hole clearance was already 0.25 "fab standard". Classes and width rules unchanged.
- Files that moved per board: input.kicad_pro, input.rules.json, input.designer.json only. input.kicad_dru,
  input.required.json, input.layout.json and every old case file kept their sha256 (checked per board, 0 unexpected).
- Designer lists: no suite reference board has a zone (references are placed boards without copper), so the refill
  changes none: dev-v2 1698 errors before and after (same types), place-v2 112 before and after.
- Tests: eval/tests/test_refill.py (4: refill deterministic and fill-only; a fill shifted 2 mm gives zone clearance
  errors before the refill and 0 after; rule areas skipped, missing uuid and version mismatch fail; R1 keys) plus
  test_rulesets, test_w1_cases, test_rs_e9, test_layout, test_connectivity: 54 pass.
- Smoke row (informational, s2b0a/smoke_tiers.py, AmpOne designer copper from pcb-h325's control, nothing dropped):
  T3 385 -> 12 (starved_thermal 2, track_dangling 2, track_width 8), T1 0, required joins 309 of 321 after the legality
  cut, 2 zones refilled. T0 reads false: the control adds zones the input lacks; R3 does not name T0, 2b-0b should
  say how it reads the control's T0.

## For 2b-0b
- Control = pcb-h325's transplants (runs/referee/pcb-h325/tmp/control/) with copper on suite-netless pads dropped;
  run smoke_tiers.py's pattern over 91 boards (place-v2 needs reference.kicad_pcb, see e9 memory); Z-refill opens are
  pre-ruled (report, don't fail).
- 2b-ii must pin eval/refill.py and eval/refill_pcbnew.py (test_p1_release is red until then, as before).
- Lesson: a pcbnew subprocess needs absolute paths (LoadBoard returns None on a relative one in another cwd).
