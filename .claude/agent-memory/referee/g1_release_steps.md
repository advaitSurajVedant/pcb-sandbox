---
name: g1-release-steps
description: Release g1 (promote comparison, pcb-sy38) RECORDED and closed 2026-10-13: release commit 4507179, both tree guards accept g1's four files by blob id; how a release's record step was done in two 45-call steps, and what stays stopped on purpose
metadata:
  type: project
---

pcb-sy38 = release g1 of the promote comparison (request comms/rfc/2026-10-11-promote-comparison-release.md,
accepted; it has its "## Recorded" paragraph). CLOSED 2026-10-13. See [[rule-a-null-champion]] for the request and
the patch, [[h2-record-tree-rule]] and [[place-section6-gate]] for the two guards.

- Release commit 4507179 (the driver's commit of step 1). Blob ids: PROTOCOL.md b23c463, compare.py c6d013a,
  test_compare.py cc90e25, test_p1_release.py 42915d7. eval/VERSION stays e7. RELEASES line at dde3602.
- Report: scoreboard/reports/2026-10-13-g1-release.md/.json (COMPLETE; generator runs/referee/pcb-sy38/g1_report.py).
- place-v2 tree rule: RULE (h2's) unchanged + RULE_G1 (g1 branch = a tree naming eval/compare.py,
  eval/tests/test_compare.py or eval/tests/test_p1_release.py against 9bf28c5); hash gate
  runs/referee/pcb-sy38/tree-rule-g1.json (step `fix-g1`). Shown ok on HEAD and on 14 stored heads, each with the
  same fields as before.
- Section-6 tool: R7 amendment 3 (g1 tree = one naming eval/compare.py or eval/tests/test_compare.py against
  fdd5eef); hash gate runs/referee/place-v1-section6/amendment3-r7.json (step `amend3`). It still computes e7's
  comparison; a reading of place rows under g1's comparison is NOT built.
- Stopped in the main tree ON PURPOSE (scope B, not amended): compose_e7.py, rows_e7.py, verdict_v23_e7.py (own
  sets), rule_a_null_v21_e7.py, verdict_v22_e7.py (through the tools they call). Dev runs: worktree at fdd5eef.
- Open, the lead's ruling v: place_v2_version_run.py line 210 is reworded, with a test, before the first place-v2 run
  from a g1 tree. Small: the section-6 tool's usage text does not list `amend3`.
- Tests at the close: scoreboard 509 / 0 / 1 skip, eval 337 / 0.

Facts worth keeping:
- eval/compare.py IS among the files eval.place_suite can load (through eval/run_suite.py); those files use
  compare.aggregate only; g1 changed the docstring, GATE and decide() only. A tree rule's 'why' sentence must say so.
- fdd5eef names eval/tests/test_p1_release.py against 9bf28c5, so an "old" commit can fall on a new branch of a
  widened rule: assert the old keys only for commits that passed before.
- The hash-gate files live under runs/: the amendment's text and hash must also go into the committed report JSON.

**Why:** step 1's first try was taken back because 30 tool tests read the live eval/ tree; step 2 stopped partial
because 23 of 45 calls went to reading and refused commands before the first write; step 2b fitted (about 42 calls).

**How to apply:**
- A record step of a release = two steps of 45 calls: (record + release check + report + tests), then (guard
  amendments + showing + tests + close). Say so when the order arrives, not at call 34.
- The closing step's shape that fitted: the ruling first, in one file, before any guard edit; fix the amendment's
  hash BEFORE the first stored head is read; ONE records script with sub-steps (showing, r7, scope) whose JSONs the
  report generator takes whole; ONE apply script that checks every anchor "found once" before writing; both full
  test sets and the generator in one Bash call; ONE close script that checks, appends the request's paragraph, posts
  the note, reads it back, closes and fixes the memory index, every figure read from the report's JSON.
- A widened guard: the old branch returns the same keys and values as before (test it against the tool from git at
  the last commit), the new branch adds keys; tests take the gate's file as a parameter, none writes the real one.
- A release check "from the released module" = import the request's own check script unchanged, point its folder
  name at a new folder, build the module from the bytes whose blob id was asserted, take the older side from git by
  the helper, compare every key and the table's bytes, add the script's own mutant as a control (8 s).
- A closed tool's guard that stops in the new tree: do not edit it; point its name at the helper inside your own
  process and say so in a ruling for the lead.
- A test of a closed tool never reads the live eval/ tree: hand the guard's reading in; the stop that must be seen =
  ONE test that reads HEAD, listed as expected red beforehand. Rehearse an eval/ change with rehearse.py a|b.
- Refused Bash forms (each costs a call, see [[bash-permission-check]]): rg -g '!name'; a backslash inside an rg
  pattern; git diff -U0 between two revisions written with ^ or ~; a long quoted text as an argument. Put git reads,
  bd notes and long texts into a script file from the start.
- A read-back marker must not be words the order's own text holds: close2b.py took the bead description's
  'STEP 2 DONE <time>' for the posted note and closed without it (fix_note.py posted it after the close).
  Read back by the dated words, or count the bead's notes before and after; do the close in its own call
  after the read-back printed true.
