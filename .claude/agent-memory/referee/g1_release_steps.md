---
name: g1-release-steps
description: Release g1 (promote comparison, pcb-sy38): steps 0 and 1 done, step 2 (record) PARTIAL 2026-10-13 07:08 (RELEASES line + release check PASS + report published; guards not amended yet); what the closing step needs, the release-check variant, refused Bash forms
metadata:
  type: project
---

pcb-sy38 = release g1 of the promote comparison (request comms/rfc/2026-10-11-promote-comparison-release.md,
accepted). Referee steps of 45 calls each. See [[rule-a-null-champion]] for the request and the patch.

- STEP 0 DONE 2026-10-13 05:59 (handoff 2026-10-13-pcb-sy38-step0.md): tool tests no longer read the live eval/ tree.
- STEP 1 DONE 06:28 (handoff ...-step1b.md): patch applied; release commit 4507179 (the driver's commit of that
  step). Blob ids: PROTOCOL.md b23c463, compare.py c6d013a, test_compare.py cc90e25, test_p1_release.py 42915d7.
- STEP 2 PARTIAL 07:08 (handoff 2026-10-13-pcb-sy38-step2a.md): points 1 to 3 done. Start rule held (497 / 1 failed =
  the listed test / 1 skipped). g1's line is in eval/RELEASES (07:01:06). Release check PASS from the released module
  (18 lines, 0 differ from column A, C2 0, 12 pairs 0 differing, 4 controls none holds, decision_changed 1; control
  caught). Report scoreboard/reports/2026-10-13-g1-release.md/.json published as PARTIAL. eval tests 337 / 0.
- LEFT (the closing step): place-v2 tree rule amendment (point 4), R7 amendment 3 (point 5), tests, the request's
  closing paragraph, scope paragraph, close. Design + facts: runs/referee/pcb-sy38/ruling-step2.md and discover.json.
  Until then no run or verdict on any suite counts and one scoreboard test is red on purpose.

Tools of step 2 under runs/referee/pcb-sy38/: step2_record.py (start; note), g1_release_check.py [--mutant],
g1_report.py (state turns COMPLETE when tree-rule-showing.json, r7-amendment3.json, scope-b.json exist),
discover.py, note_partial.py (copy it for the closing note).

Facts worth keeping:
- eval/compare.py IS among the files eval.place_suite can load (through eval/run_suite.py); those files use
  compare.aggregate only; g1 changed the docstring, GATE and decide() only. A tree rule's 'why' sentence must say so.
- Only joint-search-v2's place-v2 records hold the key tree_rule_ok; the grid's and placement-v4's wave records
  were not found by a key scan (find them through their rec.py before the showing).

**Why:** step 1's first try was taken back because 30 tool tests read the live eval/ tree; step 2 stopped partial
because 23 of 45 calls went to reading and refused commands before the first write.

**How to apply:**
- A release check "from the released module" = import the request's own check script unchanged, point its folder
  name at a new folder (so the request's files are not overwritten), build the module from the bytes whose blob id
  was asserted, take the older side from git by the helper, then compare every key and the table's bytes. Add the
  script's own mutant as a control. It ran in 8 s.
- A closed tool's guard that stops in the new tree: do not edit it; point its name at the helper inside your own
  process and say so in a ruling for the lead.
- A record step = two steps of 45 calls: (record + release check + report + tests), then (guard amendments + showing
  + tests + close). Say so when the order arrives, not at call 34.
- A test of a closed tool never reads the live eval/ tree: hand the guard's reading in; the stop that must be seen =
  ONE test that reads HEAD, listed as expected red beforehand. Rehearse an eval/ change with rehearse.py a|b.
- Refused Bash forms (each costs a call, see [[bash-permission-check]]): rg -g '!name'; a backslash inside an rg
  pattern; git diff -U0 between two revisions written with ^ or ~; a long quoted text as an argument. Put git reads,
  bd notes and long texts into a script file from the start (step2_record.py's note() posts with the clock time).
- Many exact text edits = one apply script that checks every "found once" before writing.
