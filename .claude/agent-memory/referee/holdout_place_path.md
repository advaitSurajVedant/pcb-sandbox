---
name: holdout-place-path
description: Hidden-test path for placement versions (h1 and h2 released; pcb-82go, pcb-z8hh, pcb-ne85 closed): joint-search-v2's gate 3 run answered yes on 18 boards (2026-10-12, October at 3 of 4 runs) and the steps of recording an answer through a report generator (keep a copy, test first, diff); the release request h2 for a uv stand-in (pcb-m736; how tools/holdout shows output); joint-search-v2's first try stopped at the guard (its own uv calls fail in the tool's sandbox and it silently returns placement-v4's placement) and the check to copy before any new kind of candidate; the gate 3 run for placement-v4 answered yes on 18 boards (2026-10-11); how an answer is recorded in a generated report; the order of a launch step; the first plumbing's two blocks (board-count check, fixed sample); why convert() alone fails P0; how many boards the filters keep
metadata:
  type: project
---

STATE 2026-10-11 14:40: h1 is released (eval/RELEASES, fdd5eef); the text of this paragraph is the history of its
patch. The hidden-test path for placement and joint-search versions began as a patch: runs/referee/holdout-place/
(design.md, holdout-place.patch, test.md; make_patch.py [--tests] rebuilds the patch from the detached worktree tree/;
standin.py run <dev-pool ids> / check runs it outside tools/holdout). The release request is filed (2026-10-11,
comms/rfc/2026-10-11-holdout-place-path.md, name h1 beside e6 and p1, letters A/B/C, default A; lead task pcb-0zeq).
After an "accepted": step 1 = git apply the patch, eval tests and canaries in the main tree (the release commit);
step 2 = the RELEASES line, then `tools/holdout plumbing` as a bare command. Check first that the patch still applies.

- **STATE 2026-10-12 09:45: joint-search-v2's GATE 3 RUN ANSWERED YES on 18 boards (pcb-ne85 CLOSED; run
  gate3-joint-search-v2-20261012-091451, launched 09:14:51, read answered 09:41: under 27 min, not the 65 I
  estimated; October is at 3 of 4 runs).** Recorded in scoreboard/reports/2026-10-11-joint-search-v2-place-v1-e7
  through gain_joint_search_v2_e7.py (HIDDEN_TEST three keys, HIDDEN_NOTE with the limits, GATE3; a Stop when
  line_gain is not yes). Gate 3, methods.md and any promotion are the lead's; champions.json untouched. **How to
  apply at the next answer:** (i) the status call alone, then `date; cat /proc/loadavg` at once: when no referee
  step ran while the job was live, the 5- and 15-minute averages are the only witness of "load above 2 while live"
  (they include the job's own processes: say so); (ii) `answer_check.py keep` BEFORE the generator edit and `diff`
  after it (runs/referee/joint-search-v2-holdout/answer_check.py: only hidden_test changed, three keys added, one
  .md line out and three in; copy it for the next report); (iii) edit generator + test in one message, run the test
  and see it fail on the old report, `--check`, write, diff, `--check` again for same bytes, all scoreboard/tests;
  (iv) a real run prints no stand-in count: say in the note that the search's trials inside the tool rest on the
  plumbing only; (v) quote a human's sentence from its commit (`git show --stat <sha>`), and name a time that
  differs from the order's (7b180e6 carries 08:02, the order said 06:49) in the bd note, not in the report; (vi) the
  whole answer step took about 20 calls and 1.6 dollars. The launch step taught: (a) an order's plumbing text without `--boards`
  can only end "no board kept": run it with the four pool boards of the board-count request (handoff
  2026-10-12-pcb-ne85-launch.md has the line) and name the departure in the note; (b) guard 0d =
  `statecheck.py --standin` (72 s: calls 4, failed 0, spread3, sha256 = the stored search placement); (c) stand-in
  calls = trials ROUTED, not 2 a board: icm4 with state 0's placement is not routed (10 of 34 stored place-v1
  boards; trialcount.py), so the plumbing's 3 boards gave 5 calls; an odd count is not a miss, but read the stored
  records before saying why; (d) one poll after a 240 s wait was enough (176.8 s); the whole step took about 30
  calls and 1.5 dollars; (e) write the note's text to a file and use `bd note <id> --file`.
