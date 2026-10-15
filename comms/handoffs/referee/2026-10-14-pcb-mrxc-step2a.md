# Handoff: pcb-mrxc step 2a (cycle 20261014-204009-c1), referee

In short: the scorer now judges each of the 91 suite boards by its own rule set, and an error counts only if the
designer's own board did not already have it at the same parts in the same places. Every scored board keeps both
counts: all errors, and the errors left after taking out the designer's own. The second count is the one that
decides "clean". The rule sets are frozen with the two suites, and nothing loads a changed copy. Tests pass. Nothing
has been released or scored yet. No answer needed from the human.

## Done
- eval/suites/rs/dev-v2-rs (56 boards: 26 small, 13 medium, 17 large) and eval/suites/rs/place-v2-rs (35 boards: 12, 18, 5),
  frozen with `uv run python -m eval.rulesets freeze <suite>`. In the new "rs" form, each case is the old case plus
  four files: input.kicad_pro, input.kicad_dru, input.rules.json and input.designer.json. The manifest has a sha256
  for every file, and successor_of holds the old manifest's sha256.
- eval/rs_cases.py (new): resolve, load, overlay, cases, place_view. It refuses a changed file, an unlisted extra
  file and any destination under eval/suites.
- eval/metrics.py (EVALUATOR "e9"):
  - designer_of: when the e9 .kicad_dru mark is present without a designer list, it raises.
  - split_errors: an error is left out only if the type and the sorted uuids match, each designer entry is used
    once, no item is drawn copper, and every footprint owner is at the designer's position (1e-3 mm, 1e-2 degrees,
    same layer).
  - Rows have T3_all and T3_drc_errors (= T3_all − left out). clean_pass reads the latter.
  - New detail keys: rule_set, counted_types, left_out {n, types, first 50}, designer_capped, teardrops.
  - Pruning only uses counted errors.
  - Rule-set boards: e8's net-floor and neck checks are off, and the own width floor is 0.1 mm (it catches 0 mm
    tracks only). Boards with no designer list score as under e8.
- eval/rulesets.py: the designer list now records owner (item → footprint) and at (footprint → positions). Also
  adds the `freeze` CLI.
- eval/run_suite.py, eval/e2e.py, eval/place_suite.py:
  - They handle the rs form, which is checked before w1.
  - e2e carries the .designer.json beside the placed board, and deletes a placer's own copy when the input has none.
  - DETAIL_KEYS gets the 5 e9 keys after the two form keys.
- Tests:
  - eval/tests/test_rs_e9.py (new, 8 pass). One of them is a KiCad test: the designer board has T3 0 and
    T3_all = n, and moving a named footprint 0.01 mm makes its errors count.
  - test_w1_cases' key-order test now expects the e9 keys last.
  - Full eval tests are green (381 s) except test_p1_release, which is deselected and expected red until 2b pins
    the new files.
- Informational check: runs/referee/pcb-mrxc/s2a_check.py → s2a_check.json, ok: true. The frozen files equal
  step 1's, and on 3 dev-v2 and 2 place-v2 designer boards T3 = 0 and T3_all = left out = the designer count.

## Open / caveats
- place_view's default destination, runs/suites/place-v2-rs, is shared. Concurrent place runs must each pass their
  own destination.
- Under e9, w1 suites score e8-style because they have no designer list. The rs form supersedes w1.
- 3 dev-v2 designer lists are capped:
  - Horticulture: annular_width.
  - badge2016 and karabas-nano: solder_mask_bridge.
  Step 2b completes them or flags their rows.

## NEXT
pcb-h325 step 1: required-connection lists for the 91 boards from runs/fixtures/<id>/raw.kicad_pcb, plus a
before/after table. After that: h325 step 2 (T2 over required connections, the four layout numbers, DETAIL_KEYS),
then pcb-mrxc 2b (capped lists, canaries, pins in test_p1_release and the HEAD guard, one request for eval/VERSION
e9).
