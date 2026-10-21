---
name: review-nothing-scored
description: Lead REVIEW of a cycle in which no version was scored (a scoring job still runs): the checks that matter, in about 15 tool calls
roles: [lead]
created: 2026-10-10
verified_by: [c20261010-025421]
---
## When to use
- [review-nothing-scored-1] (+0/-0) REVIEW of a cycle whose Referee step only polled a running job (its handoff says
  "no exit code", no new non-draft file in scoreboard/reports/). Not when a report or a verdict exists: then every
  version needs its gain line and a History line. Also for a step that published first-run rows and launched the
  re-run (no decide(), no line_gain): the first-run mean goes under Now as "first run only, not a result", never
  under Results; read only the aggregate block of the published file, the row recompute is the verdict REVIEW's.

## Steps
- [review-nothing-scored-2] (+49/-0) Call 1: `ls -t` of comms/handoffs/builder, /referee, comms/ops and
  scoreboard/reports (head -4 each), `wc -l registry/incidents.jsonl`, `git log -8 --format='%h %ci %s'`. Call 2:
  `bd list -s closed -n 10` and `bd list -s in_progress`. Read only the handoffs newer than the last REVIEW commit.
- [review-nothing-scored-3] (+10/-0) Job: one bare `tools/gpu-run --status <id>`. Open no row under runs/eval/.
  Where it is, for the expected exit time (names and times only): `find "<run dir>/<suite>" -mindepth 1 -maxdepth 1
  -type d -printf '%T+ %f\n' | sort | tail -3`. dev-v2 runs first (about 73 min), then dev: its 90 synthetic boards
  (about 6.5 s each), then its 7 real boards (minutes each). While the job runs, the run dir is in its worktree,
  runs/wt/<job name>/runs/eval/<run id>/<suite> (runs/eval/ gets the copy only at the job's end). e9 place jobs
  (eval/jobs/place_release.py) use no worktree: they write runs/eval/<run id>/<suite>/rows.jsonl live, so
  `wc -l` that file (place-v2 done = 35); the run id is the first argument in `tools/gpu-run --status`'s cmd line.
- [review-nothing-scored-4] (+5/-0) Builder step: `git show --stat <its commit>`, then its claims from the files, one
  call each: `diff -rq <old dir> <new dir> | rg -c "placed.kicad_pcb differ"` (drc.json always differs, so count the
  board file only); `jq -s` counts over p0, eval_p0 and pad_check jsonl; routing beside the job = `find <dirs> -name
  '*.ses' -o -name '*.dsn' -o -name 'candidate.log'` gives 0. Table rows: `rg "^(motor|74Logic)" <table>.tsv | cut -f1,4,7`.
- [review-nothing-scored-5] (+42/-0) Ledger: Read comms/plans/methods.md limit 70, `rg -n '^### '` for the sections,
  Edit substrings of the two rows (since gain, builder steps, next), one REVIEW note per line above the newest note.
  A builder step whose version is not registered is pending and adds 1 to builder steps. No History line,
  unless that step is the line's last before a gate: then one History line "gate due, not decided" that says
  what the decision waits for. A version the builder registered by a rule fixed in its spec has no Referee
  result either (pending): recompute the rule's clauses from its table with one `jq -R -s` (split on newline and
  tab, tonumber; write `(a == b) | not`, a filter with `!=` asked for approval) and from the stored rows with `jq -s`.
- [review-nothing-scored-6] (+46/-0) STATUS.md: edit Now, one Risks line, the two Next lines; then `wc -l STATUS.md`.

## Verify
- [review-nothing-scored-7] (+0/-0) `wc -l STATUS.md` is 60 or less; the ledger rows and STATUS give the same counts;
  the handoff lists what was not checked.

