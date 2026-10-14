# Track-width release, step 3: dry run of the switch (S4) in side copies. INFORMATIONAL

Referee, 2026-10-13, cycle 20261013-161258-c1, task pcb-n0h7; written up at 17:30 PDT (date). No routing, no row
scored, no tier of a suite board read, no call of the hidden-test tool. Nothing under eval/ in the main tree was
written (`git status --short eval/` empty, checked in the step's last call).

In short: I rehearsed the scorer change in copies of the project. Every test passes with the change, and no test
fails in any mix of old and new names, so the tests do not protect the switch; what stops are the tree guards and
the "does this number count" label. And the order will be the reverse of what this step assumed: the human's
approval tool itself writes the new release name into the version file at the moment of approval, before the
change is applied. The runbook is written for that order.

## What was run
Two detached worktrees at HEAD 5db98ac under runs/referee/pcb-n0h7/s4-dryrun/: `wt` (the patch, sha256 4a4aa07a,
applied by the playbook draft: 7 files, equal to the tree of step 2, reverse check clean) and `wt-base` (nothing
applied: the control). The main tree's git-ignored folders are linked into both. Four states, both test sets in each:

| state | version file | constant | eval tests | scoreboard tests |
|---|---|---|---|---|
| control (unpatched copy) | e7 | e7 | 337 passed | 548 passed, 1 skipped, 1 failed |
| THE WINDOW (patch in) | e7 | e8 | 350 passed | 548 passed, 1 skipped, 1 failed |
| after VERSION = e8 | e8 | e8 | 350 passed | 548 passed, 1 skipped, 1 failed |
| reverse (not ordered; version file e8, no patch) | e8 | e7 | 337 passed | 548 passed, 1 skipped, 1 failed |

The one failing test is the same in all four, fails again alone, and passes in the main tree (549 passed, 1 skipped
there, run as a second control): scoreboard/tests/test_verdict_v23_e7.py, the made-up-tree test. It is taken to be
the side copy's, not the patch's (which of its four cases did not stop was not looked up). The 13 more eval tests
are the patch's new file. Stored seconds are right for the eval sets only: 192 s without the patch, 388 and 404 s
with it (why the patched set takes twice as long was not looked up); the scoreboard set takes about 10 s, its
stored figure is a waiting time.

## failures.tsv: PIN 0, WINDOW 0, REAL 0
No test fails because of the patch, and none because the two names disagree. The lead expected PIN failures and at
least one WINDOW failure; neither came. The file's 13 rows are the patch's new tests (absent in the control, passed
with the patch), class NEW: a case my table rule did not foresee. not-tested.tsv has the 2 tests that read the same
in the control (the failing one above, and one skip: dev-v1 has no champion run). The write of e8 into the version
file of a side copy was not refused, so step c ran as ordered.

## What does stop (guards-<state>.json: the guards' own read-only functions, called in each state)
| | control | window | after | reverse |
|---|---|---|---|---|
| place-v2 tree rule | accepts | refuses | refuses | refuses |
| rule R7, section-6 tool of place-v1 | accepts | refuses | refuses | refuses, names eval/VERSION alone |
| g1's comparison, loaded by blob id | loads | loads | loads | loads |
| label of a stored e7 row published anew | e7 | e7 | informational: evaluator differs from eval/VERSION | the same |
| label of a fresh row, as after the driver's commit | informational: eval/ differs from release e7 | informational: evaluator differs from eval/VERSION | informational: no release commit recorded for e8 | informational: evaluator differs from eval/VERSION |

The tree rule's refusals were measured on uncommitted changes (it stops on the status); for a committed version
file its own test names eval/VERSION as a path outside the rule (scoreboard/tests/test_place_v2_tree_rule.py:46-49).

## The three answers
Q1. Yes, a run can be scored in the window: nothing that scores reads the version file, and its rows carry e8, the
constant; only the status label catches it (informational), except that the dev-suite run tools write the release
commit's version file into the run record (eval/jobs/aa_runs.py:184, scoreboard/tools/score_release.py:148).
Q2. Once the version file reads e8, with or without the patch: the place-v2 tree rule and every run tool that calls
it first, rule R7 of the section-6 tool of place-v1, and the three closed verdict tools of e7 stop; the 21 tools
with a constant e7 go on reading e7 rows only; g1's comparison loader does not stop.
Q3. From their code, none run: the hidden-test tool reads neither name and refuses only while eval/ or router/ have
uncommitted changes, so in either gap it would run and label its record by the code in the tree; the cycle driver
uses the version file only as a wake signal; the doctor names neither (searched by pattern); the status view prints
"release <version file>: scores count", so it says e8 from the approval on, before any e8 number exists.

## Two findings the order did not ask for
1. The approval writes the version file first (tools/pcb:2169, 2231-2239, 3043-3046; the request names
   eval/VERSION on lines 22, 29, 49 and e8 as its highest release; e7 went the same way: 7195ef5 at 07:36, content
   fdd5eef at 08:09 on 2026-10-11). The gap that will exist is the reverse one. Read from code and git, tool not run.
2. A release commit must hold its own name in the version file (the two lines under Q1 and publish.py:52). So the
   runbook's rule: apply only when the version file reads e8; and the playbook draft's guard "the diff since the
   patch base is empty" has to allow eval/VERSION.

## Not checked
The scoreboard tests in the main tree WITH the patch (549 passed there is the reading without it). The
release-record line with the real commit (rehearsed with a stand-in: 9 eval tests in the two files that name
RELEASES passed, scoreboard unchanged; the other eval tests were not run with the line present). The human's tools
were read, not run. For how they treat a row's evaluator label, 2 of the 21 e7-constant tools were read; the other
19 were counted by the constant's presence. The controls named at the review stay open (a written class on a net
with a quote in its name, the 102 unchanged files, which candidates save their project file through pcbnew).

## Files
runs/referee/pcb-n0h7/s4-dryrun/: report.md (this text), failures.tsv, not-tested.tsv, reverse.tsv, readers.tsv,
runbook.md, guards-<state>.json, <state>.json, logs; tools dry.py and extra.py (rules in their docstrings, written
before each first run). Both worktrees are KEPT for the lead's check and as S4a's reference: `wt` holds the patch
and e8, `wt-base` holds e8 only. Remove them with `git worktree remove --force` once S4a is committed.
