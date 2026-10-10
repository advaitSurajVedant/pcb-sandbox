task: pcb-wfb step 2 (fr-keepout@v20 under e5: rule texts, merged bar, first-run rows, changed boards)   status: in progress (step 3 = verdict, after the re-run job)
cycle: 20261010-001934-c1 (about 46 tool calls)
did:
- Copied the PAIRING and RE-RUN RULE texts of the bead, unchanged, into the report draft BEFORE any v20 row was read
  (scoreboard/tools/bar_pairing.py prereg; its publish and changed subcommands refuse to run until the draft holds
  both texts, and prereg refuses to rewrite them).
- Built the two merged champion summaries (bar_pairing.py merge): runs/eval/fr-keepout@v16-e5-bar/dev-v2/summary.json
  (168 rows, 56 boards, 3 per board) and runs/eval/fr-keepout@v16-e5-bar/dev/summary.json (291 rows, 97 boards).
  The 6 run files have the sha256s of champions.json. Averaged by the released eval.compare.board_value the rows
  equal the published bar files board by board (T2, clean runs, T0); mean T2 0.930225 on dev-v2.
- Published v20's first-run rows with the release eval.baselines.publish (eval imported from the 55827e7 worktree
  runs/wt/e5-aa-job3, eval/ clean there), status e5 on both suites.
- Listed the changed boards by the re-run rule; wrote runs/referee/e5-aa/v20-changed.json and the table in the draft.
- Slot busy (bare tools/gpu-run --status e5-fr250-20261009-233323 at 00:31: running), so the re-run is NOT launched.
  Prepared it instead: job plan runs/referee/e5-aa/job4.json and spec copy fr-keepout-v20-e5-rr.json; dry run
  prints "problems": [].
- eval/jobs/aa_runs.py: a plan run may now name "boards" (passed to run_suite --boards; checked against the release
  suite manifest before launch and against the returned rows and meta.subset after the run). The bead said
  aa_runs.py has --boards at line 166; it did not: that line is in eval/run_suite.py. aa_runs.py is orchestration
  only, added after the e5 release, not scored code: no metric, suite or protocol text changes.
results (Referee, evaluator e5, release commit 55827e7; FIRST RUN ROWS ONLY, NO VERDICT, no line_gain, no decide()):
- Changed: 13 of 153 boards. dev-v2 12 of 56, dev-v1 1 of 97 (pi-interface). All 13 are real boards; 0 of 90
  synthetic boards changed. By reason: (a) 10, (b) 5, (c) 1 (a board can have two).
  Up by (a), 9 boards: dev-v2 4_digit_hex_display +0.083, bypass_crossmix +0.107, cat-trainer +0.124 (also b),
  esp-leipa +0.174, mearm-base-pcb +0.143, mechkeys_isp +0.032, prog-cc-100mA +0.096, wavegen +0.046; dev-v1
  pi-interface +0.400 (also b).
  Clean where v16 was clean in 0 of 3 runs, (b) only, 3 boards: SynthDrumTrigger, hm-mod-rpi-rtc, mini-whip.
  Down, 1 board: pcbench__NRC2016_usb_sio, bar 0.594, first run counted 0.000, reasons (a) and (c). See open.
  No board is within 2e-6 of its threshold; no censored row, no row with status other than ok.
- Worst case of the one re-run: 13 x 300 s = 3900 s (plus two canary gates).
- First-run aggregates as published (one run, not compared here): dev-v2 mean T2 0.937991 with the error board
  counted 0, T0 failures 1, shorts 0, clean 17 of 56. dev-v1 all 97 boards: mean T2 0.998813, T0 failures 0,
  shorts 0, clean 96 of 97. The bar on the same scale: dev-v2 0.930225; dev-v1 all boards 0.993976.
open:
- NRC2016_usb_sio is an evaluator error row, not an integrity failure: "DRCError: legal-completion pruning did not
  converge", T0_integrity_ok true, 0 integrity diffs, T1/T2/T3 null, flags ["error"], Freerouting exit ok with 3
  unrouted. This is the error of pcb-bmg (there on the reference, another board). The evaluator's board rule counts
  it as a T0 failure with T2 = 0, and the re-run rule says a T0 or T1 failure in either run counts. v16 scored this
  board 0.594 in all 3 runs without the error. Whether v20's copper or the evaluator causes it is not known; the
  re-run will show whether it repeats. Any change to how such a row counts is an RFC and a new release.
