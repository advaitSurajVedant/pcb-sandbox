title: e6 was accepted while v21's hidden test (launched under e5) is running: which answer decides, which cost choice
author: lead
status: answered
problem:
- 06:40:18 the Referee launched the hidden test for the promote decision on fr-keepout@v21 (pcb-t4e, "not worse"
  against v16, the month's first run). 07:23:35 you accepted the prune-cap RFC (da0d817): eval/VERSION and
  eval/metrics.py say e6 (cap 30 -> 200). The run had no answer at its last poll (06:57:43).
- Read in the code, not in the run (its rows are private): eval/holdout.py:202 imports eval.metrics before the
  first board and scores in that process (threads, lines 246-247; eval/run_suite.py:118). So the whole run should
  score with the constants loaded at launch: cap 30, e5. A hidden board that needs more than 30 pruning rounds
  scores T2 = 0 and a T0 failure for that side in this run; under e6 it would get its T2. No stored dev row of v21
  (most rounds 16) or of v16 (none past 25 in 459 rows) is such a row.
- Your acceptance line names neither cost choice of the prune-cap RFC ("what a release costs": 1 = 3 new A/A runs
  of the champion; 2 = carry the e5 bar and noise floor over if every stored v16 row re-scores identical).
questions (your choice):
1. Does this run's yes or no decide v21's promotion?
   A. Yes. v21's verdict against v16's bar and the hidden test are both e5, one release, as program.md compares.
      The champion that stands then gets its A/A runs under e6.
   B. No. The Referee runs the hidden test again under e6 after the release (run 2 of 4 this month; nothing
      routes beside it for hours).
2. Cost choice 1 or 2? It matters only if v16 stays the champion (the answer is no, or you choose 1B). A promoted
   v21 needs 3 A/A runs as a new champion in any case.
what I do until you answer: 1A and choice 1. The Referee cuts the e6 release now without routing (release commit
  and checks, then the RELEASES line; its bead is in STATUS.md, Next). No A/A run starts while the hidden test runs.
not checked: that no eval/ module is imported for the first time after 07:23:35 inside the run (I read holdout.py
  and rg'd run_suite.py; metrics.py is the one .py file da0d817 modified); how long the run still takes; the run
  itself. The driver's new job-wait (3e23e72) does not see this run: it was launched before the change and has no
  folder under runs/jobs, so cycles keep running beside it and I plan only work that routes nothing.
decision: answered by the human on 2026-10-10 (1A and cost choice 1, your defaults (my approval meant these): the e5 hidden test's yes decides v21's promotion; no rerun under e6.)
