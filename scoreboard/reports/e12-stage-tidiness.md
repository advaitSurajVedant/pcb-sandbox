# e12 staged: tidiness numbers on every row, tidy gain per size band (pcb-932l step 2, 2026-10-22)

Staged in the main tree, NOT live: eval/VERSION stays e11 until the owner commits e12
(comms/rfc/2026-10-22-e12-release.md). No tier, flag or rule of `tiers()` changes.

## The lead's rulings, as built (REVIEW c20261022-082316-c1)
- m1 vias per net and m4 axis share are ONE-SIDED: distance = max(0, x - designer) for m1, max(0, designer - x) for m4
  (fewer vias / more axis-aligned than the designer is never worse). m4 is shown both ways; it decides nothing.
- Chosen numbers (decide): m5 side by side, m3 bends per 10 mm, m6 bundles. m1, m2, m4, m7 shown only.
- Per size band (small up to 120 pads, medium 121-250, large over 250). tidy_gain = yes iff, on all boards, no clean
  board lost, no new short or integrity failure, mean T2 down at most .005; AND in at least one band the candidate
  is closer to the designer on at least 2 chosen numbers; AND in no band worse on any chosen number.
  Closer/worse = band median of per-board change in distance, beyond that band's floor.

## Floors per band (same A/A data as step 1: v37's 3 e10 runs on dev-v2-rs2; p90 of run-to-run change)
runs/referee/pcb-932l/s2/band_floors.py → band_floors.json; boards clean in all 3 runs 25 / 10 / 8.

| number | small | medium | large |
|---|---|---|---|
| m5 side by side | 0.0 | 0.0042 | 0.0 |
| m3 bends / 10 mm | 0.0012 | 0.0683 | 0.0028 |
| m6 bundles | 0.0 | 0.0286 | 0.0 |

## Checks (all pass)
- Stored rows identical: 4 stored runs rescored under staged e12 (v37 e10 r1, js-v5 e10 pin34 r1, v40 e11 r1,
  js-v5 e11 pin37 r1): 182 pairs, every tier and every stored detail key equal (91 s; s2/rescore_e12.py →
  rescore_e12.json). Keys new to e12 (tidy; and structure/added_zones on e10 rows) are left out; runtime echoes are
  left out as before, plus detail.zone_refill.runtime_s (a timing echo; 5 v40 rows differed there and only there).
- Frozen records: eval/tidy_records/{dev-v2-rs2,place-v2-rs2}.json (56 + 35 boards, keyed by the input layout's
  sha256, designer resave sha checked against eval/structure_records); designer numbers equal step 1's on all 56
  (s2/check_freeze.py); the numbers code is step 1's, byte for byte.
- Canaries (s2/canaries.py → canaries.json, 44 clean boards of v37 e10 r1): zigzags added (28 boards whose m3 is at
  or above the designer's) → verdict no, worse in large [m5, m3, m6], medium [m5, m3], small [m5, m3]; added vias →
  each board's m1 distance rises; designer numbers as the candidate → yes, closer on all 3 in every band; A/A → no.
- Controls under the per-band rule (controls.py): v37 r2 vs r1 (A/A) no, none lost; v39 r1, v34 r1, v40 r1 vs v37
  no (v40, v39, v34 each lose 1 clean board); every band median change of every chosen number is 0.0 (router
  versions change too few clean boards to move a band median: the rule as ruled).
- Tests: eval/tests + scoreboard/tests green, pinned (one float-compare test fixed, then the touched tests rerun).
  e12 pins in eval/tests/test_p1_release.py (E12_FILES, E12_READER_FILES; s2/pin_e12.py). The e11 tree guard stops
  e11 runs from this tree on purpose; e11_tree_rule.only_e12_stage accepts exactly the staged files.

## Files
New: eval/tidy.py, eval/tidy_records/*.json, eval/tests/test_tidy.py. Changed: eval/metrics.py (detail.tidy,
EVALUATOR e12), eval/run_suite.py and eval/e2e.py (row keeps detail.tidy), eval/tests/test_w1_cases.py,
eval/PROTOCOL.md §17, eval/tests/test_p1_release.py (pins); scoreboard/tools/tidy_gain.py (reads eval.tidy),
scoreboard/tools/e11_tree_rule.py (only_e12_stage) and their tests.

## After the bump (not done here)
RELEASES e12 line, an e12 tree guard with its content file, then tidy_gain beside line_gain on tidy-small versions.