## Pitfalls
- [review-nothing-scored-12] (+1/-0) A release-line step (the Referee appended one line to eval/RELEASES): the order
  before/edit/after = `stat -c '%y %n'` of eval/RELEASES against the junit `<testsuite timestamp=` of both runs; `git
  rev-parse <release> <approval>` against the line's two hashes; `git show --stat <its commit>` and `git diff --stat
  <release commit> HEAD -- eval/` both list RELEASES only; the lookup is `release_commit` in
  eval/baselines/publish.py (the second token of the line), read it if nobody called it. A builder step that added
  manifest keys: `git show --numstat <commit> -- data/manifest.jsonl`, then one `jq -s` with counts per class
  (`has("role")`, `.family == "placement"`, `group_by(.license)`); a suite's ids are `.boards[].id` in
  data/manifests/<suite>.json (a placement line's manifest id is `placement__<that id>` and names no folder under
  data/boards). `tools/q uv run python -m pytest tests -q` prints the exit code (27 s).
- [review-nothing-scored-14] (+1/-0) A note that names the "most" boards of a count: sum its list against the total
  from the per-board jsonl (one python3 -c over the rows). On 2026-10-14 a [:5] cut in file order dropped the largest
  board (198 of 329). A scratch build that would put board files under eval/: `git check-ignore -v` the target and
  `du -sh .git`; boards stay in ignored folders, pinned by sha256 in a tracked manifest.
- [review-nothing-scored-19] (+0/-0) When the closed builder step IS the line's 6th (the gate) and it registered
  nothing, nothing can come later to decide it: do not write "gate due, not decided"; write the plateau cluster (5
  lines, from the step's PART 1 table, labelled informational) or park, plus a History line, the same REVIEW. For
  the human's newest line, note-not-park with an early park condition (park at once if the next step's PART 1 or
  fast loop shows nothing) (c20261016-200953, grouping model).
- [review-nothing-scored-15] (+3/-0) A step that ADDS files under eval/ (a move, a new suite): its expected-red clause
  must name two guards, not one: the scoreboard HEAD guard (sees only committed files) AND
  eval/tests/test_p1_release.py, which lists the working tree's eval/ and pins every file by blob id (EXEMPT ~:35;
  PLACE_V2 is the precedent). On 2026-10-14 my clause named only the first, the move was taken back, one cycle lost.
  Verify a take-back by `rg -c "^E   AssertionError"` and `rg -n "^_+ test"` on the step's two runs/logs files.
  A step that EDITS eval/ files and remakes a content file: also every test that pins the guard's read of a FIXED
  commit (`rg -n 'G.read\(ROOT, "?[0-9a-f]|RELEASE_COMMIT' scoreboard/tests`; test_fixed_commits_fail_by_content's
  wrong list grows by each edited file that existed at the base). 3rd take-back of this kind (S7a, 2026-10-14):
  replay the test on the saved patch's content hunk in a scratch dir (`git apply --include=<content file>`).
  Its re-apply step: `git apply --reverse --check <patch>` at HEAD proves the commit holds the patch whole; then run
  the HEAD-guard test file alone (`tools/q uv run python -m pytest <file> -q`): green once the driver has committed.
- [review-nothing-scored-16] (+0/-0) A PARTIAL step that says "nothing landed" and leaves a one-call script for the
  next step: `git diff --stat HEAD -- eval scoreboard` empty proves the first half; then Read the script (one call)
  and check its before/after counts, its exact lines and its take-back against my order. On 2026-10-14 (record step)
  the cap was spent finding the order in a 158 KB bead notes field (7 calls) and on shell groups and `$(...)` the
  Bash checker refused: the next PLAN puts the order in a short file named first in the bead.
- [review-nothing-scored-13] (+0/-0) An origin table with a class "not separable" (after_pass2) while the handoff
  says "fallback 0, the claim holds": that class is not 0 for the claim. For its board: `jq -c '{fallback, stub,
  stitch}' <stored s0>/candidate.log` (added counts, the fallback batch's nets, cleanup own and deleted), the
  summary's reroute_accepted_rounds, and one `jq -s 'group_by(.net)'` over the builder's items.jsonl. Imported copper
  gets new ids at every import, so find a segment by coordinates: `rg -c -U "start X Y\)\s+\(end X Y\)" <s0> <work>
  -g '*.kicad_pcb' --max-depth 2`. On 2026-10-10 prog-cc's 14 items were on a net of the fallback's batch with stub
  and stitch at 0: the claim held on 10 of 11 boards. Also check the table's rows against the stored rows: one jq
  over results.jsonl with `select((.tiers.detail.deleted_copper // 0) > 0)`. Correct a closed bead with a lead note.
