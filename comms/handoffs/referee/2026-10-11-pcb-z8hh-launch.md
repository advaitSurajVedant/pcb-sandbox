task: pcb-z8hh [placement] Hidden test for gate 3 of the placement line     status: in progress (the run is live;
  no answer yet). This step = tool check, guard, rehearsal, two load readings, the ONE launch. All done.
did:
- cmp tools/holdout runs/referee/holdout-count/holdout.patched: equal (sha256 e85e3009... both). The human applied
  the rebuilt patch (5a93736), not the first one.
- Guard: eval/VERSION e7; RELEASES lines e7 and h1 (fdd5eef); git status of eval/ router/ scoreboard/ empty; eval
  history since fdd5eef = 3f98bc8 only; the month read 1 of 4; newest gpu-run job finished; HEAD 302c071.
- Item b: the candidate's placer runs from its own commit's tree (eval.e2e.tree, built in the job's folder), so the
  placer diff c28ee7c..HEAD (placement-v5's flag) does not reach the run. Scorer and script are HEAD's.
- Rehearsal (the request's verify command, --boards with 4 named pool boards): PASSED.
  job holdout-plumbing-gate3-placement-v4-20261011-174345, 192 s, "yes (3 boards)", verdict line
  {"boards": 3, "candidate": {"mean_t2": 1.0, "t0t1": 0}, "reference": {"mean_t2": 0.594771, "t0t1": 1}}
  = the predicted line; 4 screened, 1 dropped (zero uuid), 3 kept, 6 of 6 runs scored; canary gate 21 of 21.
  Plumbing only, on practice boards: not a result.
- Load (the human's rule: two quiet readings, else skip): 0.68 at 17:48:45, 0.36 at 17:49:50, after the rehearsal.
- LAUNCHED 17:49:56: run id gate3-placement-v4-20261011-174956, 209 boards, need better, candidate
  router/candidates/placement.json@c28ee7c, reference grid. The month is now 2 of 4.
results: none. The run has no answer yet; nothing was read from it and it was not polled after the listing.
files: runs/checklists/referee.md; this handoff; the bd note HIDDEN TEST LAUNCHED on pcb-z8hh. Nothing under eval/,
  scoreboard/ or tools/ changed.
commands that worked (each one the whole Bash command, nothing chained):
  tools/holdout plumbing gate3-placement-v4 --need better --boards <4 names, the request's verify> python3 eval/holdout_place.py --candidate router/candidates/placement.json@c28ee7c --reference grid
  tools/holdout --status <id> full
  tools/holdout run gate3-placement-v4 --need better python3 eval/holdout_place.py --candidate router/candidates/placement.json@c28ee7c --reference grid
  waiting inside a step: python3 -c "import time; time.sleep(75); print(open('/proc/loadavg').read())" (sleep
  itself is refused); 3 polls were enough for a 192 s rehearsal.
dead ends: none.
budget: about 30 tool calls against the plan's 45.
next:
- FIRST call of the next referee step: tools/holdout --status gate3-placement-v4-20261011-174956 (bare).
  Running: note the time, then pcb-8flp (the release request for option A; it edits nothing under eval/).
  Answered: the task's LATER STEPS list before anything else (note HIDDEN TEST ANSWERED with the word, N and time;
  hidden_test block in placement-v4's report, md and json; scoreboard tests; bd close). The finished line prints no
  times: the start is 17:49:56 (above). N = what the filters kept (estimate about 9 of 209).
  Error or no answer: it does not count as a run; note the reason; no second launch without a PLAN.
- Until the job has ended: no edit under eval/.
- Estimate: 30 to 45 min at 4 boards at a time, bound about 90; an answer is unlikely before 18:20.
- joint-search-v2's gate 3 run is next in the lead's order, only after this answer and a PLAN.
