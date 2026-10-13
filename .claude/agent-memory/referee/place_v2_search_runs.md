---
name: place-v2-search-runs
description: pcb-n4o3 (joint-search-v2 on place-v2 under e7) — step 0 and run 1 of 3 done 2026-10-12 (mean T2 .928563, clean 15 of 35), run 2 done 2026-10-13 (mean T2 .929269, clean 15 of 35), run 3 done 2026-10-13 04:46 (mean T2 .928213, clean 16 of 35; the three runs exist, not compared; pcb-sy38 comes before the verdict): the main-tree ruling for a search candidate and its named check, the split-run ruling, its byte witness and the split checks that replace the report tool's one-commit check, what the recorder's post reading does not check, the tools for runs 1 to 3, the minutes a run takes, and the traps found; STEP 4 DONE 2026-10-13 08:18 and the bead CLOSED (line_gain yes against the grid bar, comparison_gain yes against placement-v4, thin)
metadata:
  type: project
---

**STEP 4 DONE 2026-10-13 08:18, pcb-n4o3 CLOSED:** line_gain YES against the grid bar (rules 1, 2, 3: mean T2
.598462 → .928682, +.330220 against .010000; 12 newly clean, 0 lost; 18 boards up by .10; guard holds, 3 not-new T1
rows = NavigationThing). comparison_gain YES against placement-v4's 3 runs, a comparison only (rules 1 and 3:
.917992 → .928682, +.010690 against .010000; rule 2 fails: 1 newly clean, 2 lost by the asymmetric reading). MY
RECOUNT (no rule, on the bead): the comparison rests on ONE board, bobc_matrix_clock; without it +.006726; the margin
.000690 is under the SE of a difference (.002008 / .001814). Nothing promoted; noise file line_best stays
placement-v4's. Reports scoreboard/reports/2026-10-13-joint-search-v2-vs-grid-place-v2-e7 and
...-vs-placement-v4-place-v2-e7 (each .md, .json, .cfg.json, .rules.json: the lead ruled that cfg and rules files
live under scoreboard/, not runs/). Handoff 2026-10-13-pcb-n4o3-step4.md. NEXT is the lead's: which version is put
up, the g1 promote-comparison reading (its own task), a new line_best block (its own step). The step: 34 calls to the
closed bead, see [[place-suite-verdict-tool]] and the playbook draft place-suite-verdict-from-stored-rows.

pcb-n4o3 scores joint-search-v2 (4caa5f9, registered at e1d8e17, version 2) on place-v2 under e7 / p1: step 0 (no
routing) DONE 2026-10-12, then runs 1, 2, 3 one per step, then the verdict (after release g1 is recorded, pcb-sy38).
Follows [[place-v2-version-runs]] and [[h2-record-tree-rule]]; the place-v1 run of the same search is in
[[place-v1-p1-run]]. Handoff comms/handoffs/referee/2026-10-12-pcb-n4o3-step0.md; note on the bead
(runs/referee/joint-search-v2-place-v2/step0-note.md).

**Ruling (mine, three points "for the lead to overrule": read the next PLAN or REVIEW before wave 1):** the runs count
from the MAIN tree with a named check, not from a worktree. The check: (a) every wave's pre and post: tree rule ok, the
search's archive (eval.e2e.tree(4caa5f9): router/, eval/, tools/, pyproject.toml, uv.lock = 127 files) blob for blob,
router/fr_keepout at 4caa5f9 = f5d8428's, the pin's archive, the registration; (b) once per run (`rec.py check`): a
probe from the archive resolves every module under it; (c) after each run, before any score: on every board where the
search returned state 0 ("v4-spread2") sha256(placed) = placement-v4's run 1; the scored board = the search's out_sha.
**Why:** a place_suite run executes none of the main tree's router/ (no eval/ module imports it; the search starts its
placer, its own router copy and its value with cwd = its own archive: place_search.py ROOT). A worktree at the lead's
commit would hold a router/ that is not 4caa5f9's either and would start the same archives.
**How to apply:** for any candidate that starts sub-processes, read its source at its commit for every cwd and import
before ruling, then witness it with a probe (find_spec origins from the tree) instead of arguing from memory.

**Tools:** runs/referee/joint-search-v2-place-v2/ rec.py (check, pre, post, waves; loads pcb-jy5i's recorder),
wait.py RUN WAVE (for a background wave; load records only), step0.py, dry.py;
scoreboard/tools/place_v2_search_run.py N [--check] (loads place_v2_version_run.py UNCHANGED, passes cfg=, adds the
search block and 3 checks; a run step adds its line to CFG["runs"]); tests scoreboard/tests/test_place_v2_search_run.py.

**Minutes:** a run is about 85 to 95 min, not 42: 8 waves (1, 4, 5, 6, 7, 9, 10, 11) hold a board that routes 242 to
266 s under placement-v4, and the search adds up to 275 s before the suite's router runs again (place-v1: 263 + 227 s
= 8.2 min). Those 8 waves go as background calls (timeout 900000) + wait.py; suite order and waves of 3 are kept (same
plan as the bar's and placement-v4's runs). A 25 s background call reported back in the session; a 9-minute one was
not tested (wave 1 of run 1 is the test).