- For the lead before step 3: the re-run is a board-subset run, so its summary carries meta.subset, and
  eval.baselines.publish.status on its own labels such a run "informational (canary gate skipped or board subset)".
  eval/PROTOCOL.md has no text on subsets. The merged A summary takes the first run's meta, so decide() runs; the
  report has to say that the second rows of 13 boards come from a subset run under program.md's Gain re-run. Not
  decided by me.
- The launch needs this step's commit: tools/gpu-run starts only when eval/ matches the base commit, and aa_runs.py
  changed in this step.
- Load caveat of the first run stands (dev-v2 run overlapped pcb-n03 batches; wall 5229 s against 4333 to 4410 s).
- Not appended to scoreboard/evaluated.txt: the evaluation is not finished. champions.json untouched.
- The draft holds the rule texts, the changed-board table and a "State after step 2" section with the facts above;
  it has no verdict section. A rerun of `changed` keeps the text after the table.
- pcb-eur (no KiCad DRC JSON kept per board) still open.
files: scoreboard/tools/bar_pairing.py; scoreboard/tests/test_bar_pairing.py (9 tests);
  scoreboard/reports/2026-10-10-fr-keepout-v20-e5-draft.md; scoreboard/baselines/fr-keepout@v20-e5-dev-v2.json;
  scoreboard/baselines/fr-keepout@v20-e5-dev-v1.json; eval/jobs/aa_runs.py; eval/tests/test_aa_runs_boards.py (3 tests);
  untracked run artifacts: runs/eval/fr-keepout@v16-e5-bar/{dev-v2,dev}/summary.json (sha256 c85d0735..., 3a33d938...),
  runs/referee/e5-aa/{v20-changed.json, job4.json, fr-keepout-v20-e5-rr.json, make_rr.py, pcb-wfb-bead.json}
commands that worked (E = --eval-root runs/wt/e5-aa-job3, D = --draft scoreboard/reports/2026-10-10-fr-keepout-v20-e5-draft.md):
  bd show pcb-wfb --json > runs/referee/e5-aa/pcb-wfb-bead.json      (alone in its Bash call)
  uv run python scoreboard/tools/bar_pairing.py prereg --bead-json runs/referee/e5-aa/pcb-wfb-bead.json --out <draft> --title "<title>"
  uv run python scoreboard/tools/bar_pairing.py merge --suite-version dev-v2 --out-id fr-keepout@v16-e5-bar --bar scoreboard/baselines/fr-keepout-v16-e5-dev-v2.json E
  uv run python scoreboard/tools/bar_pairing.py publish --run runs/eval/fr-keepout@v20-e5/dev-v2/summary.json D E
  uv run python scoreboard/tools/bar_pairing.py changed --item dev-v2 <bar file> <v20 summary> --item dev-v1 <bar file> <v20 summary> D --out runs/referee/e5-aa/v20-changed.json E
  python3 runs/referee/e5-aa/make_rr.py ; uv run python eval/jobs/aa_runs.py runs/referee/e5-aa/job4.json --dry-run
  tools/q uv run pytest -q eval/tests/test_aa_runs.py eval/tests/test_aa_runs_boards.py scoreboard/tests   (58 pass, 1 skip)
dead ends: scoreboard/tools/score_release.py cannot publish this stored run (it reads the spec from git at the router
  commit and expects the run under the spec id; the run id is fr-keepout@v20-e5 with a runs/referee spec).
next:
- When e5-fr250-20261009-233323 has an exit code (its worktree runs/wt/e5-aa-job3 goes away then): launch bare
  `tools/gpu-run e5-v20-rr uv run python eval/jobs/aa_runs.py runs/referee/e5-aa/job4.json`, check the pid is not
  under 1000, bd note the job id. No foreground routing while it runs.
- Step 3 (job has an exit code): `bar_pairing.py merge --runs <v20 first run> <rr run> --out-id fr-keepout@v20-e5-final`
  per suite (needs a 55827e7 checkout as --eval-root: a new worktree through a gpu-run job, since .git is read-only
  in the sandbox), then report_candidate.py with --candidate, --run, --champion fr-keepout@v16-e5-bar, and the
  line_gain values by the rule's "Use" item from the bar files. Then pcb-14j step 2 (FR 2.5.0 rows).