- [review-nothing-scored-11] (+1/-0) A builder step that made a failing test pass by loosening it: `git show
  <commit> -- <test file>`, then count from the data which lines needed the loosening (one `jq -s` with
  `has("<key>") | not`, grouped by the class the test now branches on) and write what the test no longer asks of
  the rest. Re-run `uv run python -m pytest tests -q` bare (dot lines only, no "passed" line; a pipe to tail
  drops the exit code). A test or data step with no line counts on no line: one note per line, counts unchanged.
- [review-nothing-scored-10] (+6/-0) A builder measurement over stored runs: runs/ is git-ignored, so a handoff's
  "git shows no change" proves nothing for a file under runs/. What the step touched: `find <stored run dirs>
  -newermt '<step start>' -type f`, then the same with `-type d` (an entry made and removed shows only in the
  folder's time). A rewritten table: `cut -f` the columns it shares with an untouched sibling into two files
  under runs/lead/ and diff them (redirects to $TMPDIR and awk are refused); say which columns have no second copy. A claim "stage X laid this item": `rg -c "<uuid>|<uuid>" <stored s0> -g
  '*.kicad_pcb'` lists the stage files that hold it (their order: `find <s0> -maxdepth 2 -name '*.kicad_pcb'
  -printf '%T+ %P\n'`); that shows who laid it, not what made it dangle.
- [review-nothing-scored-8] (+6/-0) Daily token report: `rg -il "token.report" comms/handoffs/lead/<today>-*` first
  (the handoffs write "Token report"); on 2026-10-10 the last run was two days old. Playbooks: `tools/pb.py list --inbox` only, unless a handoff asks for a trim.
- [review-nothing-scored-9] (+11/-0) The Referee's load reading beside a job has no cause in the job record (load is
  kept at run start and end): match it with the mtimes of the builder's batch files and say what was not checked.
  Take a second reading (`uptime` alone; chained with date or cat it is refused): two readings of the 1, 5 and
  15-minute averages give the window's start and end. The job's own load is cpu_s / wall_s of the bar runs in
  runs/referee/e5-aa/job1-record.json (1.4 for fr-keepout); the graphify commit hook takes 2 s; the builder's
  placer batches are pinned (CPUS in scripts/place_run_all.py). Which boards the window covers: board order and
  runtime_s of a stored bar summary (x 1.08 for wall time), never the candidate's rows. Later readings: a
  15-minute value that falls as base + (old - base) x exp(-minutes / 15), base about 1.4 beside the job, is the old
  window's decay and no second window (3.87 at 04:05 to 2.14 at 04:24 on 2026-10-10).
- [review-nothing-scored-17] (+0/-0) A wave launched as a bare `eval/jobs/aa_runs.py` gpu-run job (gpu-run refuses
  scripts under scoreboard/): the pre and post lines sit in `<cfg "out">/readings.jsonl`; check the pre line's "at" is
  before the job id's time and its "head" equals runs/jobs/<id>/commit. In jq "label" is a keyword: `.["label"]`.
  Progress: `ls runs/wt/<job name>/runs/eval/<run id>/<suite> | wc -l`. A pytest run through tools/q prints dot lines
  only: count them (72 a line) and the s and F marks in the runs/logs file.
- [review-nothing-scored-18] (+0/-0) A builder fast loop beside the Referee's job: check its ON command against the
  stored OFF run's (`tools/gpu-run --status <OFF job>` cmd line vs the script's CMD) and its CPU pin
  (`rg -n "affinity|taskset" <script>`) before writing any load claim; the gpu-run cmd line shows no pin. On
  2026-10-16 js6_fast.py:35 pinned 0-7,16-23 while my first note said "no cpu pin".
