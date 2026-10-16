# Referee handoff 2026-10-16 10:30 (cycle 20261016-101902-c1)

## Done
- pcb-2mk2 (in progress): run 2 job e9-js4-confirm-r2-20261016-094412 ENDED exit 0 (35/35 rows). Its log's last
  line showed the run summary before any row was read (clean 16, T1_above_0 1, mean T2 .925471, P0/T0 fails 0,
  nothing censored); the frozen verdict tool decides, not this line.
- Run 3 LAUNCHED 10:28: job e9-js4-confirm-r3-20261016-102837 (job commit 7d5ff9be, placer f51787f3, CPUs
  8-15,24-31, jobs 4, same argv as r2 but the run id). Gate ok (e9_tree_rule HEAD ok e9+h3 1001 files; eval/
  router/ scoreboard/tools clean; r3 absent). The only open job was the builder's js5-fast-r2-20261016-102140,
  pinned to CPUs 0-7,16-23 (router/search/js5_fast.py:40), disjoint from ours: launched beside it, noted on the bead.
- runs/referee/pcb-2mk2/gain_cfg.json: r3 job id in "records" and ::7d5ff9be in the table command, both written
  before any r3 row existed. e9_place_gain.py sha 0e27311b unchanged. New gate helper
  runs/referee/pcb-2mk2/open_jobs.py (jobs without exit_code).
- registry/pending.txt: nothing unevaluated.

## Next
1. Poll `tools/gpu-run --status e9-js4-confirm-r3-20261016-102837` (ends about 11:15); while it runs, poll only
   (row count: `wc -l runs/eval/joint-search-v4-place-v2-rs-e9-r3/place-v2-rs/rows.jsonl`).
2. On exit 0: the table command in gain_cfg.json's note (all four ::revs filled), then
   `uv run python scoreboard/tools/e9_place_gain.py runs/referee/pcb-2mk2/gain_cfg.json`; In short + Inputs by hand;
   close pcb-2mk2 with clean per run per band both sides, gained/lost, T0/T1, mean T2, layout, line_gain.
   Check what the T1_above_0 board in r2 is (and whether the bar or r1 has it too) before writing the In short:
   the gain rule needs "no T0/T1 failure added".

## Open
- A yes queues joint-search@v4 for November's hidden test (October 4 of 4 used); nothing promoted.
