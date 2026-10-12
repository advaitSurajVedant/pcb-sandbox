GOAL. Step 1 of 3 of the release of the second placement set, place-v2: the human's letter B of 2026-10-11 16:55 on
your request comms/rfc/2026-10-11-second-placement-suite.md ("B: build the second placement set of 36 boards beside
the first; the headline stays on the first set"). This step is the content list of the request's part (vi) and
nothing beyond it: the rule (eval/make_place_v2.py), the suite file (eval/suites/place-v2.json), their tests,
eval/PROTOCOL.md section 11's paragraph and the new names in eval/tests/test_p1_release.py. NOT in this step: the
RELEASES line and the release note (step 2), any run (floor and bar: step 3 on). The scorer stays p1; no place-v1 or
dev row moves. Release work: no method line, it counts on none.

SCRATCH FIRST (one way of working, so that a cut step leaves no half release). Write and test everything in a
scratch copy, runs/referee/place-v2-draft/ (a copy of eval/ plus whatever read-only links it needs to data/ and
runs/; the way you built runs/referee/compare-A/). Copy the changed files into eval/ only when (a) the tests of item
4 pass in the scratch copy and (b) no hidden-test job is live. Otherwise the step ends with a patch file
runs/referee/place-v2-draft/place-v2.patch (against HEAD, its sha256 in the note) and eval/ untouched.

GUARDS (first calls, in this order; a failed guard = a note on this task with the reading, no edit, stop).
G1 THE HIDDEN-TEST JOB (task pcb-z8hh; its bare status call is that task's, and it comes first).
   - pcb-z8hh closed before this step: the job has ended; the whole task, copy into eval/ allowed.
   - its status call in this step reads ANSWERED or ERROR: finish and close pcb-z8hh first, its handoff paragraph
     written. At call 20 of the step or earlier: start this task, copy into eval/ allowed. Later: do not start.
   - RUNNING: this task in the scratch copy only; the step ends at PATCH ONLY.
G2 THE BUILDER'S FILES (pcb-jm6r). runs/builder/place-v2-build/README.md's first line reads BUILT-36 or
   BUILT-DIFFERS; `jq .count data/manifests/place-v2.json` is 36; your own sha256 of the 180 files under
   data/boards/placement equals data/manifests/place-v2.SHA256SUMS line by line. NOT-BUILT or no manifest: stop.
   BUILT-DIFFERS: go on, the builder's differing boards named in your note.
G3 `git status --short eval/` is empty at the start.

WHAT THE FILES ARE (a departure from part (vi)'s wording, "made by the frozen conversion"; it goes into step 2's
release note, in your words). The 36 x 5 files are byte copies of the builder's stored conversion output
(runs/builder/pl/<id>/), copied once and pinned by hash, as place-v1's were (scripts/place_v1_build.py). They are not
a fresh run of the frozen copy: pcbnew gives a fresh random id to every item without one, so no two conversions are
byte-equal. A fresh run of the frozen copy (runs/builder/place-v2-build/work/) holds the same lines once ids are
masked: in order on 22 boards, in another order on 14 (the lead's recount, comms/handoffs/lead/
2026-10-11-review-c1-180018.md; the builder's table). Same lines in another order is weaker than the same structure.
The pool's stored placed boards were made from pl's files. If you judge that a release needs a stronger witness, say
which in the note and stop before the suite file; do not convert again on your own.

ITEMS.
1. make_place_v2.py on the model of eval/make_place_v1.py (fail closed on a file whose sha256 is not the SUMS
   file's; `--check`; one JSON line): rule B as your part (i) states it, the split computed in eval/ from the input
   alone (as place-v1's input_t3), and "one P0-passing placement known from files" read from files you name with
   their sha256 (the builder's stored placed boards are its files, informational: say which file decides each
   board). KiCad DRC and pcbnew only: nothing routed, no placer, at most 4 at once on CPUs 8-15,24-31.
2. suites/place-v2.json: the kept boards with their file sha256, the dropped ones with the reason, the rule text,
   the pin (p1's, unchanged). YOUR COUNT AGAINST 36: every board that differs from the builder's rule-B list, named
   with the field that decides. UNDER 30 KEPT: no copy into eval/, the count in the note, stop (your request:
   "under 30 boards I stop and ask again").
3. Tests (tests/test_place_v2.py on test_place_v1.py's model: `--check` rebuilds the same file, ids disjoint from
   place-v1's, hashes verify), PROTOCOL section 11's paragraph, the new names in tests/test_p1_release.py. p1's code
   files stay byte-equal: `git diff --stat` on eval/placement.py, e2e.py, e2e_kinds.py, place_suite.py, grid_pack.py
   and eval/suites/place-v1.json is empty.
4. The whole of eval/tests passes (tools/q) in the scratch copy; after a copy into eval/, once more in the tree and
   `uv run python -m eval.make_place_v2 --check` exits 0. A red test in the tree that you cannot make green inside
   the content list: take your copied files out again (eval/ as at G3), end at PATCH ONLY, say why.
5. Note on this task: IN TREE or PATCH ONLY; kept count and every differing board; the suite file's sha256; test
   counts; anything outside part (vi)'s list that you had to touch (default: nothing; a file outside the list is
   named for the human before step 2). The bead stays in progress for step 2.

LATER (not now; the lead orders each). Step 2: the release note (count, suite file sha256, the departure paragraph
above) and the RELEASES line. Step 3 on: the grid's 3 runs for floor and bar, then each line's first version. THE
LEAD'S CHOICE FOR THOSE RUNS (pcb-u85u, closed): foreground waves by playbook run-place-suite-waves, one 36-board
run per step, resumable by run id; no job script rides this release.

LIMITS. One step, about 45 calls, foreground, each call under 10 minutes, nothing left running. No routing, no
placer, no tools/holdout call other than pcb-z8hh's bare status, nothing read from the hidden run, no edit of
eval/VERSION or eval/RELEASES, no change to place-v1's files. At call 40 with the tests not green: write the note
and the handoff, eval/ untouched.

DONE WHEN (this step): the note says IN TREE or PATCH ONLY with the numbers of item 5.
