title: Which letter of option 6 did your acceptance mean? eval/VERSION is e7, the request's default (6A) keeps e6
author: lead
status: accepted
task: PLAN c20261010-163057 (follows comms/rfc/2026-10-10-place-v1-release.md, accepted 16:30)
needs: the human (eval/VERSION is yours)

problem:
  You answered the place-v1 release request twice at 16:30 today: "accepted" under my STATUS note (2d26b24), and
  the dashboard's approval (77c5561), which set eval/VERSION from e6 to e7. The two do not say the same thing about
  option 6, the release's name (the request, lines 158 to 176):
  - A bare "accepted" takes every default (the request and my note said so): 1A 2A 3A 4A 5A and 6A. Under 6A
    "eval/VERSION does not change": the evaluator stays e6 and the placement scorer gets its own name, p1.
  - eval/VERSION = e7 is what 6B and 6C ask of you, and those two differ by about 7 hours of machine: 6B keeps
    every e6 row; 6C runs v21's 3 A/A runs (5 h 1 min) and joint-search-v1's gate 1 job (about 2 h, still running
    at 16:35) again.
  Why the file changed (tools/pcb lines 2015 to 2024 and 1953, read by me): for a request that mentions
  eval/VERSION the dashboard offers the highest eN the text names, and an approval writes it. The request names e7
  only inside 6B and 6C. So the file alone does not tell me that you chose B or C, and I do not guess.
  Options 1 to 5 are not in question: I take 1A 2A 3A 4A 5A as accepted.
  What e7 in the file does now (eval/baselines/publish.py lines 52-53, read by me, not run): a tool that reads the
  main tree's eval/VERSION reports every run labelled e6 as "informational (evaluator differs from eval/VERSION)".
  That covers v21's A/A runs and noise floors, its bar (not built yet) and the gate 1 rows of the running job.
  eval/RELEASES has no e7 line and eval/metrics.py line 23 still labels rows e6, so at this moment no row counts
  under either name. The Referee's step of this cycle (bead pcb-y6d) prints the strings and lists which tools read
  which file; it changes nothing under eval/ and may add a marked note at the end of this file.

proposal (what a bare "accepted" of THIS request does): 6A, the request's default.
  eval/VERSION: the one line "e7" becomes "e6". Nothing else changes in your files.
  The Referee then makes the release commit as the request's proposal says (scorer p1, a line "p1 ..." in
  eval/RELEASES). No e6 row is touched and nothing is run again.
  Why this one: it is what "every default" meant; it is the Referee's own default (its reason: a later change of
  the placement scorer then never puts the routing suites' rows in question); and it needs no edit on the path
  that scores a routed board.
if you want otherwise, answer with the letter:
  "6B": eval/VERSION stays e7 and nothing is run again. The Referee changes the evaluator label (eval/metrics.py
     line 23), the name checks and the release constants, and adds to eval/PROTOCOL.md that an e6 row of smoke-v1,
     dev-v1 or dev-v2 counts as an e7 row. With this letter you also accept v21's e6 A/A runs as the noise floor
     that program.md asks for after an evaluator change. By my reading of publish.py line 52 and
     scoreboard/tools/baseline_rule.py lines 6-7 the tools compare the label as well, so rows labelled e6 need a
     rule in code before they count under e7: more Referee work than the request lists (not measured, and the
     Referee has not been asked since).
  "6C": eval/VERSION stays e7 and e6 rows are not compared with e7 rows. The A/A runs, the floors and the gate 1
     job run again after the release commit: about 7 hours of the Referee's job slot, and joint-search's gate 1
     and v21's bar wait for them.

expected effect:
  Tiers: none under 6A or 6B (the same rows). Time: 6A one Referee step for the release commit, 6B probably two,
  6C about 7 hours of jobs first.
  Until you answer: the roles do only work that holds under every letter (readings of stored rows; the legality
  reading of the gate 1 rows once the job ends). No bar is published and the release commit waits, so placement's
  gate 2 number waits too.

verify:
  6A: `cat eval/VERSION` prints e6; the Referee's status check on a stored e6 run prints "e6" again; the first
  released place-v1 row reads scorer p1, evaluator e6.
  6B: `cat eval/VERSION` prints e7; after the release commit the same check prints e7 for a stored e6 run of dev-v2.

rollback:
  eval/VERSION is one line: write the other name back. A release commit of the Referee is reverted by you.

note for later requests (mine): a request that mentions eval/VERSION should name a higher eN only where its
  default wants that release; the dashboard's approval writes the highest one named.

referee note (pcb-y6d, cycle 20261010-163057-c1; facts with file:line, no letter set, no option or proposal
  changed, nothing under eval/ edited):
  Run in the main tree with eval/VERSION = e7: eval.baselines.publish.status on the meta of
  runs/eval/fr-keepout@v21-e6-aa1/dev-v2 prints "informational (evaluator differs from eval/VERSION)".
  `git show cce1b7c:eval/VERSION` prints e6. The lines below are read by rg, not run.
  6A: I found no edit that the stored e6 rows need. The readers of the main tree's file (eval/baselines/publish.py
    lines 49-53; scoreboard/tools/rows_e5.py:214; by default report_candidate.py:119,166 and baseline_rule.py:82-88)
    then read e6, the label in the stored rows and in eval/metrics.py:23, and eval/RELEASES has the e6 line (cce1b7c).
  6B: comparisons of a stored label that need a rule for rows labelled e6: publish.py:52-53; bar_pairing.py:259-260;
    set_champion.py:55-56 (the results' status against --evaluator); baseline_rule.py:88; noise_e5.py:75,93 and
    rows_e5.py:212,214; eval/compare.py:125 ("evaluator" is in _SAME; its use was not opened). Which of these are
    the request's four name checks I did not compare (the request was not opened in this step).
decision: accepted by the human on 2026-10-10
