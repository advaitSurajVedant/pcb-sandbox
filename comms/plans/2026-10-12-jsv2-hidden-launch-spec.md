ORDERED AT PLAN c20261012-084409. This text replaces the task's description of 2026-10-11; the notes below it keep
the history (the stop at guard 0b on 2026-10-11, the way decided, release h2).

GOAL. The hidden-test half of gate 3 for the joint-search line (program.md, Plateau and pivot rules: gate 3 and the
hidden test; eval/PROTOCOL.md section 10; the placement path eval/holdout_place.py, releases h1 and h2). The Gain
half is met: your line_gain yes for joint-search-v2 against the grid bar on place-v1
(scoreboard/reports/2026-10-11-joint-search-v2-place-v1-e7.md). Nothing is promoted on the placement suites, so the
reference is grid packing. You launch; you do not wait for the answer inside a step. October has used 2 of 4
runs; this is run 3. The human's answer of 2026-10-12 06:49: for the search method only, a yes to "better" also
counts as "not worse" for its promotion.

SIDES (check them, do not trust them). Candidate argument: router/candidates/joint-search.json@e1d8e17 (version 2,
the place_search command; router/ at e1d8e17 equals router/ at the code commit 4caa5f9 except that file; @4caa5f9
would start version 1). Reference: grid. Decision name: gate3-joint-search-v2. Need: better.

THIS STEP (about 45 tool calls). At the first miss: a bd note that says which item, launch nothing, bead stays open.
0. Guard.
 a. eval/VERSION reads e7; eval/RELEASES has the lines e7, h1 and h2 (h2's release commit d12108c);
    `git log --oneline 601bb12..HEAD -- eval` prints nothing; `git status --short eval/ router/ scoreboard/` is
    empty. Write the HEAD you launch from.
 b. `git show e1d8e17:router/candidates/joint-search.json` gives version 2 and the place_search command. The
    candidate runs from the tree of that commit, so the builder's change of this cycle under router/ (pcb-3cxy,
    a default-off placer switch) does not enter it: confirm where eval/holdout_place.py takes the tree from.
 c. What the candidate starts itself: git grep the uv starts in router/ at e1d8e17 (expected: the trial routings,
    'uv run python -m router.fr_keepout'). Each must have the form the stand-in runs ('uv run python <args>').
    Another form: stop.
 d. Rehearsal outside the tool, before the plumbing: your statecheck.py (runs/referee/joint-search-v2-holdout/)
    with the released path on place-v1's rgb-led_rgb-led-v2 must show trials WITH values (on 2026-10-11: 4 trials,
    each router exit 1, no value). No values: stop.
 e. The month: `tools/holdout --status` shows 2 of 4 (promote-fr-keepout-v21, gate3-placement-v4). Another count:
    write both and stop.
1. Plumbing:
   tools/holdout plumbing gate3-joint-search-v2 --need better python3 eval/holdout_place.py --candidate router/candidates/joint-search.json@e1d8e17 --reference grid
   then `tools/holdout --status <id> full`; poll at most 8 times over 15 minutes. PASSED means all four:
   (1) a valid verdict line; (2) boards 1 or more; (3) the candidate's command ran on a kept board that was scored
   on both sides (not every candidate row void); (4) the summary shows uv stand-in calls above 0 and failed = 0, or
   each failed call named with its cause from the candidate's own records (a kill at the search's time limit is a
   cause; a refused call, exit 2, is a stop). Exit 2 with the line that a child process does not find the stand-in
   as its uv: note NEEDS-TOOL, no workaround, no launch. "No board kept": not passed; the note asks for named
   plumbing boards.
2. Quiet, read AFTER the rehearsal and the plumbing have ended: `tools/gpu-run --status` shows no live job; the
   1-minute load is under 2 in two readings 60 s apart (the human's rule of 2026-10-11 16:55: launch only after
   two quiet load readings, otherwise skip this cycle). Not quiet: note both readings, no launch in this cycle.
3. Launch, only after PASSED and quiet:
   tools/holdout run gate3-joint-search-v2 --need better python3 eval/holdout_place.py --candidate router/candidates/joint-search.json@e1d8e17 --reference grid
   Then ONE bd note that starts with the words HIDDEN TEST LAUNCHED: the run id, the time, both load readings, the
   candidate argument, what 0a to 0e read, the plumbing's stand-in line, the month's count. Leave the bead IN
   PROGRESS, write your handoff, stop. One status call that shows the run started is allowed; no polling.

WHILE THE JOB IS LIVE (every role; STATUS says it too): no routing, no edit under eval/, no tools/holdout call
except the bare status of this run.

LATER STEPS (this bead is your in-progress task, so each later step starts here). ONE bare status call.
RUNNING: a note with the time; then the next ready task that neither routes nor edits eval/: pcb-x3di (the two
scorer questions), then pcb-vb42. Not pcb-jy5i (deferred), not the comparison release g1.
ANSWERED or ERROR, in this same step: a note that starts HIDDEN TEST ANSWERED (or HIDDEN TEST ERROR) with the
tool's line; record the answer through the report generator as you did for placement-v4 (the hidden_test block of
the joint-search-v2 e7 report, its tests); close this bead with the answer. Gate 3 itself and any promotion are
the lead's; scoreboard/champions.json stays as it is.

WRITE IN THE REPORT (limits of this answer). The grid fails P0 on 8 of the 34 place-v1 boards and scores T2 = 0
there, and placement-v4, whose placer this search calls, already got a yes to "better" against it: a yes says
little about the search against the plain placer. The board count in the verdict. Any load above 2 seen while
the job was live. The human's sentence above on what a yes also counts as; the promotion is the lead's and waits
for the search's runs on place-v2.

DONE WHEN (this step). The note HIDDEN TEST LAUNCHED exists, or a note says which guard or plumbing item stopped it.
BUDGET. One step, 45 calls. Nothing in the background except the tool's own job.