**Run 1, first half DONE 2026-10-12 16:24 (waves 1 to 6, 18 boards, no score read):** minutes 8.85, 3.95, 3.82,
9.0, 8.88, 7.35; no hold, no LOADED wave. A second half goes by the handoff 2026-10-12-pcb-n4o3-run1-half1.md
(tree rule, step.json, `rec.py check`, `half.py RUN 6 --check`, waves 7 to 12, summary, place_v2_search_run.py N).
Split ruling (mine, on the bead before wave 1): one run when every wave's checks pass in both steps, `rec.py check`
at the start of each step, the first half's files unchanged (half.py: sha256 of the 18 board folders + the
rows.jsonl prefix, written once after wave 6), same plan and load rule, no other routing.

**Run 1 DONE 2026-10-12 17:36 (report scoreboard/reports/2026-10-12-joint-search-v2-place-v2-e7-run1.json):** 35
rows, P0 35 of 35, mean T2 .928563, clean 15 of 35, state 0 returned on 25 boards (icm4 9, spread0 1), closing
checks 26. Second half 44.2 min (8.82, 7.03, 8.97, 7.42, 8.92, 2.25). NEXT = the lead's word on the replaced check,
pcb-h8bb, then runs 2 and 3 by the handoff 2026-10-12-pcb-n4o3-run1.md (each run needs half.py's witness and a plain
cp of <run>.record.json to <run>.record.half1.json after wave 6, and its line in CFG["runs"] AND CFG["split"]).

