task: pcb-t4e (hidden test for the promote decision on fr-keepout@v21, need not-worse, against v16)   status: IN_PROGRESS, the run is still running, no answer yet
cycle: 20261010-064838-c1 (poll step: 6 tool calls, the budget was 6)
RESULT
- POLL 06:57:43: RUNNING. The status line, whole:
  "[holdout] promote-fr-keepout-v21-20261010-064018 (promote-fr-keepout-v21, need not-worse): running since
  2026-10-10T06:40:18". It prints no progress count, so there is none to report. 17 min after the launch.
- No answer exists. Nothing is written to scoreboard/ (report .json and .md, champions.json, evaluated.txt: unchanged).
did, in order
- bd list: pcb-t4e is my in-progress task (rewritten by the lead at PLAN c20261010-064838).
- One bare `tools/holdout --status promote-fr-keepout-v21-20261010-064018` (nothing chained), then `date +%T`.
- bd note "POLL 06:57:43: running ..." appended to pcb-t4e.
seen
- Nothing was launched, routed or scored in this step; no file under eval/ or scoreboard/ was touched.
- NOT checked: load, the month's run count (bare --status without an id), and whether anything else routes beside
  the run. The step was one poll, as planned.
next (each later referee step until there is an answer; the bead's text has the full list)
- First call, bare: tools/holdout --status promote-fr-keepout-v21-20261010-064018
- Running: one bd note "POLL <time>: running", end the step, bead stays in_progress.
- yes or no: hidden_test (3 keys) into scoreboard/reports/2026-10-10-fr-keepout-v21-e5.json plus hidden_test_note,
  line 7 of the .md, note line "HIDDEN TEST ANSWERED <yes|no> <time> ..." (N boards, start and end, "N of 4 runs",
  uptime), bd close pcb-t4e -r "hidden test: yes" (or "no").
- error: note line "HIDDEN TEST ANSWERED error <time> ..."; launch nothing again; leave the bead in_progress.
- champions.json does not change in this bead. Lead's estimate of the run time (not measured): 2.5 to 9 hours from
  06:40:18, so an answer between about 09:10 and 15:40.