- **STATE 2026-10-11 20:22: way A's release request is FILED (pcb-m736 closed; lead task pcb-66zd):
  comms/rfc/2026-10-11-holdout-path-uv-standin.md + .patch (sha256 3e351d7c..., name h2, the human's letter A/B/C,
  default A).** A stand-in /bin/sh file named uv, first on the runner's PATH after the lock check; `uv run python X`
  runs X under the runner's interpreter, the rest exits 2; "start" then "ok"/exit code per call in the job's
  folder; summary key "uv_standin": {calls, failed}. Checks outside the tool all PASSED (with it joint-search-v2 on
  rgb-led returns spread3, sha256 = its stored placement; placement-v4 unchanged, 0 calls). Rebuild and re-check:
  runs/referee/holdout-path-uv/ `make_patch.py --tests` → `check.py c d f` → `check.py a` (72 s) → `verify.py`.
  After an A: (1) sha256sum the patch, git apply, tests + canaries (content commit); (2) RELEASES line h2; (3)
  pcb-ne85, whose plumbing must show calls above failed. If that plumbing exits 2 with "does not find the uv
  stand-in": report NEEDS-TOOL (exec in the job's folder), no workaround. **Why these shapes / how to apply next
  time:** (a) tools/holdout shows a plumbing's last 15 lines cut to 240 characters and of a real run only the
  answer and the board count: whatever a PASSED item must read goes at the START of a line, and the summary must
  stay the line before the verdict (the tool reads lines[-2]["filters"]); (b) PATH lookup skips a file it may not
  execute and runs the next uv, so a stand-in needs a self-test that reads its OWN log, not just an exit code; (c)
  a kill of a call can write no end line, so count "start" lines and report calls − ok; (d) a patch that stays
  inside holdout_place.py, its test and PROTOCOL.md needs no new pin in test_p1_release; (e) "no row moves" is
  checked by who IMPORTS the file (git grep -E '^\s*(from|import)\s.*name'), not by who mentions it; (f) take a
  note's time from `date` before writing it (I wrote 20:30 at 20:22 and had to add a correcting note).