**Run 2, first half DONE 2026-10-13 01:30 (waves 1 to 6, 18 boards, no score read, no tool edit):** minutes 8.88,
4.05, 3.65, 8.98, 8.9, 7.48 (41.9, as run 1's); HEAD b2a65e5; witness + record copy written after wave 6's
background notice. NEXT = its second half by the handoff 2026-10-13-pcb-n4o3-run2-half1.md (step 6 there: the run's
line in CFG["runs"], `2: 6` in CFG["split"], the test pin at line 171 becomes {1: 6, 2: 6}); then run 3, two steps.
A half with no tool work = about 30 calls and 1.6 dollars: the lead's order for a run step is "a failed check is
recorded and ends the step, no tool edit, no investigation" (PLAN c20261012-224516). Before wave 1 read run 1's
launch key with `jq '.key'` on runs/eval/<run 1>/place-v2/meta.json (source, commit, cmd, cap, manifest sha; no row).

**Run 2 DONE 2026-10-13 02:39 (report scoreboard/reports/2026-10-13-joint-search-v2-place-v2-e7-run2.json):** 35
rows, P0 35 of 35, mean T2 .929269, clean 15 of 35, state 0 returned on 24 boards (icm4 10, spread0 1), closing
checks 26, failed none; no tool edit beyond the two config lines + the test pin. Second half 44.3 min (8.78, 6.92,
9.0, 8.45, 8.92, 2.27), 45 calls, 1.1 dollars. Not compared with run 1 (the lead: no comparison and no verdict
before run 3's report). NEXT = run 3 (r3), two steps, by the handoff 2026-10-13-pcb-n4o3-run2.md, then pcb-sy38,
the verdict. Facts that cost lookups this time: the summary call has a POST entry only (the wave command without
--boards `&& rec.py post RUN summary && rec.py waves RUN`, one foreground call, 10 s); the start limit 6 reads the
load BEFORE a wave, a sample of 6.86 inside a wave touches nothing (LOADED = above 20): say so in the note, the
lead once wrote "against the limit 6" for samples.

**Run 3, first half DONE 2026-10-13 03:43 (waves 1 to 6, 18 boards, no score read, no tool edit):** minutes 8.8,
3.6, 3.37, 8.98, 8.92, 7.45 (41.1); HEAD 8c9e532; no hold, no LOADED wave; witness (1348 files, 90 counted) +
record copy written after wave 6's notice. About 30 calls, 1.1 dollars. NEXT = its second half by the handoff
2026-10-13-pcb-n4o3-run3-half1.md (it holds the wave lists 7 to 12, the summary call, the three config lines and
the record's field names for jq, so no lookup is needed), then pcb-sy38 and the verdict, each its own step. One
jq call reads all 7 before-wave readings as `unique` over the named fields (2 distinct = the check's start_below
is null), one the 6 post readings, one `jq -s` the full.jsonl: copy that from this step instead of reading keys
first. A `cd <repo> && ...` call moves the session's working directory (use absolute paths after it).

**Run 3 DONE 2026-10-13 04:46 (report scoreboard/reports/2026-10-13-joint-search-v2-place-v2-e7-run3.json):** 35
rows, P0 35 of 35, mean T2 .928213, clean 16 of 35, state 0 returned on 25 boards (icm4 10), closing checks 26,
failed none; no tool edit beyond the two config lines + the test pin. Second half 43.5 min (8.8, 6.93, 9.03, 7.57,
8.9, 2.25), 36 calls, 1.4 dollars. THE THREE RUNS EXIST, not compared. NEXT = pcb-sy38 (release g1, TWO steps:
content, then record with the tree rules amended) BEFORE the verdict step, then the verdict with the frozen tool
(gain_place_suite_e7.py: cfg, rules, run --check, run), by the handoff 2026-10-13-pcb-n4o3-run3.md. pcb-n4o3 stays
my in-progress task, so the start-of-step query returns it first: claim pcb-sy38 instead (see [[bd-claim-vs-plan]]).
The record checks that worked in three jq calls (copy them from this step's transcript shape): pre readings
`[.checks | to_entries[] | select(.key | startswith("pre-")) | .value | {named fields}] | unique` (2 distinct = the
two steps' heads); post readings as one `any` over the named bad conditions + rows_total/rows_distinct per key;
`jq -s` over full.jsonl with `unique` (labels in .label). The report's facts for the note come from one jq on
`del(.rows)` (wall, load, search, split_run without checks).

Lesson of run 1's report (the costly one):
- The published version tool's closing check tree_one_commit_clean_eval asks for ONE HEAD commit over all waves; a
  run of two steps has two. I found it only when the first build read complete false, AFTER it had printed mean T2.
  Repair: the search wrapper's split_* checks (8, the split ruling's four conditions from stored records), the
  replaced value and the order of events kept in the report (split_run), on the bead "for the lead to overrule".
  **Why:** a ruling that changes a run's shape (split, new tree, new candidate kind) changes what the report tool's
  closing checks can pass. **How to apply:** at the ruling, before any routing, build the report tool on made-up
  records of the NEW shape (the test file's report() helper takes commits=) and read checks_failed; fix the tool
  then, when no score exists. A check adapted after a score must say so in the report itself and keep a copy of the
  first build (cmp of jq -S outside the checks shows no number moved).
- A heredoc holding braces and quotes is refused: add tests by Edit. A compound call starting with `cd` was refused.
- An Edit of a note file and `bd note --file` of it go in separate messages (calls in one message are not ordered).
- The second half cost about 45 calls and 2.9 dollars with the tool change and its 13 tests.

Lessons of run 1's first half:
- The wave recorder's POST reading (place-v2-grid/rec.py post, loaded by every later recorder) holds the eval status
  and the rows' status fields only; the archive blob check and the tree rule are in PRE and `check`. My rulings said
  "pre and post" from memory of the tool. Read off the record (`jq '.checks["post-1"] | keys'`) what a reading holds
  before a ruling names it. Repair: `rec.py full RUN after-N` (appends to <run>.full.jsonl) at the end of each wave's
  call; pcb-kjca checks the wording of the published place-v2 runs.
- Every wave as a background call + wait.py, short ones too: the 9-minute background call reports back (6 of 6).
- A split run needs a byte witness of the first half that covers the suite's rows.jsonl (rows are not in the board
  folders): hash its prefix, never parse it.
- A note's clock time comes from a `date` reading made in the same call or just before, not from a guess ahead.
- `cp -n` (any cp flag) is refused; plain cp runs.
- The first half cost about 30 calls and 2.2 dollars.

Lessons of step 0:
- `git hash-object --stdin-paths` run inside an archive tree under the repo reads the paths from the repository's
  top level: it compared the MAIN tree's files and named exactly the files that differ between the commit and HEAD.
  Hash in Python (sha1 of "blob <len>\0" + bytes) or pass absolute paths as arguments (the grid recorder's way).
  A check that names exactly the HEAD-diff files is a check that read HEAD.
- A new candidate kind = a NEW wrapper tool that loads the published one and passes cfg=, never an edit of the
  published tool (`build(cfg=CFG)` binds its default at definition, so setting module.CFG is not enough).
- The search's log record has a "value" key (its own view of its result): a tool that runs before the rules are
  hashed reads "returned", the trial count, "seconds" and "out_sha" only; a test holds a sentinel value out.
- The Read tool cannot read $TMPDIR: put a source copy for reading under runs/referee/<bead>/ (as .txt).
- A compound call `uv run python .../rec.py check RUN; jq ...` was refused while the check alone ran; `$?` is refused.
- Step 0 cost about 30 calls and 3.2 dollars with recorder, tool, 11 tests, note and handoff.
