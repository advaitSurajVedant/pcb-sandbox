task: pcb-ne85 [joint-search] Hidden test for gate 3: joint-search-v2 against grid packing, need better
status: IN PROGRESS (the run is live; no answer yet). This step = guard 0a to 0e, plumbing, two load readings, the
  ONE launch. All done. Cycle 20261012-084409-c1.
did:
- Guard 0a: eval/VERSION e7; RELEASES e7, h1 (fdd5eef), h2 (d12108c); no eval commit since 601bb12; status of
  eval/ router/ scoreboard/ empty; HEAD 38c2535. tools/holdout equals the accepted version (cmp silent).
- 0b: the argument @e1d8e17 gives version 2 (place_search); the candidate's tree comes from the argument's commit
  (holdout_place.prepare_code -> eval.e2e.tree), so HEAD's router/ does not enter.
- 0c: one uv start in router/*.py at e1d8e17 (place_search.py:40, `uv run python -m router.fr_keepout ...`), the
  form the stand-in runs.
- 0d: `uv run python runs/referee/joint-search-v2-holdout/statecheck.py --standin` (new flag: the released
  stand-in first on PATH, real uv unusable): works true, calls 4, failed 0, 4 trials each with a value, returned
  spread3, sha256 = the stored joint-search-v2 placement, 72 s. statecheck-h2.json.
- 0e: the month read 2 of 4.
- Plumbing PASSED: job holdout-plumbing-gate3-joint-search-v2-20261012-090836, 176.8 s, "yes (3 boards)", verdict
  line {"boards": 3, "candidate": {"mean_t2": 1.0, "t0t1": 0}, "reference": {"mean_t2": 0.594771, "t0t1": 1}},
  4 screened, 1 dropped (zero uuid), 3 kept, 6 of 6 scored, "uv_standin": {"calls": 5, "failed": 0}, canaries 21/21.
  Practice boards: not a result.
- Load: 0.56 at 09:13:40, 0.38 at 09:14:42, after the plumbing's end; newest gpu-run job finished.
- LAUNCHED 09:14:51: gate3-joint-search-v2-20261012-091451, 209 boards, need better, candidate
  router/candidates/joint-search.json@e1d8e17, reference grid. Run 3 of the month's 4.
departures (both in the bd note, for the lead to overrule):
- The plumbing ran with --boards and the four pool boards of the accepted board-count request (as for
  placement-v4). The order's text had no --boards; the tool's own 3 boards are all filtered (exit 5 every time).
- 5 stand-in calls on 3 boards, not 6: the search does not route icm4 when its placement equals state 0's (10 of
  34 boards in its stored place-v1 run, APC_AtariPunkConsole among them: trialcount.py / trialcount.json). The
  plumbing's output names no board, so this is the reading that fits, not a per-board count.
results: none. Nothing was read from the run; one status call ("running since 2026-10-12T09:14:51").
files: runs/referee/joint-search-v2-holdout/ (statecheck.py edited: --standin; statecheck-h2.json; trialcount.py,
  trialcount.json; launch-note.txt = the bd note's text); runs/checklists/referee.md; this handoff; agent memory.
  Nothing under eval/, scoreboard/ or tools/ changed.
commands that worked (each the whole Bash command):
  tools/holdout plumbing gate3-joint-search-v2 --need better --boards APC_AtariPunkConsole,SynthDrumTrigger_Synth_Drum_Trigger,boards_shift-register-demo-v2,6volt-5W-solar-cc_6vleadacidsolar python3 eval/holdout_place.py --candidate router/candidates/joint-search.json@e1d8e17 --reference grid
  tools/holdout --status <id> full        (one poll after a 240 s wait was enough)
  tools/holdout run gate3-joint-search-v2 --need better python3 eval/holdout_place.py --candidate router/candidates/joint-search.json@e1d8e17 --reference grid
  bd note pcb-ne85 --file <text file>
dead ends: a chained `git grep ... | cut; echo; git grep ... | rg` call was refused: one git grep a call.
budget: about 30 tool calls against the order's 45; about 1.5 dollars.
next:
- FIRST call of the next referee step: tools/holdout --status gate3-joint-search-v2-20261012-091451 (bare, once).
  RUNNING: a bd note with the time, then pcb-x3di (the two scorer questions), then pcb-vb42. Not pcb-jy5i, not g1.
  ANSWERED / ERROR, same step: note HIDDEN TEST ANSWERED (or ERROR) with the tool's line; record through the
  generator scoreboard/tools/gain_joint_search_v2_e7.py (its HIDDEN string and swap line; copy the three edits and
  the two tests made for placement-v4 in gain_place_e7.py and scoreboard/tests/test_place_e7.py: test first, see
  it fail on the old report; diff the regenerated report against a copy); three keys only in hidden_test, the rest
  in the note; bd close with the answer. Gate 3 and champions.json are the lead's.
- The report must say (the order's list): the grid fails P0 on 8 of 34 place-v1 boards and placement-v4 already got
  a yes to better against it, so a yes says little about the search against the plain placer; the board count;
  any load above 2 seen while live; the human's sentence of 2026-10-12 06:49 (for the search only, a yes to better
  also counts as not worse for its promotion); the promotion waits for the search's runs on place-v2.
- Until the job has ended: no routing, no edit under eval/, no other tools/holdout call.
- A finished status line prints no times: the start is 09:14:51. Estimate: not before about 10:20.
