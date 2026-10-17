# Router v25 against the champion v21 on the routing suite, under the clean rule: confirmed gain

In short: the routing suite (56 boards, 300 s a board) was routed twice more with Router v25, so v25 now has three
runs under the clean rule (evaluator e9). 35 boards are clean in all three v25 runs; the champion v21 has 32 clean
boards in its one run. v25 keeps every board v21 leaves clean, adds no integrity failure or short, and its average
completion is slightly higher (+0.0059). By the program's gain rule that is a confirmed gain (3 more clean boards:
1 small, 2 medium, no large). Two boards that v25's first run made clean do not hold in every run. Nothing is promoted
yet. Update 2026-10-15 21:17: the hidden test (209 boards nobody tunes on) answered yes: v25 is not worse than v21
there in average completion and has no more broken boards. That is half of the promotion rule; the other half (v25 has
at least as many clean hidden boards as v21) is in the run's private log, which only the human can read. No answer
needed on this report (the lead asks the human for those two counts).

line_gain: yes, rule: program.md gain rule (lines 100-102): conds 1-4 all hold; clean in every v25 run 35 vs v21 32
(+3), lost 0, added T0/T1 0, mean T2 +0.005889; vs: fr-keepout@v21 (champion; e9 dev-v2-rs r1)

## Inputs
- Release e9 (eval/RELEASES at ab2f80c; the job worktrees' commit 147094a adds only those lines). Suite dev-v2-rs.
- v21 r1, v25 r1: job e9-dev-20261015-055912. v25 r2, r3: job e9-v25-confirm-20261015-112605 (commit 2d0751d1,
  router 61c105b, cpus 8-15,24-31 pinned, exit 0; r2 4993 s wall / 6747 s CPU, r3 4963 s / 6739 s; none censored).
- Table: scoreboard/reports/e9-dev-v25-confirm-table.md/.json (scoreboard/tools/e9_tables.py, ok true, guard ok on
  each run's tree; rows sha256 there). Verdict: runs/referee/pcb-981x/verdict_b.py (rules in its docstring, written
  before the per-board tally; it re-hashes the rows against the table).

## Clean boards
| run | clean (small/medium/large) | mean T2 |
|---|---|---|
| v21 r1 | 32 (20/6/6) | .950757 |
| v25 r1 | 37 (23/8/6) | .957696 |
| v25 r2 | 36 | .955058 |
| v25 r3 | 35 | .957184 |
| v25, clean in every run | 35 (21/8/6) | mean of 3: .956646 |

## Verdict (v25's 3 runs against v21's 1 run; a board clean in v21's run counts as clean in all of v21's runs)
| condition | reading | holds |
|---|---|---|
| 1. at least 2 more boards clean in every run (or 1 more large) | 35 vs 32: +3 | yes |
| 2. no board clean in every v21 run unclean in any v25 run | 0 lost | yes |
| 3. no added integrity (T0) or short (T1) failure | 0 in all 4 runs | yes |
| 4. mean T2 falls by at most .005 | +.005889 | yes |
Leave one out: without any one of the 3 new boards, +2 remains, so condition 1 does not rest on a single board.

Per size band (descriptive; the rule is on the total):
| band | v21 clean | v25 clean every run | new | lost | clean in some v25 runs, not all |
|---|---|---|---|---|---|
| small | 20 | 21 | prog-cc-100mA | - | cat-trainer, deskbot |
| medium | 6 | 8 | bypass_crossmix, wavegen | - | - |
| large | 6 | 6 | - | - | - |

## Boards whose clean flag differs among v25's runs (open connections / shorts / counted errors)
| board | v21 r1 | v25 r1 | v25 r2 | v25 r3 |
|---|---|---|---|---|
| cat-trainer_teensy_base_pcb (small) | 2/0/0 | clean | 0/0/1 | 1/0/0 |
| deskbot_breakout (small) | 3/0/1 | clean | clean | 1/0/0 |

## The builder's 6 open-only targets (open connections / shorts / counted errors; none clean in any run)
| board | v21 r1 | v25 r1 | v25 r2 | v25 r3 |
|---|---|---|---|---|
| mppt-2420-hc | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| pwm-2420-lus | 10/0/0 | 5/0/0 | 5/0/0 | 7/0/0 |
| kitspace_flypi | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| ThinkerShield | 2/0/0 | 2/0/0 | 3/0/1 | 2/0/0 |
| hm-mod-rpi-rtc | 2/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |
| kitspace_RPi_shield | 1/0/0 | 1/0/0 | 1/0/0 | 1/0/0 |

## Hidden test
hidden_test: {"decision": "promote-fr-keepout-v25", "need": "not-worse", "answer": "yes"}
- Job promote-fr-keepout-v25-20261015-182655 (launched 18:26, HEAD 0c23b5ed, tree e9+h3 = the clean rule with one
  rule set per hidden board, 209 boards; v25 @61c105b against v21 @f5d8428); answer read bare at 21:17. October: 4 of 4
  runs used.
- The yes covers what tools/holdout answers on: mean T2 not worse and no more T0/T1 failures. The clean-count half of
  program.md's promotion rule (v25 hidden clean >= v21's) is display-only in the run's out.log, which the Referee cannot
  read (lead's ruling REVIEW c20261015-173220; request comms/rfc/2026-10-15-holdout-status-clean-counts.md).
- Clean counts (added 2026-10-16, cycle 20261016-164638-c1, bare `tools/holdout --status` after the tool change
  6d76688b), copied word for word:
  `[holdout] clean boards: candidate 120, reference 115; T0/T1 failures: candidate 6, reference 6`
  v25 is clean on 120 of the 209 hidden boards, v21 on 115; both fail T0 or T1 on 6.
- Recorded only. Both halves of the old promotion rule hold, but the provisional-champion plan approved on 2026-10-16
  supersedes v25's promotion (lead, PLAN c20261016-164638): no champion change from these counts; v21 stays the last
  confirmed champion.

## Not done here
- champions.json unchanged by this report (see Hidden test above).
- Noise under e9: the champion has one e9 run on this suite, so no A/A spread is published for e9 dev-v2-rs yet.
