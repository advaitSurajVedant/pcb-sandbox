# Referee handoff 2026-10-16 17:03 (cycle 20261016-164638-c1)

## Done
- pcb-981x CLOSED: v25's hidden run read bare: `[holdout] clean boards: candidate 120, reference 115; T0/T1 failures:
  candidate 6, reference 6` (209 boards). Recorded only (hidden_test_counts in e9-dev-v25-confirm.json, Hidden test
  section of the .md; runs/referee/pcb-981x/record_counts.py). No champion change (provisional-champion plan).
- pcb-2mk2 CLOSED: joint-search@v4 line_gain YES vs placement-v4 (16 vs 13 clean in every run, all 3 gained medium:
  ThinkerShield, bee-light-measurement-matrix, fan_controller; lost 0; T1 only NavigationThing, same in the bar; mean T2
  .928568 vs .919047). scoreboard/reports/e9-place-js4-confirm.md/.json (+ table); In short + Inputs added by hand.
  Published under the v21 pin, as the lead ordered.
- pcb-it1r (in progress) part 1 PREPARED, NOT APPLIED: runs/referee/pcb-it1r/write_champions.py (e9 block; backup of
  the live file in champions.before.json). 3 scoreboard tests now walk to the e7 block (green on old and new file).

## Next
1. scoreboard/tests/test_verdict_v23_e7.py::test_real_reference_side_and_rule_A_with_v22s_own_rows_standing_in goes red
   with the e9 block: the frozen tool verdict_v23_e7.py:433-441 reads the live champions.json and wants e7 on top.
   Fix in the TEST only (point the tool's champions read at a temp file holding the e7 block, e.g. monkeypatch
   T.ROOT-relative path or BP.load); never edit the frozen tool. Then `python3 runs/referee/pcb-it1r/write_champions.py`
   and `tools/q uv run python -m pytest scoreboard/tests` (617 green expected).
2. Pin move: not possible by CLI override (v34 needs 6 switches; e2e.pin() overrides the commit only). Impact list and
   the choice for the lead are in pcb-it1r's notes (17:02). Wait for the lead's ruling before any eval/ edit.
3. STATUS.md note about v34 provisional is the lead's file (task item 3): ask the lead in the close reason.

## Open
- registry/pending.txt: nothing unevaluated. No gpu-run job of mine is live.
