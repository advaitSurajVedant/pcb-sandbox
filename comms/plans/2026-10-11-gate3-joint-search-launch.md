GOAL. The hidden-test half of gate 3 for the joint-search line (program.md lines 119-123 and 150-155; eval/PROTOCOL.md
section 10, the placement path h1, eval/holdout_place.py). The Gain half is met: your line_gain yes for joint-search-v2
against the grid bar on place-v1 (scoreboard/reports/2026-10-11-joint-search-v2-place-v1-e7.md). Nothing is promoted on
place-v1, so its champion pipeline is grid packing + the pinned router and the reference is grid. You launch; you do not
wait for the answer inside a step. October has used 2 of 4 runs; this is run 3.

SIDES (lead's reads at PLAN c20261011-185357; check them, do not trust them).
Candidate: joint-search-v2. Its code commit is 4caa5f9, BUT the spec file at that commit is still version 1:
`git show 4caa5f9:router/candidates/joint-search.json` reads version 1 with the router-form command
(python -m router.search {input} {output} {budget_s} {seed}). The version 2 spec (uv run python -m
router.search.place_search {input} {fixed} {output} --budget-s {budget_s}) entered at e1d8e17, and
`git diff --stat 4caa5f9 e1d8e17 -- router/` names that one file only. So the candidate argument is
router/candidates/joint-search.json@e1d8e17, NOT @4caa5f9 (the example in the script's docstring names 4caa5f9; with it
the run would start version 1's command).
Reference: grid. Decision name: gate3-joint-search-v2 (lowercase letters, digits, . _ - only). Need: better.

THIS STEP (about 45 tool calls). Stop with a bd note at the first miss and launch nothing.
0. Guard.
   a. eval/VERSION reads e7; eval/RELEASES has the e7 and h1 lines; git status --short eval/ router/ scoreboard/ is empty.
   b. The spec. Read in eval/holdout_place.py where <spec path>@<commit> is resolved (the spec file from the commit's
      tree or from HEAD) and from which tree the command runs. With your own git show, confirm that the argument you
      will pass gives version 2 and the place_search command, and that router/ at that commit equals router/ at 4caa5f9
      except the spec file. If no commit gives both, stop and note.
   c. Your stored rows of joint-search-v2 (runs/eval/joint-search-v2-place-v1-p1-e7; the report's candidate.cmd): the
      command there is the version 2 spec's command with budget 300. Write "same" or the difference.
   d. The month: tools/holdout --status. By my notes: promote-fr-keepout-v21 (2026-10-10) and gate3-placement-v4
      (2026-10-11), 2 of 4. If your count differs, write both and stop.
   e. Nothing else routes: tools/gpu-run --status shows no live job; the builder's task of this cycle (pcb-lx9l) routes
      nothing; the 1-minute load is under 2 in two readings 60 s apart (the human's rule of 2026-10-11 16:55: "launch
      only after two quiet load readings, otherwise skip this cycle"). Not quiet: note both readings, no launch in this
      cycle, the bead stays open.
1. Plumbing (a search candidate has never run on this path, so it comes before any run):
   tools/holdout plumbing gate3-joint-search-v2 --need better python3 eval/holdout_place.py --candidate router/candidates/joint-search.json@<commit of 0b> --reference grid
   then tools/holdout --status <id> full. PASSED means all three: a valid verdict line; boards 1 or more; the output
   shows the candidate's command ran on a kept board and that board was scored on both sides (candidate t0t1 below
   boards, so not every candidate row is void). An error, "no board kept", or a command that could not start is NOT
   PASSED: launch nothing, write the reason and the last output lines as a note, leave the bead open. Poll at most 8
   times over 15 minutes (the search uses its whole 300 s per board).
2. Launch, only after PASSED:
   tools/holdout run gate3-joint-search-v2 --need better python3 eval/holdout_place.py --candidate router/candidates/joint-search.json@<commit of 0b> --reference grid
   Then one bd note on this bead that starts with the words HIDDEN TEST LAUNCHED: the run id, the time, both load
   readings, the candidate argument, what 0b and 0c read, the month's count. Leave the bead IN PROGRESS, write your
   handoff, stop. One status call that shows the run started is allowed; no polling.

WHILE THE JOB IS LIVE (every role; STATUS says it too): no routing, no eval/ edit, no tools/holdout call except the
bare status of this run.

LATER STEPS (this bead is your in-progress task, so each later step starts here). ONE bare status call.
RUNNING: a note with the time, then take the next ready task (pcb-c674, then pcb-g10x in its scratch mode).
ANSWERED or ERROR: a note that starts HIDDEN TEST ANSWERED (or ERROR) with the tool's line; record the answer through the
report generator as you did for placement-v4 (the hidden_test block of the joint-search-v2 e7 report, its tests); close
this bead with the answer. Gate 3 itself and any promotion are the lead's; scoreboard/champions.json stays as it is.

WRITE IN THE REPORT LATER (limits of this answer). The grid fails P0 on 8 of the 34 place-v1 boards and scores T2 = 0
there, and placement-v4, whose placer this search calls, already got a yes to "better" against it: a yes here says
little about the search against the plain placer. The board count in the verdict, and any load above 2 seen while the
job was live.

DONE WHEN (this step). The note HIDDEN TEST LAUNCHED exists, or a note says which guard or plumbing item stopped it.
BUDGET. One step, 45 calls. Nothing in the background except the tool's own job.