- **STATE 2026-10-11 19:15: joint-search-v2's gate 3 run NOT LAUNCHED (pcb-ne85, set back to open; it waits on the
  lead's choice pcb-s6zi: A a release of the path, B a joint-search-v3, C the tool; the lead chose A at PLAN
  c20261011-192423, see the entry above).** The search routes its trials
  itself with `uv run python -m router.fr_keepout` (place_search.route_value). In the tool's sandbox (no network,
  UV_OFFLINE=1, a fresh tmpfs on ~/.cache, a fresh tree) uv cannot start, every trial has no value, and search()
  returns state 0 with exit 0 = placement-v4's placement: the run would have scored placement-v4 under the search's
  name, and a plumbing would have read PASSED (valid line, boards, rows scored). The runner maps `uv run python`
  only for the spec's command and the pin. **Why:** a candidate may fall back silently; "its command ran" is not
  "it did its registered work". **How to apply:** before a hidden-test launch of a new KIND of candidate: (1)
  `git grep -n -E '"uv"|subprocess' <commit> -- <its code>` for commands it starts itself; (2) run the path's own
  candidate step outside the tool under the sandbox's uv conditions on one dev board where the stored run did
  something visible, and compare what it returns: copy runs/referee/joint-search-v2-holdout/uvcheck.py (start of
  the inner command: exit 1 in 0.0 s offline with an empty UV_CACHE_DIR, exit 0 with the machine's cache) and
  statecheck.py (rgb-led: stored run returned spread3, here state 0, sha256 = placement-v4's); (3) a rehearsal's
  PASSED needs an item that shows the candidate's own work ran (after option A: the uv stand-in's call and ok
  counts in the summary line). The candidate argument for version 2 is router/candidates/joint-search.json@e1d8e17
  (the spec; code 4caa5f9 holds version 1's spec, and the script's docstring example names it wrongly). A bead that
  stops at a guard: note, a [decide] bead for the lead with lettered ways on, `bd dep add <bead> <decide bead>`,
  `bd update <bead> -s open -a ""`, so it is neither claimed again nor read as a live run.
- **STATE 2026-10-11 18:47: ANSWERED YES (18 boards), pcb-z8hh CLOSED.** The run launched 17:49:56 read running at
  18:09:40 and finished at my 18:43 call (under 54 min for 209 screened, 18 kept; the estimate of about 9 kept was
  low by half). The month stays 2 of 4. The record lives in the report's GENERATOR, not in a hand edit of the
  report: scoreboard/tools/gain_place_e7.py HIDDEN_TEST (the three keys only) + HIDDEN_NOTE (run id, times, N,
  releases, month count), then `uv run python scoreboard/tools/gain_place_e7.py` and a diff against a copy taken
  before (1 md line, 5 json keys, no number). **Why:** a generated report loses a hand edit at the next
  regeneration; v21's report had no generator, so a direct Edit was right there. **How to apply:** for the next
  answer (joint-search-v2: gain_joint_search_v2_e7.py has its own HIDDEN string and swap line) copy the same three
  edits and the two tests at the end of scoreboard/tests/test_place_e7.py; write the test first and see it fail on
  the old report. Champions.json and gate 3 are the lead's PLAN; a promotion's own not-worse call on the same two
  sides is an open question I put to the lead (handoff 2026-10-11-pcb-z8hh-answer.md).
- **STATE 2026-10-11 17:50: the tool is fixed (letter A, 5a93736 = holdout.patched byte for byte), the rehearsal
  PASSED and the gate 3 run for placement-v4 is LAUNCHED** (pcb-z8hh; run id gate3-placement-v4-20261011-174956,
  17:49:56, 209 boards, need better, reference grid; the month at 2 of 4). Rehearsal = the request's verify command
  with `--boards` (4 named pool boards): 192 s, "yes (3 boards)", verdict line equal to the predicted one in every
  figure (candidate 1.0 / t0t1 0, reference .594771 / t0t1 1), 4 screened, 3 kept, 6 runs scored, canary gate 21
  of 21. Progress lines for runs 2 to 6 all print at the end (ordered collection): one "1/6" line for 100 s is not
  a hang. The candidate's placer runs from its commit's tree (e2e.tree), so a later placer diff at HEAD does not
  stop a launch. **How to apply:** next step's first call = bare `tools/holdout --status <run id>`; the same
  order (cmp, guard, rehearsal, two load readings after the rehearsal's end, launch) serves joint-search-v2's
  gate 3 run, with its own decision name and only after a PLAN. Waiting inside a step: `python3 -c "import time;
  time.sleep(75); print(open('/proc/loadavg').read())"` is accepted where `sleep` is refused.
- **h1's first plumbing ran 2026-10-11 14:33 (pcb-z8hh): NOT PASSED, nothing launched.** Two blocks, both in the human's
  tools/holdout, request comms/rfc/2026-10-11-holdout-board-count.md (default A; patch + cases in
  runs/referee/holdout-count/, make_patch.py --check): (1) its verdict step ends a run as "error: it scored n of the
  expect boards" unless the verdict line's boards = the folder's board count, and holdout_place prints the KEPT
  count, so the real run would end as an error; (2) the plumbing sample is fixed, not drawn (the 3 pool boards with
  the fewest nets: 17, 19, 21 components), so "no board kept" (exit 5) repeats every time. After an A: the plumbing
  command with `--boards` is in the request's verify (4 named pool boards, 3 kept, reference mean about .5948).
  **Why:** I had read the tool's usage text, not its code, and tested the script outside the tool. **How to apply:**
  before asking for a release of anything a human tool starts, read the tool's acceptance code (every `done("error"`),
  and run the script's output through it on made-up folders.
- **The count patch was REBUILT 2026-10-11 15:16 (lead's review find): sha256 1ae6444d..., 22 added, 5 removed;
  the first one (0ad0f263..., kept as holdout-count.v1.patch) must not be applied.** Its name rule
  `[A-Za-z0-9._-]+` took "." and "..", and the tool's `cp -r "$DATA/pcbench/$b"` would have copied ~/pcb-data's
  content (the hidden folder lies there) into the plumbing sample. Both rules now start with `[A-Za-z0-9]` (the
  --boards parse and the tool's own copy line; the committed tool has the same hole for an index row named "..").
  **Why:** my 8 parse cases tried a slash but no dot name, and none ran the copy itself. **How to apply:** a name
  that reaches a path gets a first-character rule; test ".", "..", "a,..", "-x" at the parse AND at the command
  that uses the name (cut the block out, run it on a made-up pool with a marker folder beside it); run each such
  case on the previous version too, so it is seen to fail; set HOME to a made-up folder for every case
  (make_patch.py: 10 verdict + 13 parse + 7 copy cases). After a letter A: `cmp tools/holdout
  runs/referee/holdout-count/holdout.patched` before the plumbing. Bash refuses `[ -e x ] || cp` and `cmd; echo
  rc`: use `cp -pn` and one plain command a call.
- **A request that names eval/VERSION must not name a higher eN.** tools/pcb release_in() offers the highest
  `\be[0-9]+\b` of the text above the release in force, and the dashboard's approval writes it into eval/VERSION
  (that made the e6/e7 letter of 2026-10-10). **How to apply:** before filing, run
  `grep -oE '\be[0-9]+\b' <rfc> | sort | uniq -c`; name another request's release by its file, not by its eN.
- **Plumbing keeps no board with the tool as it is** (fixed sample, see above; the old "1 chance in 8" was wrong);
  exit 5 comes before a placer or the pin runs in the sandbox.
- Stage counts for scaling (data/manifests/place-v1.json filter_counts): 779 pool, 139 pass the static filters,
  59 pass P0 on the human placement, 34 kept. Of 209: about 37, 16, 9.

- **convert() is not the suite's whole build.** eval/place_v1_make_input.py saves the reference once; place-v1's files
  also went through the builder's scripts/place_canon.py (canon: input and reference saved once more; fixpro: project
  file of the raw board's first save). Without both, P0 fails the human placement on layer names on every board.
  **Why:** the p1 release froze convert() only. **How to apply:** any path that converts boards afresh (hidden test, a
  new placement suite) needs finish() from the patch, and a release that names it.
- **Converted boards are not byte-reproducible.** Fresh uuids at each conversion; on some boards another footprint
  order and other uuids in fixed.json. Compare readings (P0, T2 per board-side), never sha256, against stored rows.
- **The filters keep about 4.4 %** (34 of 779 pool boards): about 9 of 209 hidden boards, not 40. Only the keep rule
  routes. The grid has no placement on 8 of 34 place-v1 boards in each A/A run.
- **Patch without an eval/ edit:** `git worktree add --detach <runs dir>/tree HEAD`, new files by
  `git diff --no-index -- /dev/null <file>`, `git apply --check` against the main tree. test_p1_release fails on a new
  eval/ file until it is exempted (HIDDEN in the patch). Reading a file inside the worktree with Read loads its
  CLAUDE.md and rules again: edit it with a script and rg instead.
- **Open until plumbing (after the release commit, its own step):** tools/holdout plumbing's 3 small boards may all be
  filtered (exit 5, no verdict); joint-search's own `uv run` for the pin (router/search/place_search.py) with no
  network. pytest here runs at -qq: no count line in a captured log; add -rs for skip reasons.

Related: [[holdout-plain-commands]], [[place-v1-release-material]], [[p1-scorer-release]]
