task: pcb-981x v25 hidden test (Step C) + pcb-u99l placement-v6 screen      status: partial (both open)
did:
- Launched v25's hidden test bare at 18:26 after checks (eval/ router/ clean, no job live, eval/ unchanged since
  e78b16f9, October 3 of 4): job promote-fr-keepout-v25-20261015-182655, 209 boards, HEAD 0c23b5ed. Noted in pcb-981x.
- Wrote scoreboard/tools/e9_screen.py (SCREEN rules in docstring before any v6 row read) + 12 made-up-row tests.
- placement-v6 SCREEN FAIL vs placement-v4-place-v2-rs-e9-r1 (noted in pcb-u99l; no more v6 runs).
- Filed the clean-counts request for tools/holdout (pcb-qbfk), snippet checked on made-up logs.
results: scoreboard/reports/e9-screen-placement-v6.md/.json (+ -table.md/.json): clean 13 vs 13, same boards, lost 0,
  T0/T1 1 -> 0, mean T2 +.001466; layout better on wasted gaps and area/connection, side by side a 1e-6 tie, WORSE
  on via spots 6.4615 -> 6.6154 -> way (b) fails. Counted DRC errors 126 -> 70 (beside, not a tier).
files: scoreboard/tools/e9_screen.py, scoreboard/tests/test_e9_screen.py, scoreboard/reports/e9-screen-placement-v6*,
  comms/rfc/2026-10-15-holdout-status-clean-counts.md, runs/referee/pcb-981x/rfc_status_check.sh
commands that worked:
  uv run python scoreboard/tools/e9_tables.py place-v2-rs <stem>-table <best dir>::<tree> <cand dir>::<tree>
  uv run python scoreboard/tools/e9_screen.py <stem>-table.json <stem> <best run> <cand run>
dead ends: `tools/holdout --status | tail` reads "0 of 4" (sandboxed, state unreadable): only bare calls count.
next:
1. Poll BARE: `tools/holdout --status promote-fr-keepout-v25-20261015-182655` (about 3 h from 18:26). When answered,
   record "hidden_test": {"decision": "promote-fr-keepout-v25", "need": "not-worse", "answer": ...} in a report
   (scoreboard/reports/e9-dev-v25-confirm.json or a new e9-hidden-v25.json) and pcb-981x. A yes is HALF the rule:
   v25's clean count >= v21's comes from the human's reading of out.log (or pcb-qbfk's status line if applied).
   No promotion (set_champion) until the lead rules with both halves. A no keeps v21.
2. Only after the hidden run ends: pcb-u99l job 2 (joint-search-v3) per screen.json, then its word with e9_screen.py
   (same best); then v29/v30 screens (pcb-3pzo, pending.txt) as the lead orders.
