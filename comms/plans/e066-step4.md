Goal: E066 step 4 of 5 (read `python3 tools/lab.py exp show E066` first). Step 3 met the gate: on Router v40's stored end
boards the bundle finisher (router/bundle_finish/, run with /usr/bin/python3) makes Horticulture score clean in runs 1 and 2
(4 s each). Now wire it AFTER Router v40's whole pipeline and register it so the Referee can score it on dev-v2.

PART 1 (code). In router/fr_keepout add an opt-in switch `--bundle-finish` (default off: without it the router is
byte-for-byte v40). With it, after everything v40 does (route, retry-left, dangling clean, power pour), and only when
v40's own end check still finds open connections:
- call the finisher through /usr/bin/python3 as a subprocess (pcbnew lives there, like gridroute), on a COPY of the end
  board; replace the output only if the finisher returns 0 and its board has fewer opens with no counted violation type
  higher (the rule it already uses); any error, crash or timeout = keep v40's board unchanged;
- deadline = the router's start + budget_s - 10 s (budget_s is the router's argument, 560 on dev-v2; the suite wall is
  600 s); pass it to the finisher and kill the subprocess at it; skip the finisher when under 15 s are left;
- tries per open: 0.25 mm then 0.5 mm, both sides (4 tries at most), stop at the deadline (step 3 burned 293 s on run 3
  with graded shifts; do not ship the graded list);
- print ONE summary line per board to stdout: `BUNDLE_FINISH acted=<0|1> opens_before=<n> opens_after=<n> tries=<n>
  kept=<n> s=<seconds> reason=<clean|no_time|done|timeout|error>` (the Referee reads it from candidate.log).
Add a test in tests/ (no Freerouting): clean board -> finisher not called, file byte-identical; a 5 s deadline -> returns
within deadline + 3 s with the board unchanged.

PART 2 (informational check, no Freerouting, foreground). Call the SAME function fr_keepout calls, from uv python, on
v40's stored end boards with each run's real time left as the deadline: Horticulture runs 1, 2, 3; pwm-2420 run 1 (walled:
must return unchanged, fast); one clean board (byte-identical). Score the Horticulture outputs with the frozen scorer
(scripts/e066_score.py). Expect runs 1, 2 clean and run 3 unchanged within its time.

PART 3 (register). New candidate file router/candidates/bundle-finish.json: id "bundle-finish", version 1, command =
Router v40's command exactly (`git show da9944fc:router/candidates/fr-keepout.json`; do NOT take the command now in
fr-keepout.json, that is v46) with `--bundle-finish` appended; seeds, cwd, deterministic as v40; a short note. Add
`bundle-finish@v1` to registry/pending.txt, a run card in registry/runs/, and the version map with
`python3 tools/lab.py version add bundle-finish-v1 ...` (your brief says how; parent = fr-keepout v40, change = the
finisher stage at the end).

Done when: the switch, the test passing, the PART 2 table (board, run, opens before -> after, clean by scorer, seconds,
deadline), bundle-finish-v1 registered with its map, and the handoff naming the exact command line.
If PART 2 shows a crash or Horticulture runs 1-2 not clean through the pipeline's call, fix it in this step; if you
cannot, do NOT register (the Referee task closes "not registered") and say why.
Budget: this one step, at most 45 tool calls. Foreground only: no Freerouting run, no gpu-run, no background Bash, no
sleep or poll loops.
