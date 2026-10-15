# pcb-mrxc: third placement run started (cycle 20261015-144836-c1)

In short: the second placement-suite run under the clean rule (Placer v4) finished without a failure, and the third
and last one (the joint search, version 2) started at 16:14; it needs about an hour, so the placement table and the
choice of the placement line's best version come next step. The tool that makes that choice is written and tested
on made-up rows before any real row of run 3 exists. The plan for screening the two waiting placement versions is
ready to launch once the table is out. No answer needed.

Tasks: pcb-mrxc stays in progress (place table next); pcb-981x stays in progress (Step C waits on pcb-4x89);
pcb-u99l open (launch after pcb-mrxc closes).

## Done (about 30 calls)
- Run 2 job e9-place-2-20261015-142911: exit 0, 35 boards in runs/eval/placement-v4-place-v2-rs-e9-r1/place-v2-rs.
- Run 3 LAUNCHED 16:14: `tools/gpu-run e9-place-3 uv run python eval/jobs/place_release.py
  joint-search-v2-place-v2-rs-e9-r1 --source placer --manifest eval/suites/rs/place-v2-rs/place-v2-rs.json --jobs 4
  --cpus 8-15,24-31 --commit 4caa5f9 --cmd "uv run python -m router.search.place_search INPUT.kicad_pcb FIXED.json
  OUT.kicad_pcb --budget-s 300"` -> job e9-place-3-20261015-161438, job commit 48deb73c (e9_tree_rule ok, 1001
  files). Load 1.1 at launch. Noted in pcb-mrxc.
- Best-rule tool scoreboard/tools/e9_place_best.py (rules in its docstring, written before run 3 had a row; reads the
  place table JSON, re-hashes rows, recomputes clean, layout numbers beside the designer's per run, Best word:
  1 more clean; 2 equal -> layout over boards clean in BOTH, better on >= 2 and worse on none; 3 default
  placement-v4). Tests scoreboard/tests/test_e9_place_best.py (7 pass, with test_e9_tables 11 pass).
- Screen plan for pcb-u99l: runs/referee/pcb-u99l/screen.json (placement-v6 @38c2535 and joint-search-v3 @e609f38,
  registered commands with --copper-contact, placer budget 300 s as the line's e9 runs, same cpus).

## Next
1. `tools/gpu-run --status e9-place-3-20261015-161438`. Running: short note, stop. Non-zero exit: stop, say why.
2. Exit 0: place table
   `uv run python scoreboard/tools/e9_tables.py place-v2-rs scoreboard/reports/e9-table-place-v2
   runs/eval/grid-place-v2-rs-e9-r1/place-v2-rs::56de720 runs/eval/placement-v4-place-v2-rs-e9-r1/place-v2-rs::7b1df7f2
   runs/eval/joint-search-v2-place-v2-rs-e9-r1/place-v2-rs::48deb73c` (must print ok true; check the run ids the table
   names), then `uv run python scoreboard/tools/e9_place_best.py scoreboard/reports/e9-table-place-v2.json
   scoreboard/reports/e9-place-v2-best <placement-v4 run name> <joint-search-v2 run name>`. Close pcb-mrxc with both
   tables and the Best word.
3. Same step if calls allow: pcb-u99l, launch job 1 of runs/referee/pcb-u99l/screen.json (quote --cmd), guard its
   commit; job 2 after it ends. The comparison base = the Best word.
4. pcb-981x Step C only after the human answers comms/rfc/2026-10-15-holdout-clean-rule.md (pcb-4x89).
