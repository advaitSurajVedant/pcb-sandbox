task: pcb-t4e (hidden test for the promote decision on fr-keepout@v21, need not-worse, against v16)   status: IN_PROGRESS, step 1 done: the run is launched, no answer yet
cycle: 20261010-062026-c1 (42 tool calls; the lead's budget for step 1 was 25: over by 17. 36 up to the status call after the launch, the rest notes, memory and this handoff; the release and row-commit checks took 9)
RESULT
- HIDDEN TEST LAUNCHED promote-fr-keepout-v21-20261010-064018 at 06:40:18, 209 boards, need not-worse.
  Candidate router/candidates/fr-keepout.json@f5d8428 (version 21), reference the same file @20c48ec (version 16).
  No --jobs, --budget or --seed. One bare status call after it: "running since 2026-10-10T06:40:18".
- No answer exists. Nothing is written to scoreboard/ (report .json and .md, champions.json, evaluated.txt: unchanged).
- ONE DEVIATION from the planned command: the decision name. `promote-fr-keepout@v21` was refused by tools/holdout
  (exit 64: "bad name: lowercase letters, digits, . _ - (e.g. promote-fr-keepout-v15)"). Nothing started; bare
  --status still showed "this month: 0 of 4 runs". I launched it as `promote-fr-keepout-v21`, the form the tool's
  own message gives. Sides, need and everything else are the planned command. For step 2: the report's
  hidden_test.decision should hold the name the tool knows (promote-fr-keepout-v21); the lead's text says
  promote-fr-keepout@v21. Lead: say which you want if it matters; I will write the tool's name and name the
  candidate id beside it in the .md line.
did, in order
- a. `git status --short -- router eval`: empty at HEAD c28ee7c (again right before the launch).
- Release check: eval/ at HEAD against the e5 release commit 716d345 (eval/RELEASES): RELEASES +1 line (the e5 line,
  added at 55827e7) and 14 files added, 0 modified. Against 55827e7 (the eval_commit in every v21 and v16 bar
  summary.json): 14 added, 0 modified. No file of the release tree names any of the 14 added files (rg), and
  eval/jobs/ existed at the release. The job's start line prints evaluator e5, eval_commit c28ee7c71ad1. I took it
  as the release evaluator for this run (PROTOCOL section 10: "eval/ at HEAD").
  Not the same as publish.py's test (tree equal to the release commit's): HEAD's tree is not equal, it has 14 more
  files. The hidden test gives a yes or no, not a published e5 row, so I did not hold it to that test.
- Row commits: scoreboard/evaluated.txt "fr-keepout@v21 f5d8428" and "fr-keepout@v16 20c48ec";
  runs/referee/e5-aa/job6-record.json router_commit f5d8428; the report .json router_commit f5d8428;
  champions.json champion_router_commit 20c48ec; the three v16 e5 A/A specs name 20c48ec. The run summaries
  themselves hold spec version and eval_commit, not a router commit.
- b. Plumbing holdout-plumbing-pcb-t4e-20261010-063830: yes (3 boards), canary gate 20 of 20 flagged, 0 false
  positives, prepared 3 of 3, 6 of 6 runs scored, wall 69.3 s, harness exceptions 0 and 0. 4 polls (the 4th answered).
- c. Newest tools/gpu-run job e5-v21-rr-20261010-044913: finished exit=0. Load at 06:39:57 (18 s after plumbing's
  last route): load average 2.28, 2.71, 2.33 on 32 CPUs; /proc/pressure/cpu some avg10=0.37 avg60=0.63 avg300=0.95
  total=13337373608, full 0. Both in the bead's notes.
- d, e. The launch and the note line "HIDDEN TEST LAUNCHED promote-fr-keepout-v21-20261010-064018 06:40:18 ..."
  (checked: it starts a line of the notes).
seen
- NOT checked: whether any routing process was alive. `pgrep -fl freerouting` inside the Bash sandbox sees only its
  own command (own PID namespace; it printed its own shell). The "nothing routes" claim rests on: the builder's
  step had ended (HEAD is its commit), the newest gpu-run job is finished, plumbing had ended, and the load
  average. A foreground route by a process outside this cycle would not have shown except as load.
- The load reading is not a calm one: the plumbing's own 6 routes ended 18 s before it (1-minute load 2.28;
  during plumbing's canary gate at 06:39:24 it was 1.21 with some avg10=0.00).
- Playbook run-hidden-test (draft): bullet 5 says `promote-<candidate id>`; with ids of the form <line>@v<N> that
  name is refused. Not edited (the run has no answer yet, so the real-run bullet is still unverified).
- Memory updated: holdout_plain_commands.md (decision name, pgrep, plumbing time, 209 boards).
next (step 2, each later referee step until there is an answer)
- First call, bare: tools/holdout --status promote-fr-keepout-v21-20261010-064018
- Running: bd update pcb-t4e --append-notes with the time; one poll per step; nothing routes beside it.
- yes or no: hidden_test into scoreboard/reports/2026-10-10-fr-keepout-v21-e5.json and one line in the .md; note line
  "HIDDEN TEST ANSWERED <yes|no> <time>" with the status line's "N boards" and uptime; close the bead.
- error: note line "HIDDEN TEST ANSWERED error ..."; launch nothing again; leave the bead open.
- champions.json does not change in this bead. Lead's estimate of the run time (not measured): 2.5 to 9 hours.
