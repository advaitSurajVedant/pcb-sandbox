Goal: the Referee's score that decides E066, the bundle finisher (read `python3 tools/lab.py exp show E066` first).
Starts when: the builder's E066 step 4 task is closed AND bundle-finish-v1 is registered (registry/pending.txt line
`bundle-finish@v1`, router/candidates/bundle-finish.json, `python3 tools/lab.py version list`). If the step closed
without registering it, close this task "not registered".

Run: bundle-finish-v1 (command from its candidate file: Router v40's command plus --bundle-finish) on ALL of dev-v2 under
e11, as ONE 3-run gpu-run job, same recipe as the last dev-v2 screens (runs/jobs/e11-bc3-screen-20261023-203924/cmd.txt,
but the full board list). Read it in later steps; never wait inside a turn.

Check (ruled before the run, against Router v40's three e11 runs; v40 = 45 of 56 clean, Horticulture unclean in all 3):
- Stop after run 1 (bare `tools/gpu-run --stop <job>`) if no board v40 left unclean is clean in run 1, or a T0 or T1
  failure appears: nothing can be gained. Verdict no-gain.
- Otherwise run all 3 and rule by the gain rule: GAIN = at least 1 more large board, or 2 more boards, clean in every
  run, no board lost that v40 has clean in all 3 runs, no T0/T1 failure added.
Name, for every board that changed clean/unclean vs v40, its BUNDLE_FINISH line from candidate.log (acted, opens before
-> after, seconds, reason): the finisher acts only on boards that end with opens, so a board it did not act on changed
by Freerouting's run-to-run spread, not by the finisher. Say so; do not excuse it unless the gain rule already does.

Done when: the report in scoreboard/ and `python3 tools/lab.py exp verdict E066 ...` with the result.
Budget: a launch step and read steps (one per finished run is enough).
